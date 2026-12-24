#!/usr/bin/env python3
"""Arch activation: an isolated, backed-up user installation of the pinned Nix bundle."""
import contextlib, fcntl, argparse, datetime, hashlib, json, os, platform, re, shlex, shutil, subprocess, sys, tempfile, threading
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NIX = ['nix', '--extra-experimental-features', 'nix-command flakes']
# The eval cache can keep a corrupt SQLite file after a full disk. Builds do not need it.
NIX_BUILD = NIX + ['--option', 'eval-cache', 'false']
STORE = Path('/nix/store')
RELEASE_LATEST = 'https://github.com/jaysanthosh/Brian-dots/releases/latest/download/'
RELEASE_TAG = 'https://github.com/jaysanthosh/Brian-dots/releases/download/arch-'
LOCAL_BUILD_SPACE = 25 * 1024**3


class DiskSpaceError(ValueError):
    pass

GRAPHICAL_TARGET = ('[Unit]\nDescription=BrianOS graphical session\n'
                    'BindsTo=graphical-session.target\nAfter=graphical-session.target\nWants=brianos-update.timer\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

def read_os(path=Path('/etc/os-release')):
    return dict(line.split('=', 1) for line in path.read_text().splitlines() if '=' in line and not line.startswith('#'))

def service_active(name):
    return bool(shutil.which('systemctl')) and subprocess.run(['systemctl','is-active','--quiet',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0

def ensure_nix_ready():
    """The Arch nix package does not create /nix/store. Create it before the first import."""
    store = Path('/nix/store')
    if store.is_dir() and os.access(store, os.R_OK | os.X_OK):
        return True
    print('BrianOS: /nix/store is missing. Creating the Nix store directory with sudo.', file=sys.stderr)
    def sudo(*args):
        return subprocess.run(['sudo',*args]).returncode == 0
    if not (sudo('install','-d','-m','0755','/nix') and sudo('install','-d','-m','1775','/nix/store')):
        print('BrianOS: could not create /nix/store. Run this command and try again:', file=sys.stderr)
        print('  sudo install -d -m 1775 /nix/store', file=sys.stderr)
        return False
    return True


def ensure_host_setup():
    """Run system-setup.sh with sudo when host packages or PAM files are missing."""
    setup = REPO / 'arch/system-setup.sh'
    if not setup.is_file():
        return True
    missing = [tool for tool in ('nix-store', 'python3', 'zstd', 'pipewire', 'xdg-desktop-portal')
               if not shutil.which(tool)]
    if not Path('/etc/pam.d/brianos-lock').is_file():
        missing.append('pam')
    if not missing:
        return True
    print('BrianOS: host setup is needed (' + ', '.join(missing) + '). Running system-setup.sh with sudo.', file=sys.stderr, flush=True)
    return subprocess.run(['sudo', 'bash', str(setup)]).returncode == 0


def register_store_roots(bundle, graphics=None):
    """Keep the prebuilt store paths as Nix garbage-collection roots."""
    roots = '/nix/var/nix/gcroots/brianos'
    commands = [['sudo', 'nix-store', '--add-root', roots + '/bundle', '--realise', str(bundle)]]
    if graphics:
        commands.append(['sudo', 'nix-store', '--add-root', roots + '/graphics', '--realise', str(graphics)])
    for command in commands:
        result = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if result.returncode != 0:
            print('BrianOS: could not pin the desktop in the Nix store (' + (result.stderr or '').strip() + ').', file=sys.stderr)
            return False
    return True


def register_session(home):
    """Copy the BrianOS login entry into the display manager session folder."""
    source = home / '.local/share/wayland-sessions/brianos.desktop'
    if not source.is_file():
        print('BrianOS: the desktop is not installed for this user yet. Run install first:', file=sys.stderr)
        print('  bash ' + shlex.quote(str(REPO / 'arch/install.sh')) + ' install', file=sys.stderr)
        return False
    target = '/usr/share/wayland-sessions/brianos-' + str(os.getuid()) + '.desktop'
    try:
        subprocess.run(['sudo', 'install', '-b', '-Dm644', str(source), target], check=True)
    except subprocess.CalledProcessError:
        print('BrianOS: could not add the login entry with sudo. Add it manually:', file=sys.stderr)
        print('  sudo install -b -Dm644 ' + shlex.quote(str(source)) + ' ' + shlex.quote(target), file=sys.stderr)
        return False
    print('Login entry installed: ' + target + '; remove with sudo rm ' + shlex.quote(target))
    return True

def free_bytes(path):
    path = Path(path)
    while not path.exists() and path != path.parent:
        path = path.parent
    return shutil.disk_usage(path).free


def human_size(size):
    size = float(size)
    for unit in ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        if size < 1024 or unit == 'TiB':
            return f'{int(size)} B' if unit == 'B' else f'{size:.1f} {unit}'
        size /= 1024


def require_space(path, needed, reason):
    free = free_bytes(path)
    if free < needed:
        print(f'BrianOS: not enough disk space. {human_size(free)} is free on {path}, but {human_size(needed)} is needed for {reason}.', file=sys.stderr)
        print('BrianOS: free space or enlarge the disk, then run the installer again.', file=sys.stderr)
        raise DiskSpaceError('Not enough free disk space.')


def make_space(path, needed, reason):
    """Remove unused Nix store paths once when free space is low, then check again."""
    if free_bytes(path) < needed and STORE.is_dir() and shutil.which('nix-store'):
        print('BrianOS: low disk space. Removing unused Nix store paths with sudo.', file=sys.stderr, flush=True)
        subprocess.run(['sudo', 'nix-store', '--gc'], check=False)
    require_space(path, needed, reason)


def fetch_json(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'BrianOS-Installer'})
    with urllib.request.urlopen(request, timeout=20) as response:
        body = response.read(1024 * 1024)
    return json.loads(body)


def prebuilt_meta():
    """Read the newest published prebuilt desktop: exact revision first, then latest."""
    bases = []
    try:
        result = subprocess.run(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=15)
        commit = result.stdout.strip()
        if result.returncode == 0 and re.fullmatch('[0-9a-f]{40}', commit):
            bases.append(RELEASE_TAG + commit + '/')
    except (OSError, subprocess.SubprocessError):
        pass
    bases.append(RELEASE_LATEST)
    for base in bases:
        try:
            outputs = fetch_json(base + 'outputs.json')
            parts = fetch_json(base + 'store-parts.json')
        except Exception:
            continue
        bundle, graphics = outputs.get('bundle'), outputs.get('arch-mesa')
        if not (isinstance(bundle, str) and re.fullmatch(r'/nix/store/[a-z0-9]{32}-brianos-arch-bundle', bundle)):
            continue
        if not (isinstance(graphics, str) and re.fullmatch(r'/nix/store/[a-z0-9]{32}-nixGL[A-Za-z]+', graphics)):
            continue
        names, digest, size = parts.get('parts'), parts.get('sha256'), parts.get('size')
        if not (isinstance(names, list) and 0 < len(names) <= 64
                and all(isinstance(name, str) and re.fullmatch(r'store[.]tar[.]zst[.]part-[0-9]{2}', name) for name in names)
                and isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest)
                and isinstance(size, int) and 0 < size < 64 * 1024**3):
            continue
        return {'base': base, 'bundle': bundle, 'graphics': graphics, 'parts': names, 'sha256': digest, 'size': size}
    return None


def download_prebuilt(meta):
    store = STORE if STORE.is_dir() else Path('/')
    if Path(meta['bundle']).is_dir() and Path(meta['graphics']).is_dir():
        print('BrianOS: the prebuilt desktop is already in the Nix store.', file=sys.stderr)
        return
    needed = meta['size'] + 512 * 1024**2
    if free_bytes(store) < needed and STORE.is_dir() and shutil.which('nix-store'):
        print('BrianOS: low disk space. Removing unused Nix store paths with sudo.', file=sys.stderr, flush=True)
        subprocess.run(['sudo', 'nix-store', '--gc'], check=False)
    require_space(store, needed, 'the prebuilt desktop')
    cache = Path.home() / '.cache' / 'brianos'
    cache.mkdir(parents=True, exist_ok=True)
    paths, digest = [], hashlib.sha256()
    count = len(meta['parts'])
    try:
        for index, name in enumerate(meta['parts'], 1):
            destination = cache / name
            print(f'BrianOS: downloading the prebuilt desktop, part {index} of {count}', file=sys.stderr, flush=True)
            request = urllib.request.Request(meta['base'] + name, headers={'User-Agent': 'BrianOS-Installer'})
            with urllib.request.urlopen(request, timeout=60) as response, destination.open('wb') as stream:
                length = int(response.headers.get('Content-Length') or 0)
                done, point = 0, -1
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    stream.write(chunk)
                    digest.update(chunk)
                    done += len(chunk)
                    if length and sys.stderr.isatty():
                        percent = done * 100 // length
                        if percent >= point + 10:
                            point = percent
                            print(f'\r       part {index}/{count}: {percent:3d}% · {human_size(done)} / {human_size(length)}', end='', file=sys.stderr, flush=True)
                if length and sys.stderr.isatty():
                    print('', file=sys.stderr, flush=True)
            paths.append(destination)
        if digest.hexdigest() != meta['sha256']:
            raise ValueError('The prebuilt desktop download is damaged. Check your connection and run the installer again.')
        print('BrianOS: unpacking the prebuilt desktop into the Nix store with sudo.', file=sys.stderr, flush=True)
        zstd = shutil.which('zstd') or 'zstd'
        decompress = subprocess.Popen([zstd, '-dc'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        importer = subprocess.Popen(['sudo', 'nix-store', '--import'], stdin=decompress.stdout)
        decompress.stdout.close()
        def feed():
            try:
                for path in paths:
                    with path.open('rb') as stream:
                        shutil.copyfileobj(stream, decompress.stdin, 4 * 1024 * 1024)
                    path.unlink(missing_ok=True)
            except (BrokenPipeError, OSError):
                pass
            finally:
                with contextlib.suppress(OSError):
                    decompress.stdin.close()
        feeder = threading.Thread(target=feed, daemon=True)
        feeder.start()
        imported = importer.wait()
        decompressed = decompress.wait()
        feeder.join()
        if imported or decompressed:
            raise ValueError('Could not add the prebuilt desktop to /nix/store. Run the installer again.')
        if not (Path(meta['bundle']).is_dir() and Path(meta['graphics']).is_dir()):
            raise ValueError('The prebuilt desktop is incomplete after unpacking. Run the installer again.')
    finally:
        for path in paths:
            path.unlink(missing_ok=True)


def use_prebuilt():
    """Download the prebuilt desktop when a release exists. Return None to build locally."""
    try:
        meta = prebuilt_meta()
    except Exception:
        meta = None
    if not meta:
        return None
    print('BrianOS: a prebuilt desktop release is available. No compile is needed.', file=sys.stderr, flush=True)
    for attempt in (1, 2):
        try:
            download_prebuilt(meta)
            return meta
        except DiskSpaceError:
            raise
        except Exception as error:
            print(f'BrianOS: prebuilt download failed ({error}).', file=sys.stderr, flush=True)
            if attempt == 1:
                print('BrianOS: trying the download again.', file=sys.stderr, flush=True)
    return None


def doctor(home, require_arch=True):
    osinfo = read_os()
    arch = 'arch' in (osinfo.get('ID', '')+' '+osinfo.get('ID_LIKE', '')).replace('"', '').split()
    checks = {'arch_linux': arch, 'x86_64': platform.machine() == 'x86_64',
              'nix': bool(shutil.which('nix')), 'python3': bool(shutil.which('python3')),
              'nix_store': Path('/nix/store').is_dir(),
              'nix_store_tool': bool(shutil.which('nix-store')),
              'nix_daemon': service_active('nix-daemon.service') or service_active('nix-daemon.socket'),
              'dbus_session': bool(os.environ.get('DBUS_SESSION_BUS_ADDRESS')),
              'pam_lock': Path('/etc/pam.d/brianos-lock').is_file(),
              'system_portal': bool(shutil.which('xdg-desktop-portal') or Path('/usr/lib/xdg-desktop-portal').exists()),
              'pipewire_session': bool(os.environ.get('XDG_RUNTIME_DIR') and Path(os.environ['XDG_RUNTIME_DIR'],'pipewire-0').exists()),
              'disk_free_gib': round(free_bytes('/') / 1024**3, 1)}
    checks['services']={name:service_active(name) for name in ['NetworkManager','bluetooth','upower']}
    fatal = ['x86_64','python3','nix_store','nix_store_tool'] + (['arch_linux'] if require_arch else [])
    missing = [k for k in fatal if not checks[k]]
    print(json.dumps({'checks': checks, 'home': str(home), 'fatal_missing': missing,
                      'note': 'D-Bus, PipeWire, PAM and GPU need checking in the real login session.'}, indent=2))
    if missing:
        print('BrianOS doctor: missing requirements: '+', '.join(missing)+'. Run this command first:', file=sys.stderr)
        print('  sudo bash '+shlex.quote(str(REPO/'arch/system-setup.sh')), file=sys.stderr)
    return not missing

class Activation:
    def __init__(self, home, platform_id=None):
        self.platform_id = platform_id
        self.home = home.resolve()
        self.root = self.home/'.local/share/brianos'
        self.state = self.home/'.local/state/brianos-arch'
        self.record = self.state/'installation.json'
        self.data = json.loads(self.record.read_text()) if self.record.exists() else {'files': {}}
        if platform_id and self.data.get('files') and self.data.get('platform') != platform_id:
            raise ValueError('An older installation is present. Keep it intact or uninstall it before migrating.')
        self.stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        self.backup = self.state/'backups'/self.stamp

    def save(self):
        self.state.mkdir(parents=True, exist_ok=True)
        temporary = self.record.with_suffix('.tmp')
        temporary.write_text(json.dumps(self.data,separators=(",",":"))+'\n'); temporary.chmod(0o600); temporary.replace(self.record)

    def put(self, path, content, executable=False):
        """Remember the original once; updates never overwrite that first backup."""
        if not path.is_relative_to(self.home): raise ValueError('User activation cannot write outside home')
        key = str(path)
        mode = 0o755 if executable else 0o644
        payload = content.encode('utf-8')
        checksum = hashlib.sha256(payload).hexdigest()
        if key not in self.data['files']:
            original = None
            if path.is_symlink(): original = {'link': os.readlink(path)}
            elif path.exists():
                if not path.is_file(): raise ValueError('Refusing non-file target: '+key)
                self.backup.mkdir(parents=True,exist_ok=True)
                dest = self.backup/str(len(self.data['files']))
                shutil.copy2(path,dest); original = {'backup':str(dest)}
            self.data['files'][key] = {'original':original}
        elif path.exists() or path.is_symlink():
            if path.is_symlink() or digest(path) != self.data['files'][key].get('sha256'):
                raise ValueError('Managed file was edited; preserve/reconcile it before updating: '+key)
            if checksum == self.data['files'][key]['sha256'] and (path.stat().st_mode & 0o7777) == mode:
                return
        if getattr(self,'undo',None) is not None and key not in self.undo:
            self.undo[key] = {'link':os.readlink(path)} if path.is_symlink() else {'data':path.read_bytes(),'mode':path.stat().st_mode & 0o777} if path.exists() else None
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.brianos-', delete=False) as stream:
            tmp = Path(stream.name)
            try:
                stream.write(payload)
                stream.flush()
                os.fchmod(stream.fileno(), mode)
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        self.data['files'][key]['sha256'] = checksum
        self.save()

    def install_portal_service(self, python):
        # The host xdg-desktop-portal-hyprland unit already declares BusName.
        # Wait for readiness without claiming that name twice in systemd.
        gdbus = Path(python).with_name('gdbus')
        self.put(self.home/'.config/systemd/user/brianos-portal-hyprland.service',
                 '[Unit]\nDescription=BrianOS matched portal backend\n'
                 'PartOf=brianos-graphical-session.target\nAfter=brianos-graphical-session.target\n'
                 'ConditionEnvironment=WAYLAND_DISPLAY\n'
                 '[Service]\nType=exec\nRestart=on-failure\nRestartSec=1s\n'
                 f'ExecStart="{python}" "{self.root}/launcher.py" xdg-desktop-portal-hyprland\n'
                 f'ExecStartPost="{gdbus}" wait --session --timeout=10 org.freedesktop.impl.portal.desktop.hyprland\n')

    def prune(self, current, failed=False):
        """Only release installer-owned links. A build link may be the sole Nix GC root."""
        stamp = r'[0-9]{8}-[0-9]{6}-[0-9]{6}'
        for group in ('generations', 'builds'):
            parent = self.root/group
            if parent.is_symlink() or not parent.is_dir():
                continue
            for folder in parent.iterdir():
                if folder.is_symlink() or not folder.is_dir():
                    continue
                if group == 'generations':
                    if not re.fullmatch(stamp, folder.name):
                        continue
                    # Rollback removes only this attempt. Success retires its predecessors.
                    if (folder.name == self.stamp) != failed:
                        continue
                else:
                    if failed or folder == current:
                        continue
                    if not re.fullmatch(stamp + r'|brianos\.[a-zA-Z0-9]{8}|updates-[a-f0-9]{8}\.[a-zA-Z0-9]{6}', folder.name):
                        continue
                for name in ('bundle','graphics','ardia','discord','optimized-bundle'):
                    link = folder/name
                    if not link.is_symlink() or str(link) in self.data.values():
                        continue
                    if link.readlink().parent == Path('/nix/store') or group == 'generations':
                        link.unlink()
                if group == 'builds' and folder.name.startswith('brianos.'):
                    (folder/'install.log').unlink(missing_ok=True)
                with contextlib.suppress(OSError):
                    folder.rmdir()

    def activate(self, bundle, graphics=None, finalize=None, *, source=None):
        previous=json.loads(json.dumps(self.data)); self.undo={}
        try:
            source = source or bundle
            self.data['build'] = str(source)
            self._activate(bundle,graphics)
            if finalize:finalize()
        except (Exception, KeyboardInterrupt):
            for name,value in reversed(list(self.undo.items())):
                path=Path(name);path.unlink(missing_ok=True)
                if value:
                    if 'link' in value:path.symlink_to(value['link'])
                    else:path.write_bytes(value['data']);path.chmod(value['mode'])
            self.data=previous;self.save()
            with contextlib.suppress(OSError):
                self.prune(None, failed=True)
                if self.backup.is_dir() and not self.backup.is_symlink():
                    for item in self.backup.iterdir():
                        if item.name.isdecimal():
                            item.unlink()
                    self.backup.rmdir()
            raise
        finally:self.undo=None
        if source.parent.parent == self.root/'builds' and source.is_symlink():
            try:
                self.prune(source.parent)
            except OSError as error:
                print('Cleanup deferred:', error, file=sys.stderr)

    def _activate(self, bundle, graphics=None):
        if any(c.isspace() or c in '\'"`$;\\' for c in str(self.home)):raise ValueError('Home path contains unsupported shell characters')
        bundle=bundle.resolve(strict=True)
        for required in ['runtime/bin/brianos','runtime/bin/Hyprland','hypr/hyprland.lua','scripts','config/shells.json']:
            if not (bundle/required).exists(): raise ValueError('Incomplete bundle: '+required)
        # Freeze a generation: updates don't mutate the previous generation.
        generation=self.root/'generations'/self.stamp
        generation.mkdir(parents=True)
        (generation/'bundle').symlink_to(bundle)
        if graphics: (generation/'graphics').symlink_to(graphics.resolve(strict=True))
        # Append the native bridge to the current LADSPA search path. The
        # service reads this on its next launch. Never restart a live server.
        bridge=bundle/'shell/settingsapp/windows/ladspa'
        if (bridge/'brianos-vst.so').is_file():
            paths=os.environ.get('LADSPA_PATH') or (
                '/usr/local/lib/ladspa:/usr/lib/ladspa:/usr/lib64/ladspa:'
                '/run/current-system/sw/lib/ladspa:%h/.nix-profile/lib/ladspa:%h/.ladspa')
            if not any(c in paths for c in ('\n','\r','"',chr(92))):
                paths=paths.replace('%h/',str(self.home)+'/').replace('%','%%')
                self.put(self.home/'.config/systemd/user/pipewire.service.d/60-brianos-audio.conf',
                         '[Service]\nEnvironment="LADSPA_PATH='+str(bridge.resolve())+':'+paths+'"\n')
        localbin=self.home/'.local/bin'
        privatebin=self.root/'bin'
        configdir=self.home/'.config/brianos/hypr'
        scriptdir=self.root/'scripts'
        for file in (bundle/'scripts').iterdir():
            if file.is_file():
                text=file.read_text().replace('/home/demo',str(self.home)).replace('/home/pg',str(self.home))
                text=text.replace(str(self.home)+'/scripts/',str(scriptdir)+'/').replace(str(self.home)+'/.config/hypr/',str(configdir)+'/')
                text=text.replace('/run/current-system/sw/bin/',str(bundle/'runtime/bin')+'/')
                self.put(scriptdir/file.name,text,True)
        for file in (bundle/'hypr').rglob('*.lua'):
            text=file.read_text().replace('/home/demo',str(self.home)).replace('/home/pg',str(self.home))
            text=text.replace(str(self.home)+'/scripts/',str(scriptdir)+'/')
            text=text.replace(str(self.home)+'/.config/hypr/',str(configdir)+'/')
            text=text.replace('/.local/state/nixos-rice/active-shell','/.local/state/brianos-arch/rice/active-shell')
            text=re.sub(r'os\.getenv\("HOME"\)\s*\.\.\s*"(/\.config/hypr/[^" ]*)"',lambda m:json.dumps(str(configdir)+'/'+m[1].split('/.config/hypr/',1)[1]),text)
            text=text.replace('/run/current-system/sw/bin/',str(privatebin)+'/')
            text=text.replace('    hl.exec_cmd("systemctl --user start nixos-fake-graphical-session.target")','    hl.exec_cmd('+json.dumps(str(privatebin/'brianos-session-ready'))+')')
            if self.platform_id:
                text=text.replace('os.getenv("HOME") .. "/.local/bin/rice-shell"', 'rice')
                text=text.replace('touch /tmp/borders-off-global','touch '+str(self.state/'borders-off-global'))
            if file.name=='hyprland.lua':
                text='hl.env("LD_LIBRARY_PATH", os.getenv("BRIANOS_ORIGINAL_LD_LIBRARY_PATH") or "")\n'+text
            self.put(configdir/file.relative_to(bundle/'hypr'),text)
        # Session state lives separately from any existing rice-shell installation.
        self.put(self.root/'shells.json',(bundle/'config/shells.json').read_text().replace('"default":"noctalia"','"default":"brianos"'))
        self.put(self.root/'rices.json',(bundle/'config/rices.json').read_text())
        self.put(self.root/'launcher.py',(REPO/'arch/launcher.py').read_text(),True)
        updater = REPO/'arch/update.py'
        if updater.is_file():
            self.put(self.root/'update.py',updater.read_text(),True)
        commands=['brianos','brianos-finder','brianos-quicklook',
                  'rice-shell','rice-file-manager','brianos-desktop-profile','brianos-session','brianos-doctor','brianos-auth-check',
                  'brianos-session-ready','brianos-cloud','brianos-discord-install','kitty','playerctl','hyprctl','noctalia-legacy','noctalia','caelestia','eqsh']
        python = str(bundle/'runtime/bin/python3') if self.platform_id else '/usr/bin/python3'
        script='#!/bin/sh\nexec '+shlex.quote(python)+' '+shlex.quote(str(self.root/'launcher.py'))+' '
        for command in commands:
            wrapper=script+shlex.quote(command)+' "$@"\n'
            # Hyprland probes run several times per second. The private CLI
            # only needs the inherited compositor socket, not a GUI launcher.
            if command=='hyprctl' and self.platform_id:
                wrapper='#!/bin/sh\nexec '+shlex.quote(str(bundle/'runtime/bin/hyprctl'))+' "$@"\n'
            close=bundle/'runtime/bin/brianos-close'
            if command=='rice-shell' and self.platform_id and close.is_file():
                wrapper=wrapper.replace('#!/bin/sh\n', '#!/bin/sh\n'
                    'if [ "$#" = 1 ] && [ "$1" = toggle ]; then\n'
                    '  '+shlex.quote(str(close))+' && exit 0\n'
                    '  result=$?; [ "$result" = 1 ] || exit "$result"\n'
                    'fi\n')
            self.put(privatebin/command,wrapper,True)
        if self.platform_id:
            # The isolated launcher holds this flock before starting Hyprland.
            # Skip legacy autostart for this session only, including restarts.
            hostbin = '/run/current-system/sw/bin' if self.platform_id == 'nixos' else '/usr/bin'
            self.put(self.home/'.config/systemd/user/brianos-session.service.d/90-brianos-isolated.conf',
                     f'[Service]\nExecCondition={hostbin}/flock -n %t/brianos-session.lock {hostbin}/true\n')
            self.put(localbin/'start-brianos',script+'brianos-session "$@"\n',True)
        for command in commands:
            if self.platform_id: continue
            if command in ['kitty','playerctl','hyprctl','noctalia-legacy','noctalia','caelestia','eqsh']: continue
            self.put(localbin/command,script+shlex.quote(command)+' "$@"\n',True)
        repair=bundle/'discord-repair'
        if repair.is_dir():
            destination=self.root/'discord-repair'
            for name in ('guard.py','install-clients.py','main-hook.cjs','electron-menu.cjs','discord-bridge.js'):
                self.put(destination/name,(repair/name).read_text())
            interpreter=shlex.quote(str(bundle/'runtime/bin/python3'))
            for command,entry,owner in [('brianos-discord-watch','guard.py','export QI_DISCORD_WATCH_OWNER=1\n'),
                                         ('brianos-discord-repair','install-clients.py','')]:
                self.put(localbin/command,'#!/bin/sh\nexport PATH='+shlex.quote(str(bundle/'runtime/bin'))+':"$PATH"\n'+owner+
                         'exec '+interpreter+' '+shlex.quote(str(destination/entry))+' "$@"\n',True)
            # The shell starts its own repair guard for single-command installs.
            # Keep the legacy global units limited to legacy installs.
            for unit in (() if self.platform_id else (repair/'systemd').glob('*.service')):
                self.put(self.home/'.config/systemd/user'/unit.name,unit.read_text())
            for target in (() if self.platform_id else ('default.target','graphical-session.target')):
                self.put(self.home/'.config/systemd/user'/(target+'.d')/'brianos-discord.conf',
                         '[Unit]\nWants=brianos-discord-watch.service\n')
        if not self.platform_id:
            self._legacy_desktop_files(bundle,localbin)
        # Per-session portal selection is read only under XDG_CURRENT_DESKTOP=BrianOS.
        finder_service=bundle/'runtime/share/dbus-1/services/org.brianos.FinderPortal.service'
        if finder_service.exists():
            self.put(self.home/'.local/share/dbus-1/services/org.brianos.FinderPortal.service',finder_service.read_text())
        finder_portal=bundle/'runtime/share/xdg-desktop-portal/portals/brianos-finder.portal'
        if finder_portal.is_file():
            self.put(self.home/'.local/share/xdg-desktop-portal/portals/brianos-finder.portal',finder_portal.read_text())
        backend='hyprland'
        if self.platform_id:
            descriptor=bundle/'runtime/share/xdg-desktop-portal/portals/hyprland.portal'
            if descriptor.is_file():
                backend='brianos-hyprland'
                self.put(self.home/'.local/share/xdg-desktop-portal/portals/brianos-hyprland.portal',
                         descriptor.read_text().replace('UseIn=Hyprland;', 'UseIn=BrianOS;'))
        self.put(self.home/'.config/systemd/user/brianos-graphical-session.target',GRAPHICAL_TARGET)
        updater = shlex.quote(str(privatebin/'brianos'))
        self.put(self.home/'.config/systemd/user/brianos-update.service',
                 '[Unit]\nDescription=Prepare BrianOS updates\n'
                 '[Service]\nType=oneshot\nNice=10\nCPUWeight=20\nIOWeight=20\nCPUQuota=200%\nIOSchedulingClass=idle\n'
                 'ExecStart='+updater+' update auto\n')
        self.put(self.home/'.config/systemd/user/brianos-update.timer',
                 '[Unit]\nDescription=Check BrianOS updates\nPartOf=brianos-graphical-session.target\n'
                 '[Timer]\nOnStartupSec=5min\nOnUnitActiveSec=6h\nRandomizedDelaySec=2min\n'
                 '[Install]\nWantedBy=brianos-graphical-session.target\n')
        self.install_portal_service(python)
        active=self.state/'rice/active-shell'
        if not active.exists():self.put(active,'brianos\n')
        self.put(self.home/'.config/xdg-desktop-portal/brianos-portals.conf',f'[preferred]\ndefault={backend};gtk;\norg.freedesktop.impl.portal.FileChooser=brianos-finder;gtk;\n')
        self.put(self.home/'.local/share/wayland-sessions/brianos.desktop',
                 '[Desktop Entry]\nName=BrianOS\nComment=Isolated BrianOS desktop\nType=Application\nDesktopNames=BrianOS;Hyprland\nExec='+shlex.quote(str(localbin/('start-brianos' if self.platform_id else 'brianos-session')))+'\n')
        self.data.update(bundle=str(generation/'bundle'),graphics=str(generation/'graphics') if graphics else '',
                         home=str(self.home),repo=str(REPO),config=str(configdir/'hyprland.lua'),version=1)
        if self.platform_id:
            self.data['platform']=self.platform_id
            self.data['ardia']=os.environ.get('BRIANOS_ARDIA_PACKAGE','')
            self.data['discord']=os.environ.get('BRIANOS_DISCORD_PACKAGE','')
        self.save()
        if not self.platform_id:
            print('Installed. Start ~/.local/bin/brianos-session from a TTY.')

    def _legacy_desktop_files(self,bundle,localbin):
        for file in (bundle/'runtime/share/applications').glob('brianos-*.desktop'):
            text=file.read_text()
            for original,command in [('brianos-finder','brianos-finder'),('brianos-quicklook','brianos-quicklook')]:
                if original in text:
                    text='\n'.join('Exec='+shlex.quote(str(localbin/command))+' %U' if line.startswith('Exec=') else line for line in text.splitlines())+'\n'
            self.put(self.home/'.local/share/applications'/file.name,text)
        emoji_fonts=bundle/'runtime/share/fonts/truetype/apple-color-emoji'
        if emoji_fonts.is_dir():
            self.put(self.home/'.config/fontconfig/conf.d/56-brianos-emoji.conf',
                     '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd"><fontconfig><dir>'+str(emoji_fonts)+'</dir><alias binding="strong"><family>emoji</family><prefer><family>Apple Color Emoji</family></prefer></alias><match target="pattern"><test name="family" compare="eq"><string>Noto Color Emoji</string></test><edit name="family" mode="prepend" binding="strong"><string>Apple Color Emoji</string></edit></match></fontconfig>')
        self.put(self.home/'.local/share/dbus-1/services/org.gnome.Nautilus.service',
                 '[D-BUS Service]\nName=org.gnome.Nautilus\nExec='+str(localbin/'brianos-finder')+' --gapplication-service\n')
    def uninstall(self):
        preserved=[]
        for name,entry in reversed(list(self.data['files'].items())):
            path=Path(name)
            if not path.is_relative_to(self.home):raise ValueError('Invalid saved target')
            if path.exists() and digest(path)!=entry.get('sha256'):
                preserved.append(name);continue
            original=entry['original']
            path.unlink(missing_ok=True)
            if original:
                if 'link' in original:path.symlink_to(original['link'])
                else:shutil.copy2(original['backup'],path)
        self.data['files']={k:v for k,v in self.data['files'].items() if k in preserved};self.save()
        print(json.dumps({'restored':not preserved,'edited_files_preserved':preserved,
                          'note':'User preferences, backups, Nix generations and system packages are retained.'},indent=2))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['doctor','install','uninstall','register-session'])
    parser.add_argument('--graphics',choices=['mesa','nvidia','none'],default='mesa')
    parser.add_argument('--bundle',type=Path,help='Use an already built #arch bundle')
    parser.add_argument('--build',action='store_true',help='Compile from source when no prebuilt release exists')
    parser.add_argument('--no-register',action='store_true',help='Do not add the BrianOS login entry')
    args = parser.parse_args(argv)
    if os.geteuid()==0:parser.error('Run as the regular desktop user, not root. Only system-setup.sh uses sudo.')
    home=Path.home()
    if args.command=='doctor':return 0 if doctor(home) else 1
    if args.command=='register-session':return 0 if register_session(home) else 1
    activation=Activation(home)
    if args.command=='uninstall':
        if os.environ.get('XDG_CURRENT_DESKTOP','').startswith('BrianOS'):parser.error('Leave the BrianOS session before uninstalling')
        activation.uninstall();return 0
    if not args.bundle:
        if not ensure_host_setup():
            print('BrianOS: host setup failed. Read the message above and run the installer again.', file=sys.stderr)
            return 1
        if not Path('/etc/pam.d/brianos-lock').is_file():
            raise ValueError('Install host PAM prerequisites first: sudo bash '+shlex.quote(str(REPO/'arch/system-setup.sh')))
    if not ensure_nix_ready():return 1
    if not doctor(home):return 1
    builds=activation.root/'builds'
    builds.mkdir(parents=True, exist_ok=True)
    with (builds/'install.lock').open('a') as guard:
        fcntl.flock(guard,fcntl.LOCK_EX | fcntl.LOCK_NB)
        generation=builds/activation.stamp
        generation.mkdir()
        try:
            build_and_activate(activation, generation, args)
        except BaseException:
            if activation.record.exists() and str(generation) in activation.record.read_text():
                raise
            for link in (generation/'bundle', generation/'graphics'):
                if link.is_symlink():
                    link.unlink()
            with contextlib.suppress(OSError):
                generation.rmdir()
            raise
    if not args.no_register and not args.bundle:
        if not register_session(home):
            print('BrianOS: the desktop is installed, but the login entry was not added. Run:', file=sys.stderr)
            print('  bash '+shlex.quote(str(REPO/'arch/install.sh'))+' register-session', file=sys.stderr)
    print('BrianOS is installed. Log out or restart the computer, then choose BrianOS in the session menu.', file=sys.stderr)
    return 0

def build_and_activate(activation, generation, args):
    bundle=args.bundle
    graphics=None
    if not bundle:
        meta=use_prebuilt()
        if meta:
            if args.graphics!='none':
                graphics=Path(meta['graphics'])
            if not register_store_roots(meta['bundle'],graphics):
                raise ValueError('Could not keep the prebuilt desktop in the Nix store. Run the installer again.')
            activation.activate(Path(meta['bundle']),graphics)
            with contextlib.suppress(OSError):
                generation.rmdir()
            return 0
        if not getattr(args,'build',False):
            raise ValueError('No prebuilt BrianOS desktop release is available right now. The installer does not compile by default. Try again later, or run with --build to compile from source (needs about 25 GiB free and can take hours).')
        make_space(STORE if STORE.is_dir() else '/',LOCAL_BUILD_SPACE,'building BrianOS from source')
        bundle=generation/'bundle'
        subprocess.run(NIX_BUILD+['build',str(REPO)+'#arch','--out-link',str(bundle)],check=True)
    if args.graphics!='none' and graphics is None:
        graphics=generation/'graphics'
        # The same wrapper serves Mesa and the host's NVIDIA driver.
        command=NIX+['build',str(REPO)+'#arch-mesa','--out-link',str(graphics)]
        subprocess.run(command,check=True)
    activation.activate(bundle,graphics)
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except subprocess.CalledProcessError as e:
        print('BrianOS install: Nix build failed with exit status '+str(e.returncode)+'.',file=sys.stderr)
        print('BrianOS install: Read the Nix error above. Check systemctl status nix-daemon.service, free space in /nix/store and your connection.',file=sys.stderr)
        print('BrianOS install: If the message says the disk is full or no space is left, free space on / and ~/.cache/nix. A local build needs about 25 GiB free.',file=sys.stderr)
        print('BrianOS install: If /nix/store is missing or the daemon is stopped, run: sudo bash '+shlex.quote(str(REPO/'arch/system-setup.sh')),file=sys.stderr)
        sys.exit(1)
    except (OSError,ValueError) as e:print('BrianOS install: '+str(e),file=sys.stderr);sys.exit(1)

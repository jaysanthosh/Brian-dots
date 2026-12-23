#!/usr/bin/env python3
"""Generate the repository landing page and its three translated tours."""
import argparse
import re
from html import escape
from pathlib import Path
from showcase_content import COPY
from update_contributors import START, END, split_gallery

ROOT = Path(__file__).resolve().parents[2]
RELEASES = 'https://github.com/jaysanthosh/Brian-dots/releases'
REPORT_BUG = 'https://github.com/jaysanthosh/Brian-dots/issues/new'
LINK_LABELS = {
    'en': ('Website', 'License', 'Credits', 'Report a bug'),
    'pt': ('Site', 'Licença', 'Créditos', 'Reportar bug'),
    'es': ('Sitio web', 'Licencia', 'Créditos', 'Reportar error'),
}
TEXT = {
    'en': (
        'The BEST Linux desktop inspired by macOS.',
        'Check a download, change tracks or open your files from the Dynamic Island. Liquid Glass picks up the colors of your wallpaper across the desktop.',
        'Where does your time go?', 'Switch between daily, weekly and monthly app usage. Open Settings to choose which controls stay in the menu bar.',
        'Your files, local and remote', 'Keep files in the tray while you switch apps. Connect Google Drive, Dropbox or iCloud Drive from File Servers.',
        'Watch the desktop tour', 'App activity', 'Settings', 'Cloud drives', 'File tray',
    ),
    'pt': (
        'O MELHOR desktop Linux inspirado no macOS.',
        'Acompanhe downloads, troque de faixa ou abra arquivos na Dynamic Island. O Liquid Glass reflete as cores do seu wallpaper nos painéis da mesa.',
        'Onde você passa mais tempo?', 'Compare o uso dos apps por dia, semana ou mês. Nos ajustes, escolha quais controles ficam na barra de menus.',
        'Arquivos na mesa e na nuvem', 'Deixe arquivos na bandeja enquanto troca de app. Conecte o Google Drive, Dropbox ou iCloud Drive em Servidores de Arquivos.',
        'Ver o tour do desktop', 'Uso de apps', 'Ajustes', 'Drives em nuvem', 'Bandeja de arquivos',
    ),
    'es': (
        'El MEJOR escritorio Linux inspirado en macOS.',
        'Consulta descargas, cambia de canción o abre archivos desde Dynamic Island. Liquid Glass refleja los colores del fondo en los paneles del escritorio.',
        '¿Dónde pasas más tiempo?', 'Compara el uso de apps por día, semana o mes. En Ajustes, elige los controles de la barra de menús.',
        'Archivos locales y en la nube', 'Deja archivos en la bandeja mientras cambias de app. Conecta Google Drive, Dropbox o iCloud Drive desde Servidores de archivos.',
        'Ver el recorrido', 'Uso de apps', 'Ajustes', 'Discos en la nube', 'Bandeja de archivos',
    ),
}

CREDITS = {
    'en': ('Credits and licenses', '''### Design inspiration

Apple’s macOS Tahoe inspired the layout of BrianOS, from the translucent menu bar to the way the Dock responds to the pointer. Liquid Glass and Dynamic Island informed how we present controls and live activity on Linux.

### Legal notice

BrianOS is an independent Linux project. Apple Inc. does not develop, sponsor or endorse it. Apple and macOS are [trademarks of Apple Inc.]({trademarks}). The [BrianOS license]({base}LICENSE) does not grant rights to Apple’s fonts, icons or other artwork.

[Third-party licenses]({base}THIRD_PARTY.md)'''),
    'pt': ('Créditos e licenças', '''### Inspiração visual

O macOS Tahoe da Apple inspirou a organização do BrianOS, da barra de menus translúcida à resposta do Dock ao movimento do ponteiro. O Liquid Glass e a Dynamic Island orientaram a apresentação dos controles e das atividades em tempo real no Linux.

### Aviso legal

O BrianOS é um projeto independente para Linux, sem vínculo, patrocínio ou endosso da Apple Inc. Apple e macOS são [marcas da Apple Inc.]({trademarks}). A [licença do BrianOS]({base}LICENSE) não concede direitos sobre fontes, ícones ou outras obras da Apple.

[Licenças de terceiros]({base}THIRD_PARTY.md)'''),
    'es': ('Créditos y licencias', '''### Inspiración visual

macOS Tahoe de Apple inspiró la organización de BrianOS, desde la barra de menús translúcida hasta la respuesta del Dock al movimiento del puntero. Liquid Glass y Dynamic Island guiaron la presentación de los controles y las actividades en tiempo real en Linux.

### Aviso legal

BrianOS es un proyecto independiente para Linux, sin afiliación, patrocinio ni respaldo de Apple Inc. Apple y macOS son [marcas de Apple Inc.]({trademarks}). La [licencia de BrianOS]({base}LICENSE) no concede derechos sobre fuentes, iconos ni otras obras de Apple.

[Licencias de terceros]({base}THIRD_PARTY.md)'''),
}


def centered(items):
    return '<p align="center">\n  ' + '\n  '.join(items) + '\n</p>'


def image_link(href, src, label, size, compact=None):
    label = escape(label)
    image = f'<img src="{src}" {size} alt="{label}">'
    if compact:
        image = f'<picture><source media="(max-width: 400px)" srcset="{compact}">{image}</picture>'
    return f'<a href="{href}" title="{label}">{image}</a>'


def render(lang, main=False, existing=None, rebuild=False):
    t = COPY[lang]
    credits_title, credits = CREDITS[lang]
    credits_anchor = credits_title.lower().replace(' ', '-')
    trademarks = 'https://www.apple.com/legal/intellectual-property/trademark/appletmlist.html'
    title, intro, usage, detail, files, drives, tour, activity, settings, cloud, tray = TEXT[lang]
    base = '' if main else '../../'
    docs = 'docs/' if main else '../'
    media = 'docs/presentation/' if main else ''
    site = f'https://github.com/jaysanthosh/Brian-dots/{lang}.html'
    assets = base + 'website/assets/'
    icons = media + 'icons/'
    settings_icons = base + 'modules/brianos/settings-icons/assets/'
    apps = base + 'modules/brianos/apps-icon/'
    website, license_label, credits_label, bug_label = LINK_LABELS[lang]
    navigation = centered([
        f'<a href="{href}" title="{escape(tooltip)}"><kbd>&ensp;<strong>{label}</strong>&ensp;</kbd></a>'
        for href, label, tooltip in [
            (site, website, tour),
            (docs + 'REPRODUCING.md', 'NixOS', 'NixOS'),
            (docs + 'ARCH.md', 'Arch Linux', 'Arch Linux'),
        ]
    ])

    # Localized Shields PNGs stay available without external image requests.
    def badge(href, name, label, compact=None):
        return image_link(href, f'{media}badges/{name}.png', label, 'height="20"', compact)

    license_badge = {'en': 'license', 'pt': 'licenca', 'es': 'licencia'}[lang]
    badges = centered([
        badge(RELEASES, 'versiones' if lang == 'es' else 'releases', t['releases']),
        badge(base + 'LICENSE', license_badge, license_label + ' GPL-3.0', media + 'badges/gpl.png'),
        badge('#' + credits_anchor, 'credits' if lang == 'en' else 'creditos', credits_label),
        badge(REPORT_BUG, 'bug-' + lang, bug_label),
    ])
    languages = centered([
        image_link(media + code + '.md', icons + code + '.png', label, 'width="36"')
        for code, label in [('pt', 'Português'), ('en', 'English'), ('es', 'Español')]
    ])
    lock = t['lock'].replace('\n', ' ')
    headings = {
        'Dynamic Island': settings_icons + 'dark/island.png',
        usage: settings_icons + 'activity.png',
        files: apps + 'finder.png',
        lock: settings_icons + 'lock.png',
        'App Store': apps + 'app-store.png',
        t['install']: settings_icons + 'updates.png',
        credits_title: settings_icons + 'about.png',
    }
    discord, spotify = {
        'en': ('Discord calls', 'Spotify queue'),
        'pt': ('Chamadas do Discord', 'Fila do Spotify'),
        'es': ('Llamadas de Discord', 'Cola de Spotify'),
    }[lang]
    headings[discord] = icons + 'discord.png'
    headings[spotify] = icons + 'spotify.png'

    def decorate(match):
        level, label = match.groups()
        if label not in headings:
            return match.group(0)
        # GitHub adds a leading hyphen to heading slugs after a decorative image.
        # Preserve links to sections that originally had plain text headings.
        anchor = ''
        if label in (discord, spotify, t['install'], credits_title):
            slug = label.lower().replace('&', '').replace(' ', '-')
            anchor = f' id="{slug}"'
        return f'{level} <img{anchor} src="{headings[label]}" width="36" align="absmiddle" alt=""> {label}'

    def pair(a, b, anchor):
        def cell(item):
            label, file = item
            return f'<td width="50%"><a href="{site}#{anchor}"><img src="{assets}{file}" alt="{label}" width="100%"></a><br><strong>{label}</strong></td>'
        return f'<table><tr>{cell(a)}{cell(b)}</tr></table>'

    header = f'''<p align="center"><a href="{site}"><img src="{assets}leaf.webp" width="132" alt="BrianOS"></a></p>
<h1 align="center">BrianOS</h1>
<p align="center"><strong>{title}</strong></p>'''

    body = f'''[![BrianOS]({assets}desktop-dark.webp)]({site})

{intro}

## Dynamic Island

{t['islandText']}

[![Dynamic Island]({assets}widget-editor.gif)]({site}#widgets)

## {usage}

{detail}

{pair((activity,'usage.gif'),(settings,'preferences.gif'),'workspace')}

## {files}

{drives}

{pair((tray,'file-tray.webp'),(cloud,'drives.webp'),'files')}

[Cloud drives]({docs}CLOUD-DRIVES.md) · [Quick Look]({site}#files) · [Liquid Glass]({site}#glass) · [Spotlight]({site}#desktop)

## {lock}

[![{lock}]({assets}lock-screen.webp)]({site}#lock)

## {t['install']}

{t['installText']}

- [NixOS]({docs}REPRODUCING.md)
- [Arch Linux]({docs}ARCH.md)
- [{t['releases']}]({RELEASES})

{t['capture']}

[Media]({media}MEDIA.md) · [Validation]({media}VALIDATION.md) · [Capture sources]({media}PRODUCTION.md) · [Keyboard shortcuts]({media}SHORTCUTS.md)'''

    if main:
        body = f'''[![BrianOS]({assets}desktop-dark.webp)]({site})

{intro}

## Screenshots

### Control Center

![BrianOS Control Center with Wi-Fi, Bluetooth, Focus, media, display and sound tiles](docs/screenshots/control-center.jpg)

*Control Center: a glass panel with Wi-Fi, Bluetooth, Focus, media playback, display and sound sliders, quick toggles and the Edit Controls button. The top menu bar, Dynamic Island and Dock stay visible.*

### Launchpad (Applications)

![BrianOS Launchpad with an applications grid and category filters](docs/screenshots/launchpad.jpg)

*Launchpad: search all applications, filter by category (All, Social media, Internet, Development, Audio, Video, System, Utilities) and open apps from a glass grid over the wallpaper.*

### Settings and Calculator

![BrianOS Settings About page and the Calculator app side by side](docs/screenshots/settings-about-calculator.jpg)

*Settings and Calculator: the Settings app open on the About page with the laptop card, computer information (model, processor, memory) and sidebar sections. The Calculator app is open beside it with a glass keypad. Both use the Liquid Glass window material.*

## Installation on Arch Linux

Open a terminal as your normal user (not root) and run:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

Choose **1** to install. The installer:

1. Downloads BrianOS to `~/.local/share/brianos/source`.
2. Runs `arch/system-setup.sh` with sudo. It does a full `pacman -Syu`, installs Nix and the needed services, trusts the BrianOS cache and sets up PAM. Normal pacman questions stay interactive.
3. Runs `arch/install.sh doctor` and `arch/install.sh install`. Prebuilt binaries are downloaded from the BrianOS Cachix cache. If the cache does not have your revision, Nix builds it locally.
4. Asks to add the **BrianOS** session to your display manager.

### Installer options

| Option | What it does |
| --- | --- |
| `--yes` | Skip the confirmation question |
| `--graphics mesa` | Use the Mesa wrapper (default) |
| `--graphics nvidia` | Use the host NVIDIA driver with Mesa |
| `--graphics none` | Do not install a graphics wrapper |
| `--uninstall` | Remove BrianOS and restore the files the installer backed up |
| `--help` | Show help |

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --yes
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --graphics nvidia
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

### Manual installation

```bash
git clone https://github.com/jaysanthosh/Brian-dots.git ~/.local/share/brianos/source
cd ~/.local/share/brianos/source
sudo bash arch/system-setup.sh
bash arch/install.sh doctor
bash arch/install.sh install
bash arch/install.sh register-session
```

Log out or restart, then pick **BrianOS** in the session menu. Open **Settings → About** to see the BrianOS system card.

### Update

Run the same install command again. BrianOS uses its transactional updater: finished changes are kept, and a failed update rolls back. You can also update from **Settings → System Updates**.

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

### Uninstall

Leave the BrianOS session first, then run:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

The uninstaller removes BrianOS, the packages and settings it added, and restores your previous login. Personal files are kept.

## What changed in BrianOS

BrianOS is a fully renamed and improved build of the desktop:

- **New name everywhere**: window titles, session entry, commands, config paths, Nix outputs, docs, notifications and Settings use **BrianOS**.
- **About shows BrianOS**: the Settings About page and the Apple-style About window now show **BrianOS**, a System row and the installed Linux system name.
- **New BrianOS app icon**: a fresh icon for the About card, logo chooser, boot and app assets.
- **Liquid Glass rework**: new `Prism.frag` shader with a softer bevel, smoother five-tap blur, cleaner red and blue dispersion, a directional sheen, a soft bottom inner shade and dithering to stop gradient banding. Default refraction, highlight, magnification and dispersion are tuned higher.
- **Better Control Center**: clearer hover glow and border, lighter grid tint, lighter edit pill from the panel material, a fixed click blocker for all subpanels, correct state reset when the workspace changes, and Wi-Fi/media polling that only runs while Control Center is open.
- **One-command Arch installer**: simple `install.sh` with install, update, `--yes`, `--graphics` and `--uninstall`. It prepares the host, builds or downloads the Nix bundle and registers the login session.
- **Prebuilt binaries**: CI publishes signed builds for every push to the **brianos** Cachix cache and pins the exact Nix store paths in a per-revision release. The installer uses those binaries first and falls back to a local build if they are missing.
- **Bug fixes**: fixed the no-op branding script, removed a broken external App Store cache URL, fixed renamed site links, and fixed Windows line endings that could break the Arch scripts.

## Features

### Liquid Glass

Every panel, menu, the Dock, Control Center, Spotlight and the Dynamic Island use the Prism glass material. It refracts the wallpaper through rounded edges, adds a thin light bevel, subtle color dispersion, automatic darkening over bright areas and readable text on any wallpaper. Glass is adjustable per element in Settings.

### Dynamic Island

Music, calendar, weather, timers, alarms and live activities share one pill at the top of the screen. It supports media controls, artwork, an expandable music player, a widget shelf, Discord call controls and a Spotify queue view.

### Control Center

A grid of rounded glass tiles with an editor. Control Wi-Fi, Bluetooth, Focus, brightness, volume, dark mode, Night Shift, keep awake, screen share, screen mirroring, timer, alarm, stopwatch, game mode and more. Tiles can be dragged, resized, added or removed from the gallery.

### Menu bar, Dock and desktop

- macOS-style top menu bar with app menus, tray icons, clock and status area.
- Dock with magnification, hover previews, running indicators and auto-hide.
- Desktop widgets with a widget gallery and drag editor.
- Right-click desktop menu, desktop icons and file drag support.
- Mission Control-style workspace overview and workspace indicators.
- Quick corners, window controls (macOS-style traffic lights), window manager and tiling helpers.
- Lock screen with PAM login, media, notifications, network and clock styles.
- Light and dark appearance, accent colors, icon styles, GTK and cursor themes.
- Wallpapers: static, animated video and theme-aware wallpapers.

## Apps included

| App | What it does |
| --- | --- |
| **Finder** | File manager with a Finder-style sidebar, tabs, file tray, menus and cloud drive support |
| **Quick Look** | Fast file preview with Space, Esc or click outside to close |
| **Spotlight and Launchpad** | App launcher, file and action search, calculator and web actions |
| **App Store** | Install and update Flathub apps without a terminal |
| **Calculator** | Keyboard-friendly calculator app with a glass keypad |
| **Activity Monitor** | CPU, memory, disk, network and process monitor |
| **Capture** | Region, window and full-screen screenshots, screen recording, OCR, QR scan and translate |
| **QuickGaming** | Game library, controller mapping, cloud streaming clients and a game mode that pauses desktop effects |
| **Settings** | Control Center editor, appearance, glass controls, wallpaper, displays, network, Bluetooth, sound, battery, lock screen, app activity and system updates |

### More integrations

- Discord call companion with participant avatars and mute controls.
- Spotify queue integration.
- Cloud drives: Google Drive, Dropbox and iCloud Drive.
- Emoji picker, clipboard history, color picker, screen magnifier and wallpaper engine.
- Notification center with grouped notifications, Do Not Disturb and reply support.
- KDE Connect support for phone pairing.

## Repository layout

| Folder | Contents |
| --- | --- |
| `arch/` | Arch installer scripts, session registration, PAM setup, updater and uninstaller |
| `installer/` | One-command installer template, terminal and graphical setup engine |
| `modules/` | Desktop modules: BrianOS shell, compositor plugins, settings polish, branding and app store |
| `packages/` | Nix packages, including the wallpaper engine and macOS app compatibility |
| `nix/` | Flake modules, Arch bundle definition, GPU wrapper and NixOS integration |
| `upstream/brianos/` | BrianOS shell sources and assets |
| `defaults/` | Default desktop settings and profiles |
| `docs/` | Guides, architecture notes, validation reports and screenshots |
| `tests/` | Unit tests, installer tests and VM installer tests |
| `site/`, `website/` | Project website and pages |

## Documentation

| Document | Topic |
| --- | --- |
| [One-command install](docs/ONE-COMMAND.md) | Installer steps, cache, releases and supported systems |
| [Arch guide](docs/ARCH.md) | Manual Arch install, PAM, NVIDIA and the login session |
| [Updates](docs/UPDATES.md) | Transactional updates, rollback and login behavior |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Shell, compositor, Finder and capture checks |
| [Architecture](docs/ARCHITECTURE.md) | How the shell, compositor and apps fit together |
| [Liquid Glass and desktop](docs/GLASS-AND-DESKTOP.md) | Glass rendering and desktop behavior |
| [Wallpaper engine](docs/WALLPAPER-ENGINE.md) | Animated wallpapers and the pinned engine package |
| [Discord](docs/DISCORD.md) | Discord companion setup |
| [App Store](docs/APP-STORE.md) | Flathub app store |
| [Theming](docs/THEMING.md) | Themes, colors and icons |
| [Arch installer notes](arch/README.md) | Arch scripts and their tests |

## Requirements

- Arch Linux, CachyOS, EndeavourOS, Manjaro or another Arch-based system.
- x86_64 with systemd. Not for immutable systems such as Bazzite or Silverblue.
- `sudo`, internet, and free space in the Nix store.
- Your normal Arch GPU driver. Intel, AMD and NVIDIA are supported. Hybrid graphics are experimental.
- A home folder path without spaces, for the included scripts and shortcuts.

## Troubleshooting

- **The installer stops at pacman**: read the package conflict, solve it, then run the installer again. The installer does not force package removals.
- **The session returns to the text terminal**: check the first Hyprland error in the log. Start from a TTY with `(umask 077 && start-brianos > "$HOME/brianos-login-$$.log" 2>&1)` and read the file before sharing it.
- **Screen lock password is rejected**: check PAM messages with `journalctl -b` and `faillock --user "$USER"`. Test the lock from a TTY first.
- **Installer failed**: open the log path printed at the end of the run. On Arch it is usually `~/.local/share/brianos/builds/install.log`.
- **Need details**: read [Troubleshooting](docs/TROUBLESHOOTING.md) and [Arch guide](docs/ARCH.md).

## Contributing and credits

Issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request.

BrianOS includes work from open-source projects. Each component keeps its own license. See [THIRD_PARTY.md](THIRD_PARTY.md) for the full list and [LICENSE](LICENSE) for the project license (GPL-3.0).'''

    gallery = '\n\n'
    if existing is not None and (START in existing or END in existing):
        before, gallery, after = split_gallery(existing)
        existing = before.rstrip() + after

    if existing is not None and not rebuild:
        # Keep the versioned logo, media and hand-maintained application and install guides.
        top, _, content = existing.partition('\n\n')
        prefix, tagline, _ = top.partition('</strong></p>')
        body, _, footer = content.rpartition('\n\n## ')
        if not tagline or not body.startswith('[![BrianOS]') or not re.fullmatch(
                r'(?:<img [^>]+> )?' + re.escape(credits_title), footer.partition('\n')[0]):
            raise ValueError(f'Expected a tagline, tour and final credits section ({lang})')
        header = prefix + tagline

    page = f'''{header}
{navigation}
{badges}
{languages}

{body}

{START}{gallery}{END}

## {credits_title}

{credits.format(base=base, trademarks=trademarks)}
'''
    return re.sub(r'^(###?) (?:<img [^>]+> )?(.+)$', decorate, page, flags=re.MULTILINE)


def update(path, language, main, rebuild):
    existing = path.read_text() if path.exists() else None
    path.write_text(render(language, main, existing, rebuild))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild-tour', action='store_true',
                        help='Replace manually maintained tour content with the initial template')
    args = parser.parse_args()
    for language in TEXT:
        update(ROOT / 'docs/presentation' / f'{language}.md', language, False, args.rebuild_tour)
    update(ROOT / 'README.md', 'en', True, args.rebuild_tour)

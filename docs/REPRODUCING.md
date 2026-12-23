# Rebuilding Hyprland and BrianOS

The recovery point for this revision is the tag **`rice-share-2026-11-28-r1`** on the **`main`** branch of `jaysanthosh/Brian-dots`. The `main` branch contains this revision and later fixes. The tag pins the sources. `flake.lock` pins the inputs and the compatible compositor and dependency versions.

This guide rebuilds the desktop environment and its integrations. It does not replace the disks, bootloader, GPU, users and network setup of another machine. The install does not depend on temporary folders used during development.

## What is versioned

| Part | Sources and recipe |
| --- | --- |
| Hyprland, shortcuts, fullscreen/maximize, normal and special workspaces | `modules/hyprland-lua/`, `modules/hyprland.nix`, `modules/infinite-desktop/` |
| Compositor patches and matching version | `nix/overlay.nix`, `modules/hyprland-0.57-*.patch`, `flake.lock` |
| Shell, panels, Settings and customization | `upstream/brianos/`, integrators in `modules/brianos/`, build order in `modules/rice.nix` |
| Liquid Glass and transition fixes | `modules/brianos/compositor/hyprglass.nix` and patches referenced by that recipe |
| Telemetry, focus protection and maximized outline | `modules/brianos/rendering/geometry/` |
| Dynamic Island, icons, menus, widgets and utilities | `modules/brianos/island-shelf/`, `island-dashboard/`, fonts, assets and related integrators |
| Finder, Enter to rename, portal and Quick Look | `finder/`, `finder-portal/`, `desktop-files/`, `quicklook/` under `modules/brianos/` |
| Animated wallpaper, frame sampling and colors | `live-backdrop/`, `wallpaper-theme/`, `display-wallpaper/` |
| Optional visual profile for the revision | `profiles/current-desktop/profile.json` |
| NixOS / Arch install | `nix/module.nix`, `examples/flake.nix`, `arch/`, `docs/ARCH.md` |
| Diagnostics and tests | `scripts/check-rebuild.py`, `tests/`, component tests and `docs/reviews/` |

The historical tag `desktop-rebuild-2026-11-27` is kept for recovery, but it does not include recent fixes to notifications, Quick Look, the dock and Alt+Tab. To share the session of this revision, use `rice-share-2026-11-28-r1` or the branch above.

The vendored sources include their assets, fonts, shaders and licenses. They are not submodules that need another local checkout. External inputs come from the Nix recipes. External dependencies still need to be available on their servers or caches. Git does not store every Nix store binary.

## 1. Save what is personal

Before you reinstall, keep your own `hardware-configuration.nix`, host flake and personal files. GitHub has the code and the sanitized visual profile. It does not have a copy of your accounts or home folder.

Files that need a **separate local backup** if you want to restore them:

- `~/.config/brianos/`: personal settings, widgets with content, notes, alarms and island history.
- `~/.local/state/brianos/island-shelf/`: tray references, preferences and utility data. Save the original files that the tray references separately.
- `~/.config/kitty/` and other custom app settings.
- Wallpapers, videos, photos, avatars, user files and your own scripts that are not part of the project.
- KDE Connect credentials and pairings, keyring, provider keys, accounts and app sessions.
- Spicetify/Spotify settings, app extensions and optional external models that you use.

You do not need to keep `~/.local/state/brianos/active-review`, `/tmp/qi-*` or `/nix/store/...` paths written in old reports. They describe the builds and activations of the development machine. The sources and recipes in the repository replace that dependency. Local screenshots named in reports are not needed to build the interface.

### Optional voice synthesis

The default path in `say.sh` uses the eSpeak NG installed by the module. The optional Kokoro helpers, including `setup-kokoro.sh` and `kokoro/shell.nix`, are versioned too. The Nix environment of that helper uses a fixed revision and hash. Your Python/model install over the network and an external RVC server are not part of the basic interface build. Keep your own models and settings if you use them. This revision did not run or re-check the optional model install.

## 2. Get the right revision

```sh
git clone --branch main --single-branch \
  https://github.com/jaysanthosh/Brian-dots.git ~/brianos
cd ~/brianos
git fetch origin tag rice-share-2026-11-28-r1
git checkout rice-share-2026-11-28-r1
git status --short
python3 scripts/check-rebuild.py
```

If the repository needs authentication, use your GitHub or SSH access. Never write tokens into the flake. Empty `git status --short` output confirms that the checkout has no local changes. The checker examines tracked relative inputs and shortcut scripts, but it does not replace a build.

## 3. Build without changing the session

On x86_64 Linux with Nix and flakes enabled:

```sh
nix build .#shell-source --no-link --print-out-paths
nix build .#glass-plugin .#geometry-plugin .#finder-theme --no-link
nix build .#brianos .#hyprland .#hyprland-config .#workspace-scripts --no-link
nix flake check --no-build
```

`#shell-source` assembles the QML, Python, assets and changes in the real production order. The other targets build the matching plugins and wrappers. Do not copy `.so` files from an old session to another install. Hyprland and the plugins must be built by the same lock and toolchain. The loader checks compatibility. Do not bypass an ABI rejection.

A full build may download dependencies and compile the compositor, GTK, Rust or Qt parts. Low disk space or inodes, unavailable upstream sources and no network can stop the build. Treat these as failures, not as a finished install.

## 4. Install on NixOS

Use [examples/flake.nix](../examples/flake.nix) as a reference. Keep your own host modules and import `inputs.brianos.nixosModules.default`. To pin the fixed tag in the input:

```nix
inputs.brianos.url = "git+https://github.com/jaysanthosh/Brian-dots.git?ref=rice-share-2026-11-28-r1";
inputs.nixpkgs.follows = "brianos/nixpkgs";
```

In the host configuration:

```nix
brianos = {
  enable = true;
  user = "youruser";
  discord = { enable = true; clients = [ "canary" ]; };
};
```

Update the host flake lock to record this input. If you already use Home Manager or another generator for Hyprland, remove the other generator for the same files before you activate. The module links files in `~/.config/hypr` and helpers in `~/scripts`. Keep personal changes in those destinations.

```sh
sudo nixos-rebuild build --flake /path/to/host-flake#yourhost
sudo nixos-rebuild switch --flake /path/to/host-flake#yourhost
```

Log in to the Hyprland session the way you normally do, then select the interface:

```sh
rice-shell switch brianos
rice-shell status
```

For KDE Connect on a fresh NixOS install, also set `programs.kdeconnect.enable = true` on the host and pair the devices again. Installing the client without allowing network discovery can stop your phone from appearing. Personal apps such as Spotify and browsers stay the responsibility of your host packages, except for the Discord clients enabled by the option above.

You do not need to install the plugin by hand or recreate temporary review scripts. The wrapper loads the plugins and shell built by the recipe. The module does not replace the bootloader, disks, passwords or login method.

## 5. Restore the visual profile of this revision

The profile is **optional**. The generic defaults stay in `defaults/`. To see what the profile will change:

```sh
cd ~/brianos
python3 scripts/visual-profile.py restore profiles/current-desktop/profile.json
```

To apply it:

```sh
python3 scripts/visual-profile.py restore profiles/current-desktop/profile.json --apply
```

The script saves the previous files in `~/.local/state/brianos/profile-backups/<date>/`, merges the JSON preferences and writes atomically. It does not restart apps. Reopen Settings and the shell in the normal way. Reopen Kitty so it reads the restored opacity, margins and colors.

The profile includes island, appearance, corner, Dock, navigation, contextual icon, glass, language/scale and Kitty visual settings. Terminal transparency depends on both the Kitty config and the plugin. Installing only the plugin does not recreate that part of the look.

It does not include private text, pinned folders or files, servers, history, widget content, notes, weather location, photos, wallpaper files or keys. It therefore does not promise to reproduce your personal data or every pixel of a missing wallpaper. To export another sanitized visual profile:

```sh
python3 scripts/visual-profile.py export /path/to/visual-profile.json
```

To undo it, stop the interface before restoring the matching files from the backup folder. Keep any later edits as well. Files that did not exist before the import have no earlier copy in the backup.

## 6. Check after install

- An empty workspace shows Finder in the menu bar. Check the output of a special workspace too.
- Alt+F maximizes and restores the arrangement. Fullscreen requested by an app keeps working.
- The Dock hides and shows, and magnifies icons when you drag files. Panels and widgets keep live glass.
- Settings opens every page. Search finds controls, and resetting the keyboard does not erase mouse or compositor settings.
- Enter renames in the desktop and Finder. Space opens Quick Look and Escape closes it.
- Music, supported queues, the floating player and Discord calls use the documented integrations.
- Animated wallpaper: check playback, optional limits and the palette from the first frame.
- Switch workspaces with two transparent terminals. The edge and sampling fixes are included. The remaining visual report from the original machine still needed user confirmation at the date of this revision.

For problems, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md), [DISCORD.md](DISCORD.md), [NATIVE-GLASS-RUNTIME.md](NATIVE-GLASS-RUNTIME.md) and the review reports. An isolated test does not guarantee behavior on another GPU, monitor, audio device or login setup.

## Reload the shell

In BrianOS, Super+Shift+F5 reloads QML in the same process through Hyprland's native protocol. It does not stop the shell or restore the desktop profile. The reload can rebuild controls and helpers. It does not replace a restart after changing native libraries or environment variables.

In a terminal, `rice-shell reload` asks for the same reload over IPC and can also start the shell if it is closed. `rice-shell start` opens it. `rice-shell restart` does a full restart of the selected shell only. Output and switching to another rice keep restoring the profile as before.

See [validation and measured times](reviews/soft-reload-2026-11-28.md).

## Arch and other systems

On Arch, use [docs/ARCH.md](ARCH.md) and the `#arch` bundle, with the host services and GPU wrappers described there. Do not run `nixos-rebuild` on Arch. Other distributions were not validated as complete installs by this revision.

## Validation of this recovery point

The current audit checked 142 file references in Nix, 19 shortcut helpers and 14 local transitive dependencies, with no missing files. The real `#shell-source` build passed after two integrator order issues were fixed: the notification banner and the creation of `SettingsPathRow`. The sanitized export/restore tests and the notification integrator test passed. The structural review of Settings passed too.

Scripts now have interpreters set by Nix and explicit runtime dependencies. The repository holds the sources and recipes it needs. It does not need a copy of the Nix store from the original machine. A complete reinstall on an empty disk was not run. Native builds and external download availability must be checked with the commands in section 3 before activation on another machine.

### Share of 2026-11-28

The `rice-share-2026-11-28-r1` tag includes recent fixes to notifications, native Quick Look, Downloads, drag to apps, the desktop grid and Alt+Tab. The clean `nix build .#shell-source --no-link` build passed in this revision, as did the static audit and the three profile export/restore tests. The visual profile was exported again with the current preferences and includes Snap to Grid, without file positions or personal content.

This validates the source assembly. It does not equal a fresh install on another computer or a rebuild of every native plugin in this audit. Hyprland and the plugins must keep using the same `flake.lock` and toolchain. The install for another user does not depend on the test overlays in `active-review`. Hardware, GPU, disk, user and credential settings belong to the target computer. Run the native builds from section 3 before activation.

The first `rice-share-2026-11-28` tag was replaced by `rice-share-2026-11-28-r1`. An extra check found that the old public lock selected Hyprland 0.56.2, while the current session uses 0.57.2. Revision r1 pins commit `11cbc6c577b84ffb1edf4df3fc5b6128c3ae6947` and its dependencies, enabling the modern plugin recipes and the same patches. Do not use the tag without r1 to reproduce the current session.

Checks for r1: `nix eval .#hyprland.version --raw` returns `0.57.2+date=2026-11-09_11cbc6c`. The two versioned patches pass `git apply --unidiff-zero --reverse --check` on the modified checkout used in the current session. The combined modern build of `#shell-source` and `#geometry-plugin` was stopped before it finished. The source build above passed before the lock fix and must not be read as validation of the modern native r1 set. Run the section 3 builds on the target before activation.

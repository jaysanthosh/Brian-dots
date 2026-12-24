#!/usr/bin/env python3
"""Build the BrianOS README and keep its contributor list intact."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_contributors import END, START, split_gallery

ROOT = Path(__file__).resolve().parents[1]

BEFORE = '''<div align="center">

# BrianOS

**A calm, glassy Linux desktop built for Arch.**

> Liquid Glass · Dynamic Island · Control Center · Finder · one-command install

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-8b5cf6?style=flat-square)](LICENSE)
[![Arch Linux](https://img.shields.io/badge/platform-Arch%20Linux-1793d1?style=flat-square&logo=archlinux&logoColor=white)](#requirements)
[![Wayland](https://img.shields.io/badge/Wayland-ready-0ea5e9?style=flat-square)](https://wayland.freedesktop.org/)
[![Hyprland and Quickshell](https://img.shields.io/badge/session-Hyprland%20%2B%20Quickshell-2b2b2b?style=flat-square)](#features)
[![Nix](https://img.shields.io/badge/build-Nix%20flake-5277c3?style=flat-square&logo=nixos&logoColor=white)](#quick-install)
[![One command](https://img.shields.io/badge/install-one%20command-0ea5e9?style=flat-square)](#quick-install)

[![Tests](https://github.com/jaysanthosh/Brian-dots/actions/workflows/tests.yml/badge.svg)](https://github.com/jaysanthosh/Brian-dots/actions/workflows/tests.yml)
[![Binary cache](https://github.com/jaysanthosh/Brian-dots/actions/workflows/arch-cache.yml/badge.svg)](https://github.com/jaysanthosh/Brian-dots/actions/workflows/arch-cache.yml)
[![Contributors](https://img.shields.io/github/contributors/jaysanthosh/Brian-dots?style=flat-square&color=8b5cf6)](https://github.com/jaysanthosh/Brian-dots/graphs/contributors)
[![Last commit](https://img.shields.io/github/last-commit/jaysanthosh/Brian-dots/main?style=flat-square&color=0ea5e9)](https://github.com/jaysanthosh/Brian-dots/commits/main)
[![Stars](https://img.shields.io/github/stars/jaysanthosh/Brian-dots?style=flat-square&color=f59e0b)](https://github.com/jaysanthosh/Brian-dots/stargazers)

[Install](#quick-install) · [Screenshots](#screenshots) · [Features](#features) · [Apps](#apps-included) · [Docs](#documentation) · [Contribute](#contributing-and-credits)

</div>

BrianOS is a complete desktop experience for Arch Linux and Arch-based systems. It pairs a patched Hyprland compositor with a Quickshell interface, Liquid Glass panels, a Dynamic Island, a full Control Center, Finder, Settings and a set of daily apps. Every part is renamed, themed and tuned for BrianOS.

> **One command. A finished Arch desktop.** BrianOS prepares the host, builds or downloads the desktop and adds a separate login session. Your current desktop stays installed.

## Highlights

| | |
| --- | --- |
| 🧊 **Liquid Glass** | Prism glass with refraction, soft bevels, color dispersion, adaptive darkening and readable text on any wallpaper. |
| 🏝️ **Dynamic Island** | Music, calendar, weather, timers, calls, notifications and live activity in one pill. |
| 🎛️ **Control Center** | Draggable glass tiles, quick toggles, sliders, Wi-Fi, Bluetooth, Focus and a clean editor. |
| 🪟 **Daily apps** | Finder, Quick Look, Spotlight, Launchpad, Calculator, Activity Monitor, Capture, App Store and QuickGaming. |
| ⚡ **One-command install** | Host setup, prebuilt desktop download, login session and clear messages. Nothing compiles. |
| 🛡️ **Safe updates** | Transactional updates with rollback, Settings integration and a separate desktop generation. |

## At a glance

| | |
| --- | --- |
| 🧱 **Base** | Arch Linux, CachyOS, EndeavourOS, Manjaro and other Arch-based systems |
| 🖥️ **Session** | Hyprland compositor with a Quickshell desktop shell |
| 🧊 **Look** | Liquid Glass windows, panels, menus, Dock and widgets |
| ⚡ **Install** | One command. Host setup, prebuilt desktop download and the login session in one run |
| 🔄 **Updates** | Transactional updater with rollback, or Settings → System Updates |
| 📜 **License** | GPL-3.0 |

## Why BrianOS

- **Feels finished.** The menu bar, Dock, widgets, lock screen, notifications, apps and Settings share one look and one set of habits.
- **Keeps your system.** BrianOS installs as a separate session for your account. Your display manager, GPU driver, network setup and existing Hyprland files stay as they are.
- **Safe updates.** Each install is a separate generation. A failed update rolls back, and the last good one stays installed.
- **Fast install.** CI publishes a prebuilt desktop release. The installer downloads it, imports it into the Nix store and adds the login entry. Nothing compiles on your machine.
- **Easy to remove.** One command removes the session and restores the files the installer backed up.

## Is BrianOS for you?

| You want | BrianOS |
| --- | --- |
| A macOS-style desktop on Arch | Yes. Liquid Glass, Dynamic Island, Dock, Finder, Spotlight, Control Center and Settings. |
| To keep your current desktop | Yes. BrianOS adds a separate session and starts nothing on your current desktop. |
| NVIDIA, AMD or Intel graphics | Yes, through the host driver. Hybrid graphics are experimental. |
| An immutable system (Bazzite, Silverblue) | No. BrianOS needs a normal Arch-based system with systemd. |
| A home folder path with spaces | No. Keep your home path free of spaces for the included scripts and shortcuts. |

## Quick install

Open a terminal as your normal user. Do not use root.

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

Type **1** to install. The installer:

1. Checks your system and downloads the BrianOS source to `~/.local/share/brianos/source`.
2. Runs `arch/system-setup.sh` with sudo. It installs Nix, Python, zstd and the host services with pacman, creates `/nix/store`, starts the Nix daemon, sets Arch-safe Nix defaults and prepares PAM.
3. Runs `arch/install.sh install`. It downloads the prebuilt desktop release, checks its SHA-256, imports it into the Nix store and copies the BrianOS configuration to your home folder. Nothing compiles.
4. Adds the **BrianOS** entry to your display manager. You can restart right away.

After the restart, pick **BrianOS** in the session menu. Open **Settings → About** to see the BrianOS system card.

> [!NOTE]
> The prebuilt desktop needs about 8 GiB free on `/`. The download size depends on the release. The installer checks free disk space first and stops with a clear message when space is low. It does not compile from source. `--build` on `arch/install.sh install` is only for development and needs about 25 GiB free and hours.

### Installer options

| Option | What it does |
| --- | --- |
| `--yes` | Skip the confirmation questions |
| `--graphics mesa` | Use the Mesa wrapper (default) |
| `--graphics nvidia` | Use the host NVIDIA driver with the Mesa wrapper |
| `--graphics none` | Do not install a graphics wrapper |
| `--uninstall` | Remove BrianOS and restore the files the installer backed up |
| `--help` | Show help |

```bash
# Skip the questions
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --yes

# Use the NVIDIA wrapper
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --graphics nvidia

# Uninstall
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

### Manual installation

Use these steps for development or recovery. Do not mix them with a running one-command install. Run the commands as your normal user, without sudo.

```bash
git clone https://github.com/jaysanthosh/Brian-dots.git ~/.local/share/brianos/source
bash ~/.local/share/brianos/source/arch/install.sh install
```

`install` runs host setup with sudo when a package or PAM file is missing, imports the prebuilt desktop, copies the BrianOS configuration and adds the login entry. When the clone already exists, update it with `git -C ~/.local/share/brianos/source pull --ff-only` and run the same command again. `arch/install.sh doctor` shows missing requirements. `arch/install.sh register-session` adds only the login entry again.

### Update

Run the same install command again. BrianOS keeps finished changes and rolls back a failed update. You can also update from **Settings → System Updates**.

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

### Uninstall

Leave the BrianOS session first. Then run:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

The uninstaller removes BrianOS, the packages and settings it added, and restores your previous login. Personal files are kept.

## How it fits together

```text
Arch host + GPU driver
        │
        ├── patched Hyprland compositor
        │         │
        │         └── Wayland portals and session services
        │
        ├── Quickshell desktop shell
        │         ├── Prism Liquid Glass
        │         ├── Dynamic Island and menu bar
        │         ├── Control Center and widgets
        │         └── Finder, Spotlight, Settings and daily apps
        │
        └── Nix bundle: pinned packages, cache paths and safe generations
```

## Screenshots

### Control Center

![BrianOS Control Center with Wi-Fi, Bluetooth, Focus, media, display and sound tiles](docs/screenshots/control-center.jpg)

*Control Center: a glass panel with Wi-Fi, Bluetooth, Focus, media playback, display and sound sliders, quick toggles and the Edit Controls button. The top menu bar, Dynamic Island and Dock stay visible.*

### Launchpad

![BrianOS Launchpad with an applications grid and category filters](docs/screenshots/launchpad.jpg)

*Launchpad: search all applications, filter by category (All, Social media, Internet, Development, Audio, Video, System, Utilities) and open apps from a glass grid over the wallpaper.*

### Settings and Calculator

![BrianOS Settings About page and the Calculator app side by side](docs/screenshots/settings-about-calculator.jpg)

*Settings and Calculator: the Settings app open on the About page with the laptop card, computer information (model, processor, memory) and sidebar sections. The Calculator app is open beside it with a glass keypad. Both use the Liquid Glass window material.*

## Features

### 🧊 Liquid Glass

Every panel, menu, the Dock, Control Center, Spotlight and the Dynamic Island use the Prism glass material. It refracts the wallpaper through rounded edges, adds a thin light bevel, subtle color dispersion, automatic darkening over bright areas and readable text on any wallpaper. Glass is adjustable per element in Settings.

### 🏝️ Dynamic Island

Music, calendar, weather, timers, alarms and live activities share one pill at the top of the screen. It supports media controls, artwork, an expandable music player, a widget shelf, Discord call controls and a Spotify queue view.

### 🎛️ Control Center

A grid of rounded glass tiles with an editor. Control Wi-Fi, Bluetooth, Focus, brightness, volume, dark mode, Night Shift, keep awake, screen share, screen mirroring, timer, alarm, stopwatch, game mode and more. Tiles can be dragged, resized, added or removed from the gallery.

- Hover glow, pressed scale and smooth spacing animations on every tile.
- A clean edit mode with a drop preview, remove badge and right-click menu.
- Wi-Fi and media checks run only while Control Center is open.
- Workspace changes close the panel and reset every open subpanel.

### 🖥️ Menu bar, Dock and desktop

- Top menu bar with app menus, tray icons, clock and status area.
- Dock with magnification, hover previews, running indicators and auto-hide.
- Desktop widgets with a widget gallery and drag editor.
- Right-click desktop menu, desktop icons and file drag support.
- Mission Control-style workspace overview and workspace indicators.
- Quick corners, macOS-style window controls, window manager and tiling helpers.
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

## What changed in BrianOS

BrianOS is a fully renamed and improved build of the desktop:

- **New name everywhere**: window titles, session entry, commands, config paths, Nix outputs, docs, notifications and Settings use **BrianOS**.
- **About shows BrianOS**: the Settings About page and the Apple-style About window show **BrianOS**, a System row and the installed Linux system name.
- **New BrianOS app icon**: a fresh icon for the About card, logo chooser, boot and app assets.
- **Liquid Glass rework**: new `Prism.frag` shader with a softer bevel, smoother five-tap blur, cleaner red and blue dispersion, a directional sheen, a soft bottom inner shade and dithering to stop gradient banding.
- **Better Control Center**: lighter glass, clearer hover feedback, a glassy Edit Controls pill, better sliders, animated rows and a cleaner editor.
- **Smoother island motion**: width, height and page transitions use smoother `OutQuint` curves with the same accessibility reduce-motion behavior.
- **One-command Arch installer**: simple `install.sh` with install, update, `--yes`, `--graphics` and `--uninstall`. It prepares the host, downloads the prebuilt Nix bundle and registers the login session.
- **Prebuilt binaries**: CI builds the desktop and publishes a release with the exact Nix store paths in compressed parts. The installer downloads the parts, checks their SHA-256 and imports them into `/nix/store`. When the Cachix credential is ready, CI also pushes the same paths to the **brianos** cache. The installer never compiles by default. `--build` on `arch/install.sh install` enables a local source build for development.
- **Bug fixes**: fixed the no-op branding script, removed a broken external App Store cache URL, fixed renamed links, protected scripts from Windows line endings and tightened the installer checks.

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
| `tools/` | Build helpers, README generator and contributor updater |

## Documentation

| Document | Topic |
| --- | --- |
| [Documentation index](docs/README.md) | Every guide, design note and report in one place |
| [One-command install](docs/ONE-COMMAND.md) | Installer steps, cache, releases and supported systems |
| [Arch guide](docs/ARCH.md) | Manual Arch install, PAM, NVIDIA and the login session |
| [Updates](docs/UPDATES.md) | Transactional updates, rollback and login behavior |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Shell, compositor, Finder and capture checks |
| [Architecture](docs/ARCHITECTURE.md) | How the shell, compositor and apps fit together |
| [Reproducing the build](docs/REPRODUCING.md) | Rebuilding the sources on NixOS and restoring the visual profile |
| [Liquid Glass and desktop](docs/GLASS-AND-DESKTOP.md) | Glass rendering and desktop behavior |
| [Wallpaper engine](docs/WALLPAPER-ENGINE.md) | Animated wallpapers and the pinned engine package |
| [Discord](docs/DISCORD.md) | Discord companion setup |
| [App Store](docs/APP-STORE.md) | Flathub app store |
| [Theming](docs/THEMING.md) | Themes, colors and icons |
| [Arch installer notes](arch/README.md) | Arch scripts and their tests |

## Requirements

- Arch Linux, CachyOS, EndeavourOS, Manjaro or another Arch-based system.
- x86_64 with systemd. Not for immutable systems such as Bazzite or Silverblue.
- `sudo`, internet, and at least 8 GiB free on `/` for the prebuilt desktop (about 25 GiB for a local build).
- Your normal Arch GPU driver. Intel, AMD and NVIDIA are supported. Hybrid graphics are experimental.
- A home folder path without spaces, for the included scripts and shortcuts.

## Troubleshooting

- **The installer stops at pacman**: read the package conflict, solve it, then run the installer again. The installer does not force package removals.
- **The session returns to the text terminal**: check the first Hyprland error in the log. Start from a TTY with `(umask 077 && ~/.local/bin/brianos-session > "$HOME/brianos-login-$$.log" 2>&1)` and read the file before sharing it.
- **Screen lock password is rejected**: check PAM messages with `journalctl -b` and `faillock --user "$USER"`. Test the lock from a TTY first.
- **Installer failed**: read the last error line. Fix the problem and run the same installer command again. Finished steps are kept. For the manual method, start again from the failed command. `arch/install.sh doctor` lists missing requirements.
- **`register-session` says Install first**: the desktop is not installed yet for your account. Run the full installer, or run the manual `install` command first, then run `register-session` again.
- **Nix says `opening file "/nix/store": No such file or directory`**: run `sudo bash ~/.local/share/brianos/source/arch/system-setup.sh` again. It creates the store and starts the Nix daemon, then run the installer again.
- **The installer stops with a disk space message**: free space on `/` or enlarge the disk. A prebuilt desktop needs about 8 GiB free. A local build needs about 25 GiB.
- **Nix says `database or disk is full`, `No space left on device` or `the compiler is not able to compile a simple test program`**: the disk filled during the build. Delete `~/.cache/nix`, free space on `/`, then run the installer again. A prebuilt release avoids the local build.
- **Need details**: read [Troubleshooting](docs/TROUBLESHOOTING.md) and [Arch guide](docs/ARCH.md).

## Quick answers

**Will BrianOS replace my current desktop?** No. It installs a separate login session and leaves your current desktop, display manager and files in place.

**Do I need Nix knowledge?** No. The installer uses the pinned flake and passes the needed options. You only need a normal Arch system with sudo and internet.

**Can I use NVIDIA?** Yes. The wrapper uses your host driver and reloads after a driver update or reboot. Hybrid graphics are still experimental.

**Where are my settings?** BrianOS keeps personal shell preferences in `~/.config/brianos`. The installer record and generations live in `~/.local/state/brianos-arch`.

**How do I remove it?** Run the uninstall option from the installer while you are outside the BrianOS session. Personal files stay safe.

## Contributing and credits

Issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request.

BrianOS includes work from many projects. Each component keeps its own license. See [THIRD_PARTY.md](THIRD_PARTY.md) for the full list and [LICENSE](LICENSE) for the project license (GPL-3.0).

'''

AFTER = '''

## Credits and licenses

### Design inspiration

Apple’s macOS Tahoe inspired the layout of BrianOS, from the translucent menu bar to the way the Dock responds to the pointer. Liquid Glass and Dynamic Island informed how we present controls and live activity on Linux.

### Legal notice

BrianOS is an independent Linux project. Apple Inc. does not develop, sponsor or endorse it. Apple and macOS are [trademarks of Apple Inc.](https://www.apple.com/legal/intellectual-property/trademark/appletmlist.html). The [BrianOS license](LICENSE) does not grant rights to Apple’s fonts, icons or other artwork.

[Third-party licenses](THIRD_PARTY.md)

---

<div align="center">

**BrianOS** · GPL-3.0 · Built for Arch Linux

[Report a bug](https://github.com/jaysanthosh/Brian-dots/issues/new?title=%5BBug%5D%20) · [Suggest a feature](https://github.com/jaysanthosh/Brian-dots/issues/new?title=%5BFeature%5D%20) · [Contributing](CONTRIBUTING.md) · [Star BrianOS](https://github.com/jaysanthosh/Brian-dots)

</div>
'''


def render(lang='en', main=True, existing=None, rebuild=False):
    if lang != 'en' or not main:
        raise ValueError('BrianOS has one English README.')
    gallery = '\n'
    if existing is not None and (START in existing or END in existing):
        _, gallery, _ = split_gallery(existing)
    page = f'{BEFORE}{START}{gallery}{END}{AFTER}'
    if existing is not None and not rebuild:
        # The generator owns the page; keep the old gallery when only the body changes.
        pass
    return page


def update(path):
    existing = path.read_text(encoding='utf-8') if path.exists() else None
    page = render('en', True, existing)
    if page != existing:
        path.write_text(page, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    update(ROOT / 'README.md')

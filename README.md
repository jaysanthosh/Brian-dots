# BrianOS

[![Arch Linux](https://img.shields.io/badge/Arch_Linux-supported-1793d1?logo=archlinux&logoColor=white)](#installation-on-arch-linux)
[![Linux](https://img.shields.io/badge/Platform-Linux-FCC624?logo=linux&logoColor=black)](#requirements)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Install](https://img.shields.io/badge/Install-one_command-2ea44f)](#installation-on-arch-linux)

BrianOS is a complete, macOS-inspired Linux desktop for **Arch Linux and Arch-based systems**. It includes a Liquid Glass shell, Dynamic Island, Control Center, Settings, Finder, Spotlight, widgets, an App Store and a one-command installer.

> **Install in one command:** `curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash`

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
2. Runs `arch/system-setup.sh` with sudo. This does a full `pacman -Syu`, installs Nix and services, and sets up PAM. Normal pacman questions stay interactive.
3. Runs `arch/install.sh doctor` and `arch/install.sh install`.
4. Asks to add the **BrianOS** session to your display manager.

The first build compiles locally. It needs x86_64, systemd, sudo, internet and free space in the Nix store. Your current desktop and Hyprland files are not replaced.

Options:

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

### Update and uninstall

```bash
cd ~/.local/share/brianos/source
git pull --ff-only
bash arch/install.sh install
```

Leave the BrianOS session first, then run:

```bash
bash ~/.local/share/brianos/source/arch/install.sh uninstall
```

## What changed in BrianOS

This is a fully renamed and improved build of the desktop:

- **New name everywhere**: window titles, session entry, commands, config paths, Nix outputs, docs, notifications and Settings use **BrianOS**.
- **About shows BrianOS**: the Settings About page and the Apple-style About window now show **BrianOS**, a System row and the installed Linux system name.
- **New BrianOS app icon**: a fresh icon for the About card, logo chooser, boot and app assets.
- **Liquid Glass rework**: new `Prism.frag` shader with a softer bevel, smoother five-tap blur, cleaner red and blue dispersion, a directional sheen, a soft bottom inner shade and dithering to stop gradient banding. Default refraction, highlight, magnification and dispersion are tuned higher.
- **Better Control Center**: clearer hover glow and border, lighter grid tint, lighter edit pill from the panel material, a fixed click blocker for all subpanels, correct state reset when the workspace changes, and Wi-Fi/media polling that only runs while Control Center is open.
- **Arch installer**: simple one-command `install.sh` with install, update, `--yes`, `--graphics` and `--uninstall`. It prepares the host, builds the Nix bundle and registers the login session.
- **Bug fixes**: fixed the no-op branding script, Arch update check now falls back to `pacman -Qu`, removed a broken external App Store cache URL and fixed renamed site links.
- **No external binary cache**: the first install builds from source with the pinned `flake.lock`.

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

### Apps included

- **Finder** — file manager with Finder-style sidebar, tabs, file tray, menus and cloud drive support.
- **Quick Look** — fast file preview.
- **App Store** — install and update Flathub apps without a terminal.
- **Calculator** — keyboard-friendly calculator app.
- **Activity Monitor** — CPU, memory, disk, network and process monitor.
- **Capture** — region, window and full-screen screenshots, screen recording, OCR, QR scan and translate.
- **QuickGaming** — game library, controller mapping, cloud streaming clients and a game mode that pauses desktop effects.
- **Settings** — Control Center editor, appearance, glass controls, wallpaper, displays, network, Bluetooth, sound, battery, lock screen, app activity and system updates.
- **Spotlight and Launchpad** — app launcher, file and action search, calculator and web actions.

### More integrations

- Discord call companion with participant avatars and mute controls.
- Spotify queue integration.
- Cloud drives: Google Drive, Dropbox and iCloud Drive.
- Emoji picker, clipboard history, color picker, screen magnifier and wallpaper engine.
- Notification center with grouped notifications, Do Not Disturb and reply support.
- Light and dark appearance, accent colors, icon styles, GTK and cursor themes.
- Wallpapers: static, animated video and theme-aware wallpapers.

## Requirements

- Arch Linux, CachyOS, EndeavourOS, Manjaro or another Arch-based system.
- x86_64 with systemd. Not for immutable systems such as Bazzite or Silverblue.
- sudo, internet, and free space in the Nix store.
- Your normal Arch GPU driver. Intel, AMD and NVIDIA are supported.

More details: [docs/ARCH.md](docs/ARCH.md), [arch/README.md](arch/README.md), [CREDITS](THIRD_PARTY.md) and [LICENSE](LICENSE).

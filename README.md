<p align="center"><a href="https://github.com/jaysanthosh/Brian-dots/en.html"><img src="website/assets/leaf.webp" width="132" alt="BrianOS"></a></p>
<h1 align="center">BrianOS</h1>
<p align="center"><strong>The BEST Linux desktop inspired by macOS.</strong></p>
<p align="center">
  <a href="https://github.com/jaysanthosh/Brian-dots/en.html" title="Watch the desktop tour"><kbd>&ensp;<strong>Website</strong>&ensp;</kbd></a>
  <a href="docs/REPRODUCING.md" title="NixOS"><kbd>&ensp;<strong>NixOS</strong>&ensp;</kbd></a>
  <a href="docs/ARCH.md" title="Arch Linux"><kbd>&ensp;<strong>Arch Linux</strong>&ensp;</kbd></a>
</p>
<p align="center">
  <a href="https://github.com/jaysanthosh/Brian-dots/releases" title="Releases"><img src="docs/presentation/badges/releases.png" height="20" alt="Releases"></a>
  <a href="LICENSE" title="License GPL-3.0"><picture><source media="(max-width: 400px)" srcset="docs/presentation/badges/gpl.png"><img src="docs/presentation/badges/license.png" height="20" alt="License GPL-3.0"></picture></a>
  <a href="#credits-and-licenses" title="Credits"><img src="docs/presentation/badges/credits.png" height="20" alt="Credits"></a>
  <a href="https://github.com/jaysanthosh/Brian-dots/issues/new" title="Report a bug"><img src="docs/presentation/badges/bug-en.png" height="20" alt="Report a bug"></a>
</p>
<p align="center">
  <a href="docs/presentation/pt.md" title="Português"><img src="docs/presentation/icons/pt.png" width="36" alt="Português"></a>
  <a href="docs/presentation/en.md" title="English"><img src="docs/presentation/icons/en.png" width="36" alt="English"></a>
  <a href="docs/presentation/es.md" title="Español"><img src="docs/presentation/icons/es.png" width="36" alt="Español"></a>
</p>

[![BrianOS](website/assets/desktop-dark.webp)](https://github.com/jaysanthosh/Brian-dots/en.html)

Check a download, change tracks or open your files from the Dynamic Island. Liquid Glass picks up the colors of your wallpaper across the desktop.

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

### <img src="modules/brianos/settings-icons/assets/dark/island.png" width="36" align="absmiddle" alt=""> Dynamic Island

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

BrianOS includes work from open-source projects. Each component keeps its own license. See [THIRD_PARTY.md](THIRD_PARTY.md) for the full list and [LICENSE](LICENSE) for the project license (GPL-3.0).

<!-- CONTRIBUTORS:START -->

## <img id="contributors" src="modules/brianos/settings-icons/assets/users.png" width="36" align="absmiddle" alt=""> Contributors

**4 participants** · Thank you to everyone who helps build BrianOS. Join us by testing a fix, translating a menu or sharing an idea.

<p>
  <a href="CONTRIBUTING.md"><kbd>&ensp;<strong>Contribution&nbsp;guide</strong>&ensp;</kbd></a>
  <a href="https://github.com/jaysanthosh/Brian-dots/issues/new?title=%5BBug%5D%20"><kbd>&ensp;<strong>Report&nbsp;a&nbsp;bug</strong>&ensp;</kbd></a>
  <a href="https://github.com/jaysanthosh/Brian-dots/issues/new?title=%5BFeature%5D%20"><kbd>&ensp;<strong>Suggest&nbsp;a&nbsp;feature</strong>&ensp;</kbd></a>
</p>

### Code & documentation

<p>
  <a href="https://github.com/7291"><kbd><img src="docs/presentation/avatars/50723167.png" width="48" height="48" align="absmiddle" alt="Avatar">&nbsp;<strong>@7291</strong>&ensp;</kbd></a>
  <a href="https://github.com/cazzubat"><kbd><img src="docs/presentation/avatars/66221633.png" width="48" height="48" align="absmiddle" alt="Avatar">&nbsp;<strong>@cazzubat</strong>&ensp;</kbd></a>
</p>

### Ideas & feedback

<p>
  <a href="https://github.com/qpanx"><kbd><img src="docs/presentation/avatars/98268557.png" width="48" height="48" align="absmiddle" alt="Avatar">&nbsp;<strong>@qpanx</strong>&ensp;</kbd></a>
  <a href="https://github.com/shreyasspoojary531-ux"><kbd><img src="docs/presentation/avatars/225688314.png" width="48" height="48" align="absmiddle" alt="Avatar">&nbsp;<strong>@shreyasspoojary531-ux</strong>&ensp;</kbd></a>
</p>

<!-- CONTRIBUTORS:END -->

## <img id="credits-and-licenses" src="modules/brianos/settings-icons/assets/about.png" width="36" align="absmiddle" alt=""> Credits and licenses

### Design inspiration

Apple’s macOS Tahoe inspired the layout of BrianOS, from the translucent menu bar to the way the Dock responds to the pointer. Liquid Glass and Dynamic Island informed how we present controls and live activity on Linux.

### Legal notice

BrianOS is an independent Linux project. Apple Inc. does not develop, sponsor or endorse it. Apple and macOS are [trademarks of Apple Inc.](https://www.apple.com/legal/intellectual-property/trademark/appletmlist.html). The [BrianOS license](LICENSE) does not grant rights to Apple’s fonts, icons or other artwork.

[Third-party licenses](THIRD_PARTY.md)

<div align="center">

# BrianOS documentation

**Guides, design notes and validation reports for the BrianOS desktop.**

[Main README](../README.md) · [Install](ONE-COMMAND.md) · [Arch guide](ARCH.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Contributing](../CONTRIBUTING.md)

</div>

This folder holds the guides, design notes, audits and validation reports for BrianOS. Start with the guide that matches what you want to do.

## Start here

| I want to | Read |
| --- | --- |
| Install, update or uninstall BrianOS | [One-command installer](ONE-COMMAND.md) |
| Show the profile and install in front of a client | [Demo day runbook](DEMO.md) |
| Install Arch by hand | [Arch guide](ARCH.md) |
| Fix a broken session or installer step | [Troubleshooting](TROUBLESHOOTING.md) |
| Change the code or the docs | [Contributing](../CONTRIBUTING.md) |
| Understand how it works | [Architecture](ARCHITECTURE.md) |

## Install and run

| Document | What it covers |
| --- | --- |
| [One-command installer](ONE-COMMAND.md) | Install, update and uninstall with `install.sh`; cache and release behavior |
| [Demo day runbook](DEMO.md) | Pre-demo checks, the one-line install, manual steps and recovery |
| [Arch guide](ARCH.md) | Manual Arch install, PAM, NVIDIA, session entry and the first test list |
| [Arch installer notes](../arch/README.md) | The Arch scripts, their jobs and their tests |
| [Updates](UPDATES.md) | Transactional updates, rollback and login behavior |
| [Troubleshooting](TROUBLESHOOTING.md) | Shell, compositor, Finder, capture and lock checks |
| [Reproducing the build](REPRODUCING.md) | Rebuilding the sources on NixOS and restoring the visual profile |
| [Distribution review](DISTRIBUTION-REVIEW.md) | License and provenance checks before you publish binaries |

## Architecture and development

| Document | What it covers |
| --- | --- |
| [Architecture](ARCHITECTURE.md) | How the shell, compositor, modules and apps fit together |
| [Shell lifecycle](SHELL-LIFECYCLE.md) | Start, reload, switch and shutdown |
| [Rendering](RENDERING.md) | Rendering paths and glass composition |
| [Native glass runtime](NATIVE-GLASS-RUNTIME.md) | Glass runtime checks and requirements |
| [Liquid Glass and desktop](GLASS-AND-DESKTOP.md) | Glass rendering and desktop behavior |
| [Performance](PERFORMANCE.md) | Performance work, method and results |
| [Menus and localization](MENUS-AND-LOCALIZATION.md) | Menu actions and translated text |

## Desktop features

| Document | What it covers |
| --- | --- |
| [Appearance panel](APPEARANCE-PANEL.md) | Light and dark appearance and workspace transactions |
| [Theming](THEMING.md) | Themes, colors and icons |
| [Wallpaper engine](WALLPAPER-ENGINE.md) | Animated wallpapers and the pinned engine package |
| [Displays and wallpapers](DISPLAYS-WALLPAPERS.md) | Display arrangement and wallpaper assignment |
| [Control Gallery](CONTROL-GALLERY.md) | Control Center tile gallery and editor |
| [Dynamic Island shelf](ISLAND-SHELF.md) | Island shelf items and layout |
| [Notifications](NOTIFICATIONS.md) | Notification center, grouping and Do Not Disturb |
| [Desktop files](DESKTOP-FILES.md) | Desktop icons, menus and file drag |
| [Desktop launchers](DESKTOP-LAUNCHERS.md) | Launchers and app shortcuts |
| [Dock menu](DOCK-MENU.md) | Dock menus and actions |
| [Dock drag](DOCK-DRAG.md) | Dock drag and file handling |
| [Finder file portal](FINDER-FILE-PORTAL.md) | Native file chooser through the BrianOS portal |
| [Window controls](WINDOW-CONTROLS.md) | Traffic-light controls and window actions |
| [Window effects](WINDOW-EFFECTS.md) | Glass and effects on windows |
| [macOS window mode](MACOS-WINDOWS.md) | Floating policy, minimize animation, focus and window switching |
| [macOS shortcuts](MACOS-SHORTCUTS.md) | Shortcut profile, key map and known differences |
| [Mission Control](MISSION_CONTROL.md) | Mission Control, Stage Manager, desktop and Dock plan |
| [Settings interactions](SETTINGS-INTERACTIONS.md) | Settings controls and page behavior |
| [Screen time](SCREEN-TIME.md) | App activity tracking |
| [Share picker](SHARE-PICKER.md) | Screen sharing selection |
| [Sound controls](SOUND-CONTROLS.md) | Volume, output and input controls |
| [Emoji picker](EMOJI.md) | Emoji picker and search |
| [Cursor](CURSOR.md) | Cursor size, zoom and locator |

## Apps and integrations

| Document | What it covers |
| --- | --- |
| [App Store](APP-STORE.md) | Flathub app store |
| [Discord](DISCORD.md) | Discord companion, incoming calls, ringtone and auto repair |
| [Spotify queue](SPOTIFY-QUEUE.md) | Spotify queue view |
| [Cloud drives](CLOUD-DRIVES.md) | Google Drive, Dropbox and iCloud Drive |
| [Calculator](CALCULATOR.md) | Calculator app |
| [Capture guard](CAPTURE-GUARD.md) | Capture and screen share protection |
| [macOS apps](MACOS-APPS.md) | macOS app compatibility |
| [Browser media artwork](BROWSER-MEDIA-ARTWORK.md) | Media artwork from browsers |
| [Creative widgets](CREATIVE-WIDGETS.md) | Media widgets and desktop playback |
| [Intelligence](INTELLIGENCE.md) | Optional assistant and voice routing |
| [Game controller and gaming mode](GAME-CONTROLLER-AND-GAMING-MODE-PLAN.md) | Controller support and gaming mode plan |
| [Controller pack](controllers/README.md) | Controller architecture, mapping, pairing, profiles and testing |

## Audits, validation and references

| Document | What it covers |
| --- | --- |
| [Arch validation](ARCH-VALIDATION.md) | What was checked on Arch and what still needs the target machine |
| [Arch installer benchmark](ARCH-INSTALLER-BENCHMARK.md) | Installer timings with and without the binary cache |
| [Export validation](VALIDATION.md) | Test results from the export of 2026-11-24 |
| [Shortcut audit](SHORTCUT-AUDIT.md) | Every action in the macOS shortcut profile and its source |
| [Logo notes](LOGO.md) | BrianOS logo and icon assets |
| [Validation captures](validation/) | Screens and reports from validation runs |
| [Review reports](reviews/) | Dated reviews of features, fixes and performance |
| [Feature notes](features/) | Short notes on individual features |
| [Benchmarks](benchmarks/) | Recorded benchmark data |
| [Research](research/) | Reference research |

## Other folders

- `screenshots/` holds the three images used in the [main README](../README.md).
- `droppy-reference/` holds the comparison reference for the island work.
- Several older reports keep their original file names and content for history.

---

<div align="center">

<sub><a href="../README.md">Back to the main README</a> · <a href="../CONTRIBUTING.md">Contributing</a></sub>

</div>

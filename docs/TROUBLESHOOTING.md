# Troubleshooting and removal

## Shell or shortcuts

```sh
rice-shell status
rice-shell capabilities
brianos ipc call quicklook status
brianos ipc call capture status
brianos ipc call voice status
```

Log: `~/.local/state/nixos-rice/shell.log`. Restart the shell with `rice-shell restart`. If an old process ended the restart with it, use `rice-shell start`. This can end an active screen recording.

Shortcuts are calculated when the Hyprland configuration loads. The managed switch applies the needed changes. Do not start several shells from separate autostart entries. Do not update the compositor apart from its plugins, patches and matched portal.

## First install or compositor change

NixOS activation does not replace an already running Hyprland binary. To use a new compositor version and its patches, start a new session when you can. Do not load plugins from a different version into an old process.

The module uses the Hyprland Lua configuration pinned by the flake. It is not made for arbitrary Hyprland versions from another distribution. Brightness keys need a backlight or DDC/CI support on the monitor. Some monitors do not support software brightness control.

## Finder and glass

Finder uses Nautilus/GTK and feature overlays. Transparency also depends on the compositor. GTK glass is not the same refraction shader used by Quickshell panels. The decorative yellow button can appear without minimizing; this keeps the look in a tiling environment.

## Quick Look and Quickshot

Quick Look is the default previewer for supported formats while the BrianOS desktop profile is active. The previous external opener is kept. Space, Esc or a click outside closes the preview. Some codecs depend on the Qt Multimedia/GStreamer backend and GPU support.

Quickshot needs a working portal and capture in the Wayland session. Personal screenshots and clipboard contents are not part of this repository. A unit test or build does not replace a visual check on another monitor or GPU.

## Update

```sh
cd ~/brianos
git pull
```

If you use the repository as a remote flake input, update only that input in your system flake and rebuild. Vendored shell sources do not change with `nix flake update`; replacing the upstream needs a review of the integrators. The source commit is recorded in `upstream/SOURCES.json`.

## Dynamic Island missing or glass showing only wallpaper

Check the real state without locking the screen:

```sh
brianos ipc call lock state
brianos ipc call rosa status
hyprctl -j locked
```

`nativeLocked` and `publishedLocked` should match. An old regression could leave `publishedLocked: true` after unlock, hiding the island and keeping window capture paused. The shell now delays sync to the end of the event cycle and checks it periodically. It only observes the native lock and never asks to unlock.

After unlock, `captureBlocked` can stay active for 1.5 seconds while captures settle. If the native lock is active, sign in normally. Do not stop the locker to get around the password. Hide-in-fullscreen and idle hiding still apply.

## Control Center icons at fractional scale

Intermediate control masks now use the real screen density and linear filtering, keeping SVG edges smooth. This fixes jagged edges at 150% scale and with control magnification without replacing icons or changing sizes. Rendering was compared in an isolated Xvfb. Check drivers and appearance on your Arch machine. Do not force Qt libraries from another distribution into the bundle environment.

## Uninstall and roll back

Select another shell through `rice-shell` before you remove the module, so your appearance and associations are restored. Then remove the import or set `brianos.enable = false` and rebuild. Your user files are not deleted automatically. Restore your Hyprland/script backups if you want the previous configuration. You can also pick an earlier NixOS generation at boot.

# Troubleshooting and removal

## Install, update and login

Start with the requirement report. It does not change anything:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --doctor
```

Or use the local copy:

```bash
bash ~/.local/share/brianos/source/arch/install.sh doctor
```

- **The installer stops at a step.** Read the last error line, fix the problem and run the same command again. Finished steps are kept. Each step shows its number and its time.
- **The installer says there is no prebuilt release.** The desktop is not compiled on your machine by default. Wait for the release job or run the install again when the release exists. `--build` compiles from source and needs about 25 GiB free and hours.
- **The installer stops on disk space.** Free space on `/` or enlarge the disk. The prebuilt desktop needs about 8 GiB free.
- **Nix says `opening file \"/nix/store\": No such file or directory`.** Run the installer again. It runs host setup when `/nix/store` is missing, or run `sudo bash ~/.local/share/brianos/source/arch/system-setup.sh`.
- **The download fails.** Check the connection and run the installer again. A finished download is checked with SHA-256 before it is unpacked.
- **The login entry is missing.** Run `bash ~/.local/share/brianos/source/arch/install.sh register-session` after a finished install.
- **A manual checkout is old.** Run `git -C ~/.local/share/brianos/source pull --ff-only`, then run the install command again.

## Shell or shortcuts

```sh
rice-shell status
rice-shell capabilities
brianos ipc call quicklook status
brianos ipc call capture status
brianos ipc call voice status
```

Shell log: `~/.local/state/nixos-rice/shell.log`. Restart the shell with `rice-shell restart`. If an old process ended the restart with it, use `rice-shell start`. This can end an active screen recording.

Shortcuts are calculated when the Hyprland configuration loads. The managed switch applies the needed changes. Do not start several shells from separate autostart entries. Do not update the compositor apart from its plugins, patches and matched portal.

## First session or compositor change

BrianOS starts as a separate session. Log out or restart, then choose **BrianOS** in the session menu. You can also start `start-brianos` from a TTY.

A new install does not replace a running desktop. Start a new BrianOS session when the compositor changes. Do not load plugins from a different version into an old process.

The desktop uses the Hyprland build pinned by the flake. Brightness keys need a backlight or DDC/CI support on the monitor. Some monitors do not support software brightness control.

If login returns to the TTY, record a start from a TTY without a graphical session:

```bash
(umask 077 && ~/.local/bin/brianos-session > "$HOME/brianos-login-$$.log" 2>&1)
```

Read the file before sharing only the error part. Keep personal data out of logs.

## Finder and glass

Finder uses Nautilus/GTK and feature overlays. Transparency also depends on the compositor. GTK glass is not the same refraction shader used by Quickshell panels. The decorative yellow button can appear without minimizing; this keeps the look in a tiling environment.

## Quick Look and Quickshot

Quick Look is the default previewer for supported formats while the BrianOS desktop profile is active. The previous external opener is kept. Space, Esc or a click outside closes the preview. Some codecs depend on the Qt Multimedia/GStreamer backend and GPU support.

Quickshot needs a working portal and capture in the Wayland session. Personal screenshots and clipboard contents are not part of this repository. A unit test or build does not replace a visual check on another monitor or GPU.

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

## Updates, rollback and uninstall

Run the same install command again to update. You can also update from **Settings → System Updates**. Each install is a separate generation; a failed update rolls back and the last good generation stays installed.

Leave the BrianOS session first, then remove it:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

Uninstall restores the files the installer backed up and keeps personal settings, backups and Nix generations. To remove host packages you no longer need, review the package list in `arch/system-setup.sh` first and remove them yourself.

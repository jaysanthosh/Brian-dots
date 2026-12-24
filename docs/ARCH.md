# Arch Linux install guide

Read the [install guide](ONE-COMMAND.md) first. The recommended command runs as your normal user:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

## How the Arch install works

Arch support uses **pacman for host services and the pinned Nix desktop bundle**. Arch stays Arch. You do not reinstall the system or run `nixos-rebuild`. This is not a native PKGBUILD or AUR package. Nix keeps the patched Hyprland, plugins, portal, Quickshell/Qt and all integrations together in one pinned bundle.

The desktop is published as a prebuilt GitHub release. The installer downloads the release, imports it into `/nix/store`, copies the BrianOS configuration to your home folder and adds the login entry. Nothing compiles on your machine.

The installer does not close or replace your current graphical session. NVIDIA and hybrid graphics are supported through a wrapper around the host driver.

## 1. Manual install

You need Arch or an Arch-based system with systemd, x86_64, internet and at least 8 GiB free on `/`. Keep your current GPU driver. Do not load the bundled Hyprland plugins into a different Hyprland version.

```sh
git clone https://github.com/jaysanthosh/Brian-dots.git ~/.local/share/brianos/source
bash ~/.local/share/brianos/source/arch/install.sh install
```

That single command:

1. Runs `arch/system-setup.sh` with sudo when a host package, `/nix/store` or a PAM file is missing.
2. Downloads the prebuilt desktop release for the source revision (or the latest release) and checks its SHA-256.
3. Imports the release into `/nix/store`, pins the store paths as Nix garbage-collection roots and activates the desktop for your account.
4. Adds the **BrianOS** entry to your display manager.

Then restart or log out and choose **BrianOS** in the session menu.

`system-setup.sh`:

- checks that at least 8 GiB is free on `/`;
- installs only the packages BrianOS needs with `pacman -S --needed` (normal prompts stay interactive);
- falls back to `pacman -Syu --needed` when the package database is stale or a conflict needs attention;
- enables the Nix daemon service and socket and Avahi;
- creates `/nix/store` and initializes the Nix store, because the Arch `nix` package does not create that folder;
- sets `sandbox = false` when `/etc/nix/nix.conf` has no sandbox value yet;
- keeps Nix build temporary files on disk at `/var/tmp` through a `nix-daemon.service` drop-in;
- adds `!include brianos.conf` to `/etc/nix/nix.conf` for the BrianOS binary cache;
- creates private PAM policies for the lock screen with absolute Arch module paths;
- keeps your display manager, network and GPU driver unchanged.

Each step is safe to run again. `arch/install.sh doctor` shows missing requirements. `arch/install.sh register-session` adds only the login entry again.

### Options

`arch/install.sh install` accepts:

- `--graphics mesa` (default) or `--graphics nvidia`: the same pure wrapper around the host Mesa or NVIDIA driver.
- `--graphics none`: skip the graphics wrapper.
- `--no-register`: do not add the display manager entry.
- `--build`: compile from source when no prebuilt release exists. This needs about 25 GiB free and can take hours. It is off by default so an install never fills the disk with a source build.

### No prebuilt release is available

The installer stops with a clear message instead of compiling. Check that the `Binary cache` workflow finished and published the release `arch-<revision>`, then run the installer again. For development only, `bash ~/.local/share/brianos/source/arch/install.sh install --build` compiles from source.

### Lock screen password is rejected

Arch authentication uses `/usr/bin/python3` and `/usr/lib/libpam.so.0` from Arch. The password goes over stdin, never in arguments, files or logs. The check does not run as root and has no password bypass. NixOS keeps its native PAM path through Quickshell.

Before you lock the screen on an existing install, check that a TTY works, then run:

```sh
~/.local/bin/brianos-doctor
~/.local/bin/brianos-auth-check
```

The last command asks for your password in the terminal and checks PAM without locking the screen. Do not repeat attempts after a failure. Read `journalctl -b` and `faillock --user "$USER"`. The installer does not clear lockout limits or change `unix_chkpwd` permissions. Policies with multiple challenges or MFA need their own integration and fail closed.

### Disk full or Nix errors

The prebuilt installer checks free space before it downloads. If an old source build filled the disk, free space on `/`, delete `~/.cache/nix` and the old download parts in `~/.cache/brianos`, then run the installer again.

```sh
rm -rf ~/.cache/nix ~/.cache/brianos
df -h /
bash ~/.local/share/brianos/source/arch/install.sh install
```

`arch/install.sh doctor` reports the free disk space. A prebuilt install needs about 8 GiB free. A source build needs about 25 GiB.

## 2. What activation does

The installer:

- imports the prebuilt `.#arch` bundle and the graphics wrapper into `/nix/store`;
- pins both store paths with `nix-store --add-root` so Nix garbage collection cannot remove them;
- keeps `~/.config/hypr` and your current scripts;
- writes its own configuration to `~/.config/brianos/hypr` and scripts to `~/.local/share/brianos/scripts`;
- installs commands in `~/.local/bin` and backs up existing commands with the same name;
- keeps one generation and an install record in `~/.local/state/brianos-arch`;
- registers the matched portal as a user service for the BrianOS session;
- installs the Discord companion monitor for supported official clients;
- does not start the shell, stop your desktop or lock the screen.

If you edit a managed file, an update stops and keeps your file. A failed activation rolls back the files written in that attempt. Personal shell preferences stay in `~/.config/brianos`.

## 3. Enter the session

### Hyprland Lua and special workspaces

The full source is in [`modules/hyprland-lua/hyprland.lua`](../modules/hyprland-lua/hyprland.lua). The build includes this file, the other Lua modules, the matching plugin and helpers from `modules/infinite-desktop`. Activation installs the configuration to `~/.config/brianos/hypr/hyprland.lua` and helpers to `~/.local/share/brianos/scripts`, with the original machine paths replaced by yours. Use the BrianOS session entry so the matching compositor loads this file. Copying the Lua file into another Hyprland version is not an equivalent install.

Included shortcuts: `Super+S` (scratchpad), `Super+W` (public scratchpad), `Super+A` (left special), `Super+D` (right special). `Super+Alt+S/W/A/D` moves a window to that special workspace. The shared dispatcher keeps the open/close direction correct when you switch between them.

The manual install already adds the display manager entry. To add it again:

```sh
bash ~/.local/share/brianos/source/arch/install.sh register-session
```

This asks for sudo only to copy a session file to `/usr/share/wayland-sessions/brianos-UID.desktop`. Your current session entry stays. Log out when convenient and pick **BrianOS**. Do not load this Lua configuration in your current Arch Hyprland session.

Alternatively, log out, switch to a TTY and run:

```sh
~/.local/bin/brianos-session
```

The launcher refuses to start inside a session that already has `DISPLAY` or `WAYLAND_DISPLAY`. It starts the pinned compositor with the isolated configuration. Do not copy Nix/Qt library exports into `.profile` or `.bashrc`.

## 4. First test checklist

Inside the session:

```sh
~/.local/bin/brianos-doctor
~/.local/bin/rice-shell status
~/.local/bin/brianos ipc call quicklook status
~/.local/bin/brianos ipc call capture status
~/.local/bin/brianos ipc call voice status
```

Test one item at a time: Spotlight (`Super+P`), Launchpad (`Alt+P`), clipboard (`Super+V`), capture (`Super+Shift+S`), sound, Finder, Quick Look, icons and widgets. Wallpapers are in `~/Pictures/Wallpapers`.

Test lock and unlock only when you can use your password and a recovery TTY. Before you depend on automatic lock, confirm unlock works on your host.

Check capture and sharing in a browser. `brianos-session-ready` updates the user D-Bus/systemd environment and starts the matched portal. If it fails:

```sh
systemctl --user status brianos-portal-hyprland.service xdg-desktop-portal.service
journalctl --user -b -u brianos-portal-hyprland.service -u xdg-desktop-portal.service --no-pager
```

The portal configuration is in `~/.config/xdg-desktop-portal/brianos-portals.conf`. Log out fully before you test another graphical session.

## 5. Discord

Arch does not use the NixOS `brianos.discord` option. Use your Discord or Equibop normally and read [DISCORD.md](DISCORD.md) for existing mods and Equibop:

```sh
~/.local/bin/brianos-discord-install
# or for a writable renderer in a mod you own:
~/.local/bin/brianos-discord-install --renderer /path/to/mod/renderer.js
```

Restart the client when you can interrupt a call. Without the companion, detection is limited to audio activity. The companion install does not download Shade or private plugins.

## 6. Update and remove

Update without replacing your current session automatically:

```sh
git -C ~/.local/share/brianos/source pull --ff-only
bash ~/.local/share/brianos/source/arch/install.sh install
```

The updater and the installer use the prebuilt release when one exists for the revision. Log in again to use a new compositor generation. Do not reload a new plugin into an old compositor. After an NVIDIA driver update, restart the computer. The graphics wrapper does not need a rebuild.

To remove BrianOS, leave the BrianOS session and use another desktop or a TTY:

```sh
bash ~/.local/share/brianos/source/arch/install.sh uninstall
sudo rm -f "/usr/share/wayland-sessions/brianos-$(id -u).desktop"
```

Uninstall restores earlier commands and settings when managed files are intact. Files you edited after install are kept and listed. Personal preferences, backups, generations and system/Nix packages are not deleted automatically. If the visual profile crashed before restoring, run `~/.local/bin/brianos-desktop-profile leave` before uninstall. Do not remove Nix if you use it for other programs.

## Limits

- This support reuses the Nix bundle. There is no separate full native pacman or AUR build.
- Nix GUI programs outside NixOS need driver integration. [nixGL](https://github.com/nix-community/nixGL) is the wrapper here. Test native Arch apps as well as the shell.
- Not every desktop or display manager reads session entries from the home folder, so `register-session` exists.
- Optional services such as Bluetooth, keyring, network, printers and DDC/CI brightness depend on your Arch setup. The installer does not replace your network configuration or install a proprietary driver.
- Settings checks Arch system updates through `pacman -Qu`. System packages still update with pacman; the desktop updates through the installer or Settings.
- The home path must not contain spaces or shell special characters.

## Right-click desktop menu

The desktop menu uses an `Overlay` surface above the Dock. Secondary monitors and game mode have their own input surface. If right-click shows nothing on an old install, update and activate the desktop again with the installer. Also check that you are in the BrianOS session and that another desktop or icon manager is not covering the desktop.

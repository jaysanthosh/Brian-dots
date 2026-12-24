# Arch Linux install guide

Read the [install guide](ONE-COMMAND.md) first. The recommended command runs as your normal user:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

The steps below are for manual installation and recovery. Do not mix them with the one-command installer.

## How the Arch build works

Arch support uses **pacman for host services and Nix for the desktop**. Arch stays Arch. You do not reinstall the system or run `nixos-rebuild`. This is not a native PKGBUILD or AUR package. Nix keeps the patched Hyprland, plugins, portal, Quickshell/Qt and all integrations together in one pinned bundle.

The installer does not close or replace your current graphical session. Graphical checks on your own hardware are still the final test. NVIDIA and hybrid graphics are supported through a wrapper around the host driver.

## 1. Prepare the host

You need Arch or an Arch-based system with systemd, x86_64, sudo, internet and at least 8 GiB free on `/`. Keep your current GPU driver. A local build (used only when no prebuilt release exists) needs about 25 GiB free. Do not load the bundled Hyprland plugins into a different Hyprland version.

```sh
git clone https://github.com/jaysanthosh/Brian-dots.git ~/.local/share/brianos/source
sudo bash ~/.local/share/brianos/source/arch/system-setup.sh
```

`system-setup.sh`:

- checks that at least 8 GiB is free on `/`;
- runs a full `pacman -Syu --needed` with normal prompts;
- installs Nix, Python, PipeWire, portals, NetworkManager, BlueZ, brightness and audio helpers;
- enables the Nix daemon service and socket and Avahi;
- creates `/nix/store` and initializes the Nix store, because the Arch `nix` package does not create that folder;
- sets `sandbox = false` when `/etc/nix/nix.conf` has no sandbox value yet, so Arch hosts do not fail inside the build sandbox;
- keeps Nix build temporary files on disk at `/var/tmp` through a `nix-daemon.service` drop-in, so large builds do not fill the `/tmp` tmpfs;
- adds `!include brianos.conf` to `/etc/nix/nix.conf` so the daemon trusts the BrianOS Cachix cache;
- creates private PAM policies for the lock screen with absolute Arch module paths;
- keeps your display manager, network and GPU driver unchanged.

Pacman may ask normal questions, for example when it replaces PulseAudio with PipeWire. Read each prompt. The installer never runs `--noconfirm` and never forces package removals.

Open a new login shell if `nix` is not yet in `PATH`. If the Nix daemon denies access, follow the ArchWiki Nix build-users/daemon setup.

### Lock screen password is rejected

Arch authentication uses `/usr/bin/python3` and `/usr/lib/libpam.so.0` from Arch. The password goes over stdin, never in arguments, files or logs. The check does not run as root and has no password bypass. NixOS keeps its native PAM path through Quickshell.

Before you lock the screen on an existing install:

```sh
git -C ~/.local/share/brianos/source pull --ff-only
sudo /usr/bin/python3 ~/.local/share/brianos/source/arch/pam_setup.py
bash ~/.local/share/brianos/source/arch/install.sh install --graphics mesa
~/.local/bin/brianos-doctor
~/.local/bin/brianos-auth-check
```

The last command asks for your password in the terminal and checks PAM without locking the screen. Do not repeat attempts after a failure. Read `journalctl -b` and `faillock --user "$USER"`. The installer does not clear lockout limits or change `unix_chkpwd` permissions. Fingerprint detection is separate from the password stack. Policies with multiple challenges or MFA need their own integration and fail closed.

### Nix says `opening file "/nix/store": No such file or directory`

The Arch `nix` package does not create `/nix/store`. Run host setup again and then run the install step. The installer also creates the folder when it is missing.

```sh
sudo bash ~/.local/share/brianos/source/arch/system-setup.sh
bash ~/.local/share/brianos/source/arch/install.sh doctor
bash ~/.local/share/brianos/source/arch/install.sh install --graphics mesa
```

If the Nix daemon does not run, enable it with `sudo systemctl enable --now nix-daemon.service`.

### Nix says the disk is full or `the compiler is not able to compile a simple test program`

When the disk fills during a local build, the compiler and the Nix evaluation cache fail with confusing messages. Free space on `/`, delete `~/.cache/nix`, then run the installer again. A prebuilt release needs no local compile and about 8 GiB free. A local build needs about 25 GiB free.

```sh
rm -rf ~/.cache/nix
df -h /
bash ~/.local/share/brianos/source/arch/install.sh install --graphics mesa
```

## 2. Check and install as your normal user

```sh
bash ~/.local/share/brianos/source/arch/install.sh doctor
bash ~/.local/share/brianos/source/arch/install.sh install --graphics mesa
```

`--graphics mesa` is the default. `--graphics nvidia` builds the same wrapper around the host driver. The wrapper finds the `nvidia-utils` libraries that match the loaded kernel module at every login. Nothing from NVIDIA is downloaded, compiled or uploaded to the cache. After a driver update through pacman, restart the computer. Until then, the wrapper reports this and uses Mesa only.

`--graphics none` is only for machines where Nix graphics integration is already configured. Do not use it as a blind fix for a driver failure.

To check the GPU without opening a session:

```sh
gpu=$(python3 -c 'import json,os; print(os.path.realpath(json.load(open(os.path.expanduser("~/.local/state/brianos-arch/installation.json")))["graphics"]))')
"$gpu/bin/nixGL" python3 ~/.local/share/brianos/source/arch/gpu_check.py "$gpu/lib/libgbm.so.1"
```

An NVIDIA card with the proprietary driver should show `nvidia -> NVIDIA`. The installer and updater run this check and stop if it fails.

The installer:

- builds or downloads `.#arch` and the graphics wrapper;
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

To add a display manager entry:

```sh
bash ~/.local/share/brianos/source/arch/install.sh register-session
```

Run `register-session` only after `install` has finished. It copies the login entry after the desktop is installed for your account.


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
bash ~/.local/share/brianos/source/arch/install.sh install --graphics mesa
```

Log in again to use a new compositor generation. Do not reload a new plugin into an old compositor. After an NVIDIA driver update, restart the computer. The graphics wrapper does not need a rebuild.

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

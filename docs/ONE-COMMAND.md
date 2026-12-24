# BrianOS one-command installer

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

Run the command in a terminal as your normal user. Type **1** to install or **0** / **Enter** to cancel.

## What happens

1. The installer checks for x86_64 Linux, systemd, sudo and an Arch-based system.
2. It downloads the BrianOS source to `~/.local/share/brianos/source`.
3. It runs `arch/system-setup.sh` with sudo. This does a full `pacman -Syu`, installs Nix and the host services, creates `/nix/store`, starts the Nix daemon, trusts the BrianOS cache and prepares PAM. Normal pacman prompts stay interactive.
4. It runs `arch/install.sh doctor` and `arch/install.sh install`. Prebuilt Nix binaries are tried first. If they are missing, Nix builds from source.
5. It adds the **BrianOS** session to your display manager.

Leave your current desktop first. Log out or restart, then pick **BrianOS** in the session menu. You can also start `start-brianos` from a TTY.

## Arch, CachyOS and EndeavourOS

`arch/system-setup.sh` keeps your existing GPU driver, display manager and network configuration. Resolve any pacman package conflict before you run the installer again. NVIDIA works through a wrapper around the host driver. Hybrid graphics are experimental.

## Prebuilt binaries

The `Binary cache` workflow publishes builds to the Cachix cache `brianos` (`https://brianos.cachix.org`) and writes a per-revision release with the pinned store paths. Discord is never uploaded. The installer uses the pinned paths when they exist and falls back to a local build otherwise. Sources and build inputs are fixed by `flake.lock`.

To publish cached builds, create the Cachix cache `brianos` and set the `CACHIX_AUTH_TOKEN` secret in the `arch-release` environment or in the repository.

## Updates

Run the same install command again. BrianOS keeps finished changes and rolls back a failed update. You can also update from **Settings → System Updates**. See [Updates](UPDATES.md).

## Recovery

If login returns to the TTY, find the first Hyprland error in the log. To record a start from a TTY without a graphical session, run:

```bash
(umask 077 && ~/.local/bin/brianos-session > "$HOME/brianos-login-$$.log" 2>&1)
```

Read the file before sharing only the error part. Keep personal data out of logs.

If a step stops, read the last error line, fix the problem and run the same installer command again. Finished steps are kept. For the manual method, start again from the failed command. `arch/install.sh doctor` shows which requirement is missing. If Nix reports `opening file "/nix/store": No such file or directory`, run `sudo bash ~/.local/share/brianos/source/arch/system-setup.sh` again, then run the installer again. A failure before session registration keeps the installed version. Uninstall restores managed files and preserves personal files.

## Uninstall

Leave the BrianOS session first, then run:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

The uninstaller removes BrianOS, the packages and settings it added, and restores your previous login.

## Integrations

The session includes MacTahoe GTK themes, icons, fonts, cursors and the customized Nautilus Finder. KDE Connect works after you pair your devices on a network that allows discovery. Setup installs a Discord companion when a native client is missing and prepares the Spotify Flatpak from Flathub for the current user. Open both clients once and sign in. Restart Discord after a call and start Spotify from the BrianOS menu. Before you lock the screen for the first time, check that a TTY works.

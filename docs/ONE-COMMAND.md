# BrianOS one-command installer

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

Run the command in a terminal as your normal user. Type **1** to install or **0** / **Enter** to cancel.

## What happens

1. The installer checks for x86_64 Linux, systemd, sudo, an Arch-based system and at least 8 GiB free on `/`.
2. It downloads the BrianOS source to `~/.local/share/brianos/source`.
3. It runs `arch/install.sh install`. That command prepares the host with sudo when needed: pacman installs Nix, Python, zstd and the host services, creates `/nix/store`, starts the Nix daemon and prepares PAM.
4. It downloads the prebuilt desktop release from GitHub, checks its SHA-256, imports it into `/nix/store` and copies the BrianOS configuration and scripts to your home folder. Nothing compiles.
5. It adds the **BrianOS** entry to your display manager and offers a restart.

Pick **BrianOS** in the session menu after the restart or after you log out. You can also start `start-brianos` from a TTY.

## Speed and disk space

The installer does not compile the desktop. It only downloads the prebuilt release, imports it and copies the configuration. The download size depends on the release and your connection speed.

The installer checks free disk space before it downloads anything. It needs about 8 GiB free on `/`. If the disk is full, free space or enlarge the disk, then run the same command again.

## Arch, CachyOS and EndeavourOS

`arch/system-setup.sh` keeps your existing GPU driver, display manager and network configuration. It installs only the packages BrianOS needs. If pacman reports a stale database or a conflict, the script runs a full upgrade with the normal prompts. NVIDIA works through a wrapper around the host driver. Hybrid graphics are experimental.

## Prebuilt binaries

The `Binary cache` workflow builds the desktop and publishes a GitHub release for the revision. The release holds `outputs.json`, the installer and compressed parts of the Nix store closure (`store.tar.zst.part-*` plus `store-parts.json` with the SHA-256 and size). The installer checks the SHA-256, imports the parts with `nix-store --import` and pins the store paths as Nix garbage-collection roots. The updater uses the same release files.

Workflow triggers: every push to `main` and a manual `workflow_dispatch` publish the prebuilt release when `CACHIX_AUTH_TOKEN` is not set. With a token, the same workflow uploads to the Cachix cache instead. Discord is never uploaded. Sources and build inputs are fixed by `flake.lock`.

## Updates

Run the same install command again, or update from **Settings → System Updates**. The updater downloads the prebuilt release when one exists for the revision. See [Updates](UPDATES.md).

## Recovery

If login returns to the TTY, find the first Hyprland error in the log. To record a start from a TTY without a graphical session, run:

```bash
(umask 077 && ~/.local/bin/brianos-session > "$HOME/brianos-login-$$.log" 2>&1)
```

Read the file before sharing only the error part. Keep personal data out of logs.

If a step stops, read the last error line, fix the problem and run the same installer command again. Finished steps are kept. For the manual method, start again from the failed command. `arch/install.sh doctor` shows which requirement is missing.

- If Nix reports `opening file "/nix/store": No such file or directory`, run `bash ~/.local/share/brianos/source/arch/install.sh install` again. It runs host setup when `/nix/store` is missing.
- If the disk is full or the download fails, free space on `/` and run the installer again.
- If no prebuilt release exists for the current revision, the installer stops with a clear message instead of compiling. Wait for the release job or pick another time.

A failure before session registration keeps the installed version. Uninstall restores managed files and preserves personal files.

## Uninstall

Leave the BrianOS session first, then run:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

The uninstaller removes the BrianOS login entry and restores the files the installer backed up.

## Integrations

The session includes MacTahoe GTK themes, icons, fonts, cursors and the customized Nautilus Finder. KDE Connect works after you pair your devices on a network that allows discovery. Setup installs a Discord companion when a native client is missing and prepares the Spotify Flatpak from Flathub for the current user. Open both clients once and sign in. Restart Discord after a call and start Spotify from the BrianOS menu. Before you lock the screen for the first time, check that a TTY works.

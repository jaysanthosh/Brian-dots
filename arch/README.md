# Arch installer

Read the [install guide](../docs/ONE-COMMAND.md) first. The recommended install command is:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

The manual method below is for development and recovery. Do not mix it with a running installation.

```sh
sudo bash ~/.local/share/brianos/source/arch/system-setup.sh
bash ~/.local/share/brianos/source/arch/install.sh doctor
bash ~/.local/share/brianos/source/arch/install.sh install --graphics mesa
bash ~/.local/share/brianos/source/arch/install.sh register-session
```

Each step is safe to run again. `register-session` needs a finished install first.

`system-setup.sh` prepares host packages, Nix, the BrianOS cache and PAM as root. It checks free disk space first. It creates `/nix/store` and starts the Nix daemon, because the Arch `nix` package does not create the store folder. It sets `sandbox = false` when the host has no value yet and keeps Nix build temporary files on disk at `/var/tmp`. It does not replace your display manager, GPU driver or network configuration.

`install.sh` runs as your normal user. It first looks for a prebuilt desktop release and imports its store closure into `/nix/store` after a SHA-256 check, so nothing compiles one time. When no release exists, it builds the pinned Nix bundle for your account and checks for about 25 GiB free space first. Arch is not changed into NixOS. If `install.sh doctor` asks for sudo, it is creating a missing `/nix/store`, starting a stopped Nix daemon or importing the prebuilt desktop.

`arch/install.sh uninstall` restores the managed files and keeps edits that you made. An existing `~/.config/hypr` is not replaced. Nothing starts automatically on your current desktop during installation.

## Scripts

- `install.py`: checks, prebuilt download, build, backup and rollback activation, login entry and removal.
- `launcher.py`: runtime environment, public commands, GPU wrapper and session services.
- `system-setup.sh`: pacman with normal prompts, disk check, Nix daemon, Arch-safe Nix defaults, cache trust and host PAM.
- `update.py`: transactional updates shared by the installer and Settings.

Run `python3 tests/test_arch_installer.py` to check activation and rollback in a temporary home.

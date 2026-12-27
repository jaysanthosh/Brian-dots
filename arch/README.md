# Arch installer

Read the [install guide](../docs/ONE-COMMAND.md) first. The recommended install command is:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

The one-command installer prints five numbered steps with timings and asks before it changes anything. Press **Enter** or type **1** to install, or **0** to cancel. Use `--doctor` to check the host without installing:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --doctor
```

## Manual installation

Use this method for development or recovery. Do not mix it with a running one-command install.
Run the commands as your normal user, without sudo.

```bash
git clone https://github.com/jaysanthosh/Brian-dots.git ~/.local/share/brianos/source
bash ~/.local/share/brianos/source/arch/install.sh install
```

`arch/install.sh install` does the complete installation in one run:

1. Runs `arch/system-setup.sh` with sudo when a host package, `/nix/store` or a PAM file is missing.
2. Downloads the prebuilt desktop release from GitHub and checks its SHA-256.
3. Imports the release into `/nix/store`, pins it as a Nix garbage-collection root and copies the BrianOS configuration and scripts to your home folder.
4. Adds the **BrianOS** entry to your display manager.

Then restart or log out and choose **BrianOS** in the session menu.

Options for `arch/install.sh install`:

- `--graphics mesa|nvidia|none`: pick the graphics wrapper. The default is `mesa`.
- `--no-register`: skip the display manager entry.
- `--build`: compile from source when no prebuilt release exists. This needs about 25 GiB free and can take hours. It is off by default.

Other commands:

```bash
bash ~/.local/share/brianos/source/arch/install.sh doctor            # show missing requirements
bash ~/.local/share/brianos/source/arch/install.sh register-session  # add only the login entry
bash ~/.local/share/brianos/source/arch/install.sh uninstall         # remove BrianOS, keep personal files
```

Each command is safe to run again. `uninstall` needs a finished install first and must run outside the BrianOS session.
`system-setup.sh` prepares host packages, Nix, the store directory and PAM as root. It checks free disk space first. It installs only the packages BrianOS needs and falls back to a full upgrade when the package database is stale or a conflict needs attention. It creates `/nix/store`, because the Arch `nix` package does not create that folder.
It sets `sandbox = false` when the host has no value yet and keeps Nix build temporary files on disk at `/var/tmp`. It does not replace your display manager, GPU driver or network configuration.

An existing `~/.config/hypr` is not replaced. Nothing starts automatically on your current desktop during installation.

## Scripts

- `install.py`: host check, prebuilt download and import, backup and rollback activation, login entry and removal.
- `install.sh`: small wrapper that calls `install.py` and runs host setup first when Python is missing.
- `launcher.py`: runtime environment, public commands, GPU wrapper and session services.
- `system-setup.sh`: pacman packages with prompts, disk check, Nix daemon, Arch-safe Nix defaults, store directory and host PAM.
- `update.py`: transactional updates shared by the installer and Settings. It uses the same prebuilt release files.

Run `python3 tests/test_arch_installer.py` to check activation and rollback in a temporary home.

## Related docs

- [One-command install](../docs/ONE-COMMAND.md)
- [Arch guide](../docs/ARCH.md)
- [Updates](../docs/UPDATES.md)
- [Troubleshooting](../docs/TROUBLESHOOTING.md)

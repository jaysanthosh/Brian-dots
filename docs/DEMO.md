# Demo day runbook

Use this page when you show the GitHub profile and install BrianOS in front of someone.

## Before the demo

On the Arch machine, run the requirement check. It changes nothing:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --doctor
```

Check these items first:

- An Arch-based x86_64 system with systemd, a normal user account and sudo. The NVIDIA and Mesa drivers stay as they are.
- Internet access and at least 8 GiB free on `/`. Run `df -h /` to confirm.
- A terminal with enough height to read the five install steps.
- The profile page at <https://github.com/jaysanthosh> and the repository at <https://github.com/jaysanthosh/Brian-dots> open in a browser tab.
- The latest prebuilt release is listed at <https://github.com/jaysanthosh/Brian-dots/releases> (tag `arch-<commit>`). The installer downloads this release. Nothing compiles.

## Show the profile (about 2 minutes)

1. Start at <https://github.com/jaysanthosh>. Show the header, the pinned project badge and the typing line.
2. Scroll to **Featured project**. Show the three screenshots and the feature table.
3. Show the one-line install block and the **Find me** row.
4. Open <https://github.com/jaysanthosh/Brian-dots>. Show the README highlights, the screenshots and the docs table.

## One-line install (recommended)

Run this in a terminal as your normal user. Do not use root.

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

The installer prints the detected system, user, graphics mode and free space. Then it shows the install plan and asks for confirmation. Press **Enter** or type **1**. Type **0** to cancel.

What the audience sees:

- Five numbered steps with a checkmark and time for each one.
- Step 1: source download and current commit.
- Step 2: host packages and PAM with pacman, or a clear skip when they already exist.
- Step 3: Nix store and requirement checks.
- Step 4: prebuilt desktop download with part and percent progress, SHA-256 check, import into `/nix/store` and activation.
- Step 5: the **BrianOS** login entry.
- A short next-steps list and an optional restart question.

After the install, log out or restart, then choose **BrianOS** in the session menu. Open **Settings → About** to show the system information.

## Manual install step by step

Use this path if you want to show every command or if the one-line command has a problem.

```bash
git clone https://github.com/jaysanthosh/Brian-dots.git ~/.local/share/brianos/source
bash ~/.local/share/brianos/source/arch/install.sh doctor
bash ~/.local/share/brianos/source/arch/install.sh install
```

- `doctor` prints a JSON report. `fatal_missing` must be empty before the next command.
- `install` runs host setup with sudo when needed, downloads the prebuilt release, imports it into `/nix/store`, pins the Nix store roots, copies the BrianOS configuration to your home folder and adds the login entry.
- To add only the login entry again: `bash ~/.local/share/brianos/source/arch/install.sh register-session`.
- To choose graphics mode: add `--graphics mesa`, `--graphics nvidia` or `--graphics none`.

## If something fails

- Read the last error line and the step number. The installer keeps finished steps, so run the same command again after the fix.
- **Missing requirement:** run the `--doctor` command and install the package it names, or run `sudo bash ~/.local/share/brianos/source/arch/system-setup.sh`.
- **No prebuilt release:** wait for the `Binary cache` workflow to publish `arch-<commit>`, then run the install again. Do not compile during a demo.
- **Download failed:** check the connection and run the same command again. Download parts go to `~/.cache/brianos` and are removed after a successful import.
- **Disk space:** free space on `/` and run the command again. A prebuilt install needs about 8 GiB free.
- **Login entry missing:** run `bash ~/.local/share/brianos/source/arch/install.sh register-session`.
- More help: [Troubleshooting](TROUBLESHOOTING.md) and the [Arch guide](ARCH.md).

## Uninstall after the demo

Leave the BrianOS session first, then run:

```bash
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall
```

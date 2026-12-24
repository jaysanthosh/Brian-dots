#!/usr/bin/env bash
# BrianOS installer for Arch Linux and Arch-based distributions.
# Usage: curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
# Options: --uninstall, --yes, --graphics mesa|nvidia|none, --help

# A piped script (`curl ... | bash`) reads the script from stdin. The main body
# runs inside a function so its stdin can come from the terminal (or /dev/null)
# and child programs such as sudo, pacman and git never eat the script.
# See the dispatcher at the end of this file.

main() {
set -euo pipefail

REPO_URL=${BRIANOS_REPO_URL:-https://github.com/jaysanthosh/Brian-dots.git}
BRANCH=${BRIANOS_BRANCH:-main}
SOURCE=${BRIANOS_SOURCE:-$HOME/.local/share/brianos/source}
GRAPHICS=mesa
MODE=install
ASSUME_YES=0
STARTED=$SECONDS

accent='' bold='' green='' red='' reset=''
if [[ -t 2 && ${TERM:-dumb} != dumb && ! -v NO_COLOR ]]; then
    accent=$'\e[1;36m' bold=$'\e[1m' green=$'\e[1;32m' red=$'\e[1;31m' reset=$'\e[0m'
fi

say()  { printf '  %s\n' "$1" >&2; }
note() { printf '       %s\n' "$1" >&2; }
fail() { printf '\n  %s!%s  %s\n' "$red" "$reset" "$1" >&2; exit 1; }
cancel() { note 'Installation cancelled.'; exit 0; }

usage() {
    cat >&2 <<EOF
BrianOS installer for Arch Linux and Arch-based systems

  curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
  curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --yes

Options:
  --yes                  Skip the confirmation question
  --graphics MODE        mesa (default), nvidia or none
  --uninstall            Remove the installed BrianOS generation
  --help                 Show this help

Environment:
  BRIANOS_SOURCE         Clone folder (default: ~/.local/share/brianos/source)
  BRIANOS_REPO_URL       Git repository (default: https://github.com/jaysanthosh/Brian-dots.git)
  BRIANOS_BRANCH         Git branch (default: main)
EOF
}

while (( $# )); do
    case $1 in
        --uninstall) MODE=uninstall ;;
        --yes|-y) ASSUME_YES=1 ;;
        --graphics)
            (( $# >= 2 )) || fail 'Missing graphics mode. Use --graphics mesa, nvidia or none.'
            GRAPHICS=$2; shift ;;
        --help|-h) usage; exit 0 ;;
        *) fail "Unknown option $1. Run with --help." ;;
    esac
    shift
done

case $GRAPHICS in
    mesa|nvidia|none) ;;
    *) fail 'Use --graphics mesa, nvidia or none.' ;;
esac

if [[ $EUID == 0 ]]; then
    fail 'Run this installer as your normal user without sudo.'
fi

# Verify the host is an Arch-based x86_64 system with systemd.
if [[ -r /etc/os-release ]]; then
    # shellcheck disable=SC1091
    . /etc/os-release
    if [[ " ${ID:-} ${ID_LIKE:-} " != *' arch '* ]]; then
        fail 'BrianOS requires Arch Linux or an Arch-based distribution.'
    fi
fi
[[ $(uname -sm) == 'Linux x86_64' ]] || fail 'BrianOS requires x86_64 Linux.'
[[ -d /run/systemd/system ]] || fail 'BrianOS requires systemd.'
[[ -e /run/ostree-booted ]] && fail 'Immutable systems are not supported.'

command -v sudo >/dev/null || fail 'Install sudo first: sudo pacman -S sudo'
command -v flock >/dev/null || fail 'Install util-linux first: sudo pacman -S util-linux'
command -v df >/dev/null || fail 'The df command is missing. Install coreutils first.'

printf '\n  %s◆%s  %sBrianOS%s  ·  installer for Arch Linux\n\n' "$accent" "$reset" "$bold" "$reset" >&2

if [[ $MODE == uninstall ]]; then
    if [[ ! -f $SOURCE/arch/install.sh ]]; then
        # Uninstall must work even when the old checkout is gone.
        say 'Downloading the BrianOS source for removal'
        mkdir -p "$(dirname "$SOURCE")"
        git clone --depth=1 --branch "$BRANCH" "$REPO_URL" "$SOURCE" ||
            fail "No BrianOS checkout at $SOURCE. Run the installer again or keep the clone you installed from."
    fi
    note 'This removes the BrianOS session and restores the files the installer backed up.'
    note 'Leave the BrianOS desktop session first. Personal settings and backups are kept.'
    if (( ! ASSUME_YES )); then
        printf '  %s1%s    %s\n  %s0%s    %s\n\n' "$accent" "$reset" 'Uninstall BrianOS' "$accent" "$reset" 'Cancel' >&2
        printf '  %s›%s  Choose an option [0] ' "$accent" "$reset" >&2
        read -r choice </dev/tty || choice=0
        [[ $choice == 1 ]] || cancel
    fi
    bash "$SOURCE/arch/install.sh" uninstall
    session_entry="/usr/share/wayland-sessions/brianos-$(id -u).desktop"
    if [[ -f $session_entry ]]; then
        sudo rm -f "$session_entry" || note "Remove the login entry manually: sudo rm -f $session_entry"
    fi
    printf '\n  %s✓%s  %sBrianOS removed%s\n\n' "$green" "$reset" "$bold" "$reset" >&2
    exit 0
fi

# The prebuilt desktop is imported into the root filesystem. Stop before any
# download when the disk cannot hold it, so pacman and Nix do not fill the disk.
free_mib=$(( $(df -Pk / | awk 'NR==2 {print $4}') / 1024 ))
if (( free_mib < 8192 )); then
    fail "Not enough free disk space on /. BrianOS needs at least 8 GiB free, and only ${free_mib} MiB is free. Free space or enlarge the disk, then run the installer again."
fi

say 'BrianOS installs a separate desktop session. Your current desktop and Hyprland files are kept.'
note 'The desktop is a prebuilt download. Nothing is compiled. It needs about 8 GiB free on /.'
note 'Your administrator password is needed for sudo.'

if (( ! ASSUME_YES )); then
    printf '\n  %s1%s    %s\n  %s0%s    %s\n\n' "$accent" "$reset" 'Install BrianOS' "$accent" "$reset" 'Cancel' >&2
    printf '  %s›%s  Choose an option [0] ' "$accent" "$reset" >&2
    read -r choice </dev/tty || choice=0
    [[ $choice == 1 ]] || cancel
fi

if ! command -v git >/dev/null; then
    say 'git is missing. Installing git with pacman.'
    sudo pacman -S --needed git || fail 'Install git first: sudo pacman -S git'
fi

if [[ -d $SOURCE/.git ]]; then
    say 'Updating the BrianOS source'
    git -C "$SOURCE" remote set-url origin "$REPO_URL" 2>/dev/null || true
    if git -C "$SOURCE" fetch --depth=1 origin "$BRANCH" &&
       git -C "$SOURCE" checkout -f -B "$BRANCH" FETCH_HEAD &&
       git -C "$SOURCE" reset --hard FETCH_HEAD; then
        :
    else
        fail "Could not update $SOURCE. Check your connection and try again."
    fi
elif [[ -e $SOURCE ]]; then
    fail "$SOURCE exists and is not a Git checkout. Move it or set BRIANOS_SOURCE."
else
    say 'Downloading BrianOS'
    mkdir -p "$(dirname "$SOURCE")"
    git clone --depth=1 --branch "$BRANCH" "$REPO_URL" "$SOURCE" ||
        fail "Could not download BrianOS. Check your connection and try again."
fi

[[ -f $SOURCE/arch/system-setup.sh && -f $SOURCE/arch/install.sh ]] || fail 'The source folder is incomplete.'

# Make sure Windows line endings from older checkouts cannot break the scripts.
find "$SOURCE/arch" "$SOURCE/installer" -type f \( -name '*.sh' -o -name '*.py' -o -name '*.in' \) \
    -exec sed -i 's/\r$//' {} + 2>/dev/null || true
sed -i 's/\r$//' "$SOURCE/install.sh" "$SOURCE/arch/session.nix" 2>/dev/null || true

say 'Installing BrianOS'
note 'Step 1 of 3 · Host packages and PAM (system-setup.sh runs with sudo)'
note 'Step 2 of 3 · Prebuilt desktop download and activation'
note 'Step 3 of 3 · Login entry'
bash "$SOURCE/arch/install.sh" install --graphics "$GRAPHICS" ||
    fail 'The BrianOS install failed. Read the message above, fix the problem and run the installer again.'

printf '\n  %s✓%s  %sBrianOS installed%s in %ds\n' "$green" "$reset" "$bold" "$reset" "$(( SECONDS - STARTED ))" >&2
note 'Log out or restart, then choose BrianOS in the session menu.'
note 'Open Settings → About to see your BrianOS system information.'
note 'Commands are in ~/.local/bin. Add that folder to PATH to use short command names.'
note "Uninstall: bash $SOURCE/arch/install.sh uninstall (leave the BrianOS session first)"
if (( ! ASSUME_YES )) && [[ -t 0 ]]; then
    printf '\n  Restart the computer now? [y/N] ' >&2
    read -r answer || answer=n
    case ${answer,,} in
        y|yes) note 'Restarting'; sudo systemctl reboot ;;
        *) : ;;
    esac
fi
printf '\n' >&2
}

# `curl ... | bash` sends the script on stdin. Give the installer its own
# standard input so sudo, pacman and git cannot consume the remaining lines.
# Interactive runs use the terminal; unattended runs use /dev/null.
if (exec </dev/tty) 2>/dev/null; then
    main "$@" </dev/tty
else
    main "$@" </dev/null
fi

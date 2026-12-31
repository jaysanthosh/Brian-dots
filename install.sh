#!/usr/bin/env bash
# BrianOS installer for Arch Linux and Arch-based distributions.
# Usage: curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
# Options: --uninstall, --yes, --graphics mesa|nvidia|none, --build, --doctor, --help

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
BUILD=0
STARTED=$SECONDS
STEP=0
TOTAL_STEPS=5
STAGE_STARTED=$SECONDS

accent='' bold='' green='' red='' dim='' reset=''
if [[ -t 2 && ${TERM:-dumb} != dumb && ! -v NO_COLOR ]]; then
    accent=$'\e[1;36m' bold=$'\e[1m' green=$'\e[1;32m' red=$'\e[1;31m' dim=$'\e[2m' reset=$'\e[0m'
fi

say()  { printf '  %s\n' "$1" >&2; }
note() { printf '       %s\n' "$1" >&2; }
fail() { printf '\n  %s!%s  %s\n' "$red" "$reset" "$1" >&2; exit 1; }
cancel() { note 'Installation cancelled. Nothing was changed.'; exit 0; }
stage() {
    STEP=$((STEP + 1))
    STAGE_STARTED=$SECONDS
    printf '\n  %s[%s/%s]%s %s%s%s\n' "$accent" "$STEP" "$TOTAL_STEPS" "$reset" "$bold" "$1" "$reset" >&2
}
stage_ok() {
    printf '  %s✓%s %s %s(%ss)%s\n' "$green" "$reset" "$1" "$dim" "$((SECONDS - STAGE_STARTED))" "$reset" >&2
}
ask() {
    local prompt=$1 default=$2 answer
    if [[ ! -t 0 ]]; then return 1; fi
    printf '  %s›%s  %s [%s] ' "$accent" "$reset" "$prompt" "$default" >&2
    read -r answer || return 1
    [[ -n $answer ]] || answer=$default
    case ${answer,,} in
        1|y|yes) return 0 ;;
        *) return 1 ;;
    esac
}

usage() {
    cat >&2 <<EOF
BrianOS installer for Arch Linux and Arch-based systems

  curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
  curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --yes
  curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash -s -- --uninstall

Options:
  --yes                  Skip the confirmation question
  --graphics MODE        mesa (default), nvidia or none
  --build                Compile from source when no prebuilt release exists (development)
  --uninstall            Remove the installed BrianOS generation
  --doctor               Check the host requirements and print a report
  --help                 Show this help

Environment:
  BRIANOS_SOURCE         Clone folder (default: ~/.local/share/brianos/source)
  BRIANOS_REPO_URL       Git repository (default: https://github.com/jaysanthosh/Brian-dots.git)
  BRIANOS_BRANCH         Git branch (default: main)
EOF
}

ensure_git() {
    if ! command -v git >/dev/null; then
        say 'git is missing. Installing git with pacman.'
        note 'This is the only package the bootstrapper installs by itself.'
        sudo pacman -S --needed git || fail 'Install git first: sudo pacman -S git'
    fi
}

prepare_source() {
    if [[ -d $SOURCE/.git ]]; then
        say "Updating the BrianOS source in $SOURCE"
        git -C "$SOURCE" remote set-url origin "$REPO_URL" 2>/dev/null || true
        if git -C "$SOURCE" fetch --depth=1 origin "$BRANCH" &&
           git -C "$SOURCE" checkout -f -B "$BRANCH" FETCH_HEAD &&
           git -C "$SOURCE" reset --hard FETCH_HEAD; then
            note "Source is at $(git -C "$SOURCE" rev-parse --short HEAD) on branch $BRANCH"
        else
            fail "Could not update $SOURCE. Check your connection and try again."
        fi
    elif [[ -e $SOURCE ]]; then
        fail "$SOURCE exists and is not a Git checkout. Move it or set BRIANOS_SOURCE."
    else
        say 'Downloading the BrianOS source'
        note "Repository: $REPO_URL (branch $BRANCH)"
        mkdir -p "$(dirname "$SOURCE")"
        git clone --depth=1 --branch "$BRANCH" "$REPO_URL" "$SOURCE" ||
            fail "Could not download BrianOS. Check your connection and try again."
        note "Source is at $(git -C "$SOURCE" rev-parse --short HEAD) on branch $BRANCH"
    fi
}

normalize_source() {
    # Make sure Windows line endings from older checkouts cannot break the scripts.
    find "$SOURCE/arch" "$SOURCE/installer" -type f \( -name '*.sh' -o -name '*.py' -o -name '*.in' \) \
        -exec sed -i 's/\r$//' {} + 2>/dev/null || true
    sed -i 's/\r$//' "$SOURCE/install.sh" "$SOURCE/arch/session.nix" 2>/dev/null || true
}

while (( $# )); do
    case $1 in
        --uninstall) MODE=uninstall ;;
        --doctor) MODE=doctor ;;
        --yes|-y) ASSUME_YES=1 ;;
        --build) BUILD=1 ;;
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

printf '\n  %s◆%s  %sBrianOS%s  ·  installer for Arch Linux\n' "$accent" "$reset" "$bold" "$reset" >&2

if [[ $MODE == uninstall ]]; then
    TOTAL_STEPS=3
    ensure_git
    stage 'Preparing the uninstall'
    if [[ ! -f $SOURCE/arch/install.sh ]]; then
        # Uninstall must work even when the old checkout is gone.
        say "The old source is gone. Downloading it again into $SOURCE"
        mkdir -p "$(dirname "$SOURCE")"
        git clone --depth=1 --branch "$BRANCH" "$REPO_URL" "$SOURCE" ||
            fail "No BrianOS checkout at $SOURCE. Run the installer again or keep the clone you installed from."
    fi
    note "Source: $SOURCE (branch $BRANCH)"
    stage_ok 'Source is ready'
    note 'This removes the BrianOS session and restores the files the installer backed up.'
    note 'Leave the BrianOS desktop session first. Personal settings and backups are kept.'
    if (( ! ASSUME_YES )); then
        printf '\n  %s1%s    %s\n  %s0%s    %s\n\n' "$accent" "$reset" 'Uninstall BrianOS' "$accent" "$reset" 'Cancel' >&2
        ask 'Uninstall BrianOS? (1 = yes, 0 = cancel)' 0 || cancel
    fi
    stage 'Removing the BrianOS desktop files'
    bash "$SOURCE/arch/install.sh" uninstall ||
        fail 'The BrianOS uninstall failed. Read the message above and run the installer again.'
    stage_ok 'Desktop files removed and original files restored'
    stage 'Removing the login entry'
    session_entry="/usr/share/wayland-sessions/brianos-$(id -u).desktop"
    if [[ -f $session_entry ]]; then
        sudo rm -f "$session_entry" || note "Remove the login entry manually: sudo rm -f $session_entry"
        stage_ok 'Login entry removed'
    else
        note 'No extra login entry was found. Nothing to remove.'
    fi
    printf '\n  %s✓%s  %sBrianOS removed%s in %ds\n\n' "$green" "$reset" "$bold" "$reset" "$(( SECONDS - STARTED ))" >&2
    exit 0
fi

ensure_git

if [[ $MODE == doctor ]]; then
    TOTAL_STEPS=2
    stage 'Preparing the BrianOS source'
    prepare_source
    normalize_source
    stage_ok 'Source is ready'
    stage 'Checking the host requirements'
    bash "$SOURCE/arch/install.sh" doctor
    exit $?
fi

# The prebuilt desktop is imported into the root filesystem. Stop before any
# download when the disk cannot hold it, so pacman and Nix do not fill the disk.
free_mib=$(( $(df -Pk / | awk 'NR==2 {print $4}') / 1024 ))
required_mib=8192
(( BUILD )) && required_mib=25600
if (( free_mib < required_mib )); then
    fail "Not enough free disk space on /. BrianOS needs at least $(( required_mib / 1024 )) GiB free, and only ${free_mib} MiB is free. Free space or enlarge the disk, then run the installer again."
fi

printf '\n' >&2
say 'BrianOS installs a separate desktop session. Your current desktop and Hyprland files are kept.'
note "System: ${PRETTY_NAME:-Arch Linux} · kernel $(uname -r)"
note "User: $(id -un) · graphics mode: $GRAPHICS"
note "Source folder: $SOURCE"
note "Free disk space on /: ${free_mib} MiB (at least ${required_mib} MiB is required)"
if (( BUILD )); then
    note 'Source build requested: the desktop compiles locally and can take hours.'
else
    note 'The desktop is a prebuilt download. Nothing is compiled.'
    note 'Your administrator password is needed for sudo.'
fi
printf '\n' >&2
note 'Install plan:'
note '1 · Prepare the BrianOS source'
note '2 · Install host packages and PAM'
note '3 · Check the Nix store and system requirements'
if (( BUILD )); then
    note '4 · Compile the BrianOS desktop from source'
else
    note '4 · Download and unpack the prebuilt desktop'
fi
note '5 · Activate the BrianOS session and the login entry'

if (( ! ASSUME_YES )); then
    printf '\n  %s1%s    %s  %s(recommended)%s\n  %s0%s    %s\n\n' "$accent" "$reset" 'Install BrianOS' "$dim" "$reset" "$accent" "$reset" 'Cancel' >&2
    ask 'Install BrianOS? (1 = yes, 0 = cancel)' 1 || cancel
fi

stage 'Preparing the BrianOS source'
prepare_source
normalize_source
if [[ ! -f $SOURCE/arch/system-setup.sh || ! -f $SOURCE/arch/install.sh ]]; then
    fail 'The source folder is incomplete. Remove it and run the installer again.'
fi
stage_ok 'Source files are ready'

stage 'Installing host packages and PAM'
host_missing=''
for tool in nix nix-store python3 zstd pipewire xdg-desktop-portal; do
    command -v "$tool" >/dev/null || host_missing="${host_missing:+$host_missing, }$tool"
done
[[ -f /etc/pam.d/brianos-lock ]] || host_missing="${host_missing:+$host_missing, }PAM lock file"
if [[ -n $host_missing ]]; then
    note "Missing: $host_missing"
    note 'system-setup.sh installs the host packages, writes the PAM file and starts the Nix daemon.'
    note 'sudo may ask for your administrator password now.'
    sudo bash "$SOURCE/arch/system-setup.sh" ||
        fail 'Host setup failed. Read the message above and run the installer again.'
    stage_ok 'Host packages, PAM rules and the Nix daemon are ready'
else
    note 'Host packages, PAM rules and the Nix daemon are already present. Skipping this step.'
    stage_ok 'Host packages were already installed'
fi

stage 'Checking the Nix store and system requirements'
if [[ -d /nix/store && ! -d /nix/var/nix/gcroots/brianos ]]; then
    sudo install -d -m0755 /nix/var/nix/gcroots/brianos || true
fi
note 'The installer checks Nix, the Nix store, disk space and the host services.'
stage_ok 'Host checks are complete'

stage 'Downloading and activating the BrianOS desktop'
if (( BUILD )); then
    note 'Compiling the desktop from source. This can take hours.'
else
    note 'The desktop files, daily apps and the BrianOS session are written now.'
    note 'Download progress, checksums and activation messages appear below.'
fi
install_args=(install --graphics "$GRAPHICS")
if (( BUILD )); then install_args+=(--build); fi
bash "$SOURCE/arch/install.sh" "${install_args[@]}" ||
    fail 'The BrianOS install failed. Read the message above, fix the problem and run the installer again.'
stage_ok 'Desktop ready and activated'

stage 'Adding the login entry'
session_entry="/usr/share/wayland-sessions/brianos-$(id -u).desktop"
if [[ -f $session_entry ]]; then
    stage_ok 'Login entry is present'
else
    note 'The login entry is missing. Adding it now.'
    bash "$SOURCE/arch/install.sh" register-session ||
        fail "Could not add the login entry. Run: bash $SOURCE/arch/install.sh register-session"
    stage_ok 'Login entry added'
fi

printf '\n  %s✓%s  %sBrianOS installed%s in %ds\n\n' "$green" "$reset" "$bold" "$reset" "$(( SECONDS - STARTED ))" >&2
note 'Next steps:'
note '1. Log out or restart the computer.'
note '2. Choose BrianOS in the session menu.'
note '3. Open Settings → About to see your BrianOS system information.'
note 'Commands are in ~/.local/bin. Add that folder to PATH to use short command names.'
note 'Check the install later with: brianos-doctor'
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

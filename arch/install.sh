#!/usr/bin/env bash
# BrianOS manual installer entry point for Arch Linux and Arch-based systems.
# Usage: bash arch/install.sh install [--graphics mesa|nvidia|none]
#        bash arch/install.sh doctor
#        bash arch/install.sh register-session
#        bash arch/install.sh uninstall
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if ! command -v python3 >/dev/null 2>&1; then
    printf 'BrianOS: python3 is missing. Running host setup first with sudo.\n' >&2
    sudo bash "$here/system-setup.sh"
fi
if ! command -v nix >/dev/null 2>&1; then
    printf 'BrianOS: nix is missing. Running host setup first with sudo.\n' >&2
    sudo bash "$here/system-setup.sh"
fi
# The installer pins the imported desktop under this root. Nix does not always
# create the parent folder, so make it before the first prebuilt install.
if [[ -d /nix/store && ! -d /nix/var/nix/gcroots/brianos ]]; then
    sudo install -d -m0755 /nix/var/nix/gcroots/brianos || true
fi
exec python3 "$here/install.py" "$@"

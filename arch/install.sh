#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if ! command -v python3 >/dev/null 2>&1; then
    printf 'BrianOS: python3 is missing. Run host setup first: sudo bash %s/system-setup.sh\n' "$here" >&2
    exit 1
fi
exec python3 "$here/install.py" "$@"

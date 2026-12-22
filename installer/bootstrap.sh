#!/usr/bin/env bash
# One-command entry point: downloads the current BrianOS installer from main.
# Options are passed on: --uninstall, --yes, --graphics MODE, --help.
set -euo pipefail
url=${BRIANOS_INSTALL_URL:-https://raw.githubusercontent.com/jaysanthosh/BrianOS/main/install.sh}
if ! installer=$(curl -q -fsSL --proto '=https' --tlsv1.2 --max-time 120 "$url"); then
    echo 'Cannot download the BrianOS installer. Check your connection and try again.' >&2
    exit 1
fi
case $installer in
    '#!/usr/bin/env bash'*) ;;
    *) echo 'The BrianOS installer download is not a script. Try again later.' >&2; exit 1 ;;
esac
exec bash -c "$installer" install.sh "$@"

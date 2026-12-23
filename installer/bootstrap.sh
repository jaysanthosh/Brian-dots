#!/usr/bin/env bash
# https://github.com/jaysanthosh/Brian-dots
# Runs the newest BrianOS installer that passed the install and uninstall test in fresh Arch, Fedora and
# Ubuntu VMs (CI makes a release "latest" only then). Each release's installer is pinned to its exact sources
# and binaries. Options are passed on: --uninstall, --yes, --config FILE.
set -euo pipefail
url=${BRIANOS_RELEASE_URL:-https://github.com/jaysanthosh/Brian-dots/releases/latest/download/install.sh}
if ! installer=$(curl -q -fsSL --proto '=https' --tlsv1.2 --max-time 120 "$url"); then
    echo 'Cannot download the BrianOS installer. Check your connection and try again.' >&2
    exit 1
fi
case $installer in
    '#!/usr/bin/env bash'*) ;;
    *) echo 'The BrianOS installer download is not a script. Try again later.' >&2; exit 1 ;;
esac
exec bash -c "$installer" install.sh "$@"

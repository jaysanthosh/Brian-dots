#!/usr/bin/env bash
# BrianOS host setup for Arch Linux and Arch-based systems.
# Run as root with sudo. Safe to run again. Never run this on the developer's NixOS host.
set -euo pipefail
if [[ $EUID != 0 ]]; then echo 'Use sudo bash arch/system-setup.sh' >&2; exit 1; fi
# shellcheck disable=SC1091
source /etc/os-release
if [[ " ${ID:-} ${ID_LIKE:-} " != *' arch '* ]]; then echo 'Arch/Arch-derived system required' >&2; exit 1; fi

# The host packages and the prebuilt desktop need room on the root filesystem.
free_mib=$(( $(df -Pk / | awk 'NR==2 {print $4}') / 1024 ))
if (( free_mib < 8192 )); then
  echo "BrianOS needs at least 8 GiB free on /. Only ${free_mib} MiB is free." >&2
  echo 'Free space or enlarge the disk, then run the installer again.' >&2
  exit 1
fi

# Install only the packages BrianOS needs. Normal prompts stay interactive
# when a terminal is attached. Fall back to a full upgrade when the package
# database is stale or pacman reports a conflict.
packages=(
  nix python zstd
  dbus avahi polkit gnome-keyring
  pipewire pipewire-pulse wireplumber
  xdg-desktop-portal xdg-desktop-portal-gtk
  gvfs fuse3 udisks2 fontconfig libnotify accountsservice upower
  bluez bluez-utils networkmanager dnsmasq iw ddcutil brightnessctl
)
pacman_args=(-S --needed)
[[ -t 0 ]] || pacman_args+=(--noconfirm)
if ! pacman "${pacman_args[@]}" "${packages[@]}"; then
  echo 'Package database is stale or a conflict needs attention. Running a full upgrade.' >&2
  upgrade_args=(-Syu --needed)
  [[ -t 0 ]] || upgrade_args+=(--noconfirm)
  pacman "${upgrade_args[@]}" "${packages[@]}"
fi

# Allow only the active local seat to create virtual Moonlight controllers.
printf '%s\n' 'KERNEL=="uinput", SUBSYSTEM=="misc", TAG+="uaccess"' | install -Dm644 /dev/stdin /etc/udev/rules.d/70-quickgaming-input.rules
printf '%s\n' uinput | install -Dm644 /dev/stdin /etc/modules-load.d/quickgaming-input.conf
udevadm control --reload-rules
if modprobe uinput; then
  udevadm trigger --action=change --subsystem-match=misc --sysname-match=uinput
else
  echo 'QuickGaming TV requires kernel uinput support for controllers.' >&2
fi

# The Arch nix package creates the daemon socket, not /nix/store. Nix clients
# fail with `error: opening file "/nix/store": No such file or directory`
# until the store directory exists. Create it as root and initialize the store.
install -d -m 0755 /nix
install -d -m 1775 /nix/store
install -d -m 1777 /var/tmp
if command -v nix-store >/dev/null 2>&1; then
  nix-store --init || echo 'Nix store initialization did not finish. Run arch/system-setup.sh again.' >&2
fi

# Sandboxed Nix builds can fail on Arch with mount or compiler errors because
# the distribution does not always allow the private mount namespace. Disable
# the sandbox only when the administrator has not chosen a value yet.
if [[ -f /etc/nix/nix.conf ]]; then
  if ! grep -qE '^[[:space:]]*sandbox[[:space:]]*=' /etc/nix/nix.conf; then
    if [[ -s /etc/nix/nix.conf && -n $(tail -c 1 /etc/nix/nix.conf) ]]; then echo >>/etc/nix/nix.conf; fi
    printf '%s\n' 'sandbox = false' >>/etc/nix/nix.conf
  fi
else
  install -d -m 0755 /etc/nix
  printf '%s\n' 'sandbox = false' >/etc/nix/nix.conf
fi

# Build temporary files on disk, not on the small /tmp tmpfs. Large builds such
# as the compositor and Finder can fill /tmp on a machine with little memory.
tmp_changed=0
if [[ ! -f /etc/systemd/system/nix-daemon.service.d/brianos-tmp.conf ]]; then
  printf '%s\n' '[Service]' 'Environment=TMPDIR=/var/tmp' | install -Dm644 /dev/stdin /etc/systemd/system/nix-daemon.service.d/brianos-tmp.conf
  tmp_changed=1
fi
systemctl daemon-reload
systemctl enable --now nix-daemon.service nix-daemon.socket avahi-daemon.socket
if (( tmp_changed )); then systemctl try-restart nix-daemon.service; fi

# Allow the installing user to reach the Nix daemon socket on packages that
# restrict it to the nix-users group. The change applies at the next login.
if [[ -n ${SUDO_USER:-} && $SUDO_USER != root ]] && getent group nix-users >/dev/null && id "$SUDO_USER" >/dev/null 2>&1; then
  usermod -aG nix-users "$SUDO_USER" || true
fi

# Prebuilt BrianOS store paths from the public cache.
cache_content=$'extra-substituters = https://brianos.cachix.org\nextra-trusted-public-keys = brianos.cachix.org-1:B04vWXj0jhmDGZ+w3MRFzVxnrEScH+x6uO9GyOlHp6A='
cache_changed=0
if [[ ! -f /etc/nix/brianos.conf || $(</etc/nix/brianos.conf) != "$cache_content" ]]; then
  printf '%s\n' "$cache_content" | install -Dm644 /dev/stdin /etc/nix/brianos.conf
  cache_changed=1
fi
if ! grep -qxF '!include brianos.conf' /etc/nix/nix.conf 2>/dev/null; then
  if [[ -s /etc/nix/nix.conf && -n $(tail -c 1 /etc/nix/nix.conf) ]]; then echo >>/etc/nix/nix.conf; fi
  printf '%s\n' '!include brianos.conf' >>/etc/nix/nix.conf
  cache_changed=1
fi
if (( cache_changed )); then systemctl try-restart nix-daemon.service; fi

python3 "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/pam_setup.py"
printf '%s\n' 'Host prerequisites installed. Run arch/install.sh install as your regular user.' \
  'Existing display manager, network configuration and GPU driver were not replaced.'

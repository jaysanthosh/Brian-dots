#!/usr/bin/env bash
# Explicit host setup only. Never run this on the developer's NixOS host.
set -euo pipefail
if [[ $EUID != 0 ]]; then echo 'Use sudo bash arch/system-setup.sh' >&2; exit 1; fi
source /etc/os-release
if [[ " ${ID:-} ${ID_LIKE:-} " != *' arch '* ]]; then echo 'Arch/Arch-derived system required' >&2; exit 1; fi
# Full upgrade: never create a pacman partial upgrade. Keep normal pacman prompts.
pacman -Syu --needed nix python dbus avahi polkit gnome-keyring pipewire pipewire-pulse wireplumber \
  xdg-desktop-portal xdg-desktop-portal-gtk gvfs fuse3 udisks2 fontconfig libnotify accountsservice upower bluez bluez-utils networkmanager dnsmasq iw ddcutil brightnessctl
# Allow only the active local seat to create virtual Moonlight controllers.
printf '%s\n' 'KERNEL=="uinput", SUBSYSTEM=="misc", TAG+="uaccess"' | install -Dm644 /dev/stdin /etc/udev/rules.d/70-quickgaming-input.rules
printf '%s\n' uinput | install -Dm644 /dev/stdin /etc/modules-load.d/quickgaming-input.conf
udevadm control --reload-rules
if modprobe uinput; then
  udevadm trigger --action=change --subsystem-match=misc --sysname-match=uinput
else
  echo 'QuickGaming TV requires kernel uinput support for controllers.' >&2
fi
systemctl enable --now nix-daemon.socket avahi-daemon.socket
# BrianOS builds its own generation locally; no external binary cache is required.
python3 "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/pam_setup.py"
printf '%s\n' 'Host prerequisites installed. Run arch/install.sh doctor and install as your regular user.' \
  'Existing display manager, network configuration and GPU driver were not replaced.' \
  'If Nix denies access, follow the ArchWiki Nix build-users/daemon setup and open a new login shell.'

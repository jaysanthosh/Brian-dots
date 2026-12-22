{ pkgs, lib, ... }:
let
  start = pkgs.writeShellScriptBin "start-brianos" ''
    launcher="$HOME/.local/bin/start-brianos"
    if [ "$UID" = 0 ] || [ ! -x "$launcher" ]; then
      echo "Install BrianOS for this account first." >&2
      exit 1
    fi
    exec "$launcher"
  '';
  session = pkgs.runCommand "brianos-login" {
    passthru.providedSessions = [ "brianos" ];
  } ''
    mkdir -p $out/share/wayland-sessions
    cat >$out/share/wayland-sessions/brianos.desktop <<EOF
[Desktop Entry]
Name=BrianOS
Type=Application
Exec=${start}/bin/start-brianos
DesktopNames=BrianOS;Hyprland;
EOF
  '';
in {
  environment.systemPackages = [ start pkgs.dbus pkgs.pavucontrol pkgs.xdg-user-dirs ];
  programs.kdeconnect.enable = true;
  programs.fuse.enable = true;
  programs.xwayland.enable = true;
  services.udisks2.enable = true;
  services.upower.enable = true;
  services.flatpak.enable = true;
  services.gnome.gnome-keyring.enable = lib.mkDefault true;
  services.pipewire.pulse.enable = lib.mkDefault true;
  services.pipewire.alsa.enable = lib.mkDefault true;
  security.rtkit.enable = lib.mkDefault true;
  hardware.bluetooth.enable = lib.mkDefault true;
  hardware.i2c.enable = lib.mkDefault true;
  services.displayManager.sessionPackages = [ session ];
  security.pam.services.brianos-lock = {};
  security.pam.services.brianos-lock-fprint = { fprintAuth = true; };
  security.polkit.enable = lib.mkDefault true;
  services.dbus.enable = true;
  services.gvfs.enable = lib.mkDefault true;
  services.gvfs.package = lib.mkDefault pkgs.gvfs;
  services.pipewire.enable = lib.mkDefault true;
  services.pipewire.wireplumber.enable = lib.mkDefault true;
  programs.dconf.enable = lib.mkDefault true;
  hardware.graphics.enable = lib.mkDefault true;
  xdg.portal.enable = true;
  xdg.portal.config.brianos.default = lib.mkDefault [ "hyprland" "gtk" ];
  xdg.portal.extraPortals = [ pkgs.xdg-desktop-portal-gtk ];
}

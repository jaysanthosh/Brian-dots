{ pkgs }:
let
  python = pkgs.python3.withPackages (p: [ p.pygobject3 ]);
  launcher = pkgs.writeShellScript "brianos-finder-portal" ''
    export GI_TYPELIB_PATH="${pkgs.glib.out}/lib/girepository-1.0:''${GI_TYPELIB_PATH:-}"
    exec ${python}/bin/python3 ${./portal.py}
  '';
in pkgs.runCommand "brianos-finder-portal" {} ''
  mkdir -p $out/share/xdg-desktop-portal/portals $out/share/dbus-1/services
  cat > $out/share/xdg-desktop-portal/portals/brianos-finder.portal <<'PORTAL'
[portal]
DBusName=org.brianos.FinderPortal
Interfaces=org.freedesktop.impl.portal.FileChooser;
UseIn=Hyprland;
PORTAL
  cat > $out/share/dbus-1/services/org.brianos.FinderPortal.service <<SERVICE
[D-BUS Service]
Name=org.brianos.FinderPortal
Exec=${launcher}
SERVICE
''

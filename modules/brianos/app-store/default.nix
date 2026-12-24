# storePkgs is the newer nixpkgs already locked for Hyprland: current Bazaar
# releases crash when built against the libraries in the desktop's own nixpkgs.
{ pkgs, storePkgs }:
let
  theme = import ../tahoe-theme.nix { inherit pkgs; };
  store = storePkgs.bazaar.overrideAttrs (old: {
    pname = "brianos-bazaar";
    version = "0.10.1";
    # The nixpkgs locked for Hyprland may ship an older Bazaar source. Pin the
    # 0.10.1 release archive so the patches always apply to the same layout.
    # GNOME GitLab returns HTTP 406 to some CI downloads, so the same archive
    # is mirrored as a BrianOS release asset. The hash is the upstream archive.
    src = pkgs.fetchurl {
      url = "https://github.com/jaysanthosh/Brian-dots/releases/download/sources-bazaar-0.10.1/bazaar-v0.10.1.tar.gz";
      hash = "sha256-/0HvidvwC8ik0QswcOtRW4iA8VetgwNa6jR9hArdups=";
    };
    postPatch = (old.postPatch or "") + ''
      ${pkgs.python3}/bin/python3 ${./brand.py} .
      ${pkgs.python3}/bin/python3 ${./tahoe}/adapt.py .
      cp ${../finder/focus-input.c} src/qi-focus.inc
      substituteInPlace src/bz-window.blp src/bz-full-view.blp \
        --replace-fail "@QI_ART@" "${./tahoe/icons}"
      substituteInPlace src/qi-catalog.inc \
        --replace-fail "@QI_ART@" "${./tahoe/icons}" \
        --replace-fail "@QI_PYTHON@" "${pkgs.python3}/bin/python3" \
        --replace-fail "@QI_MINIMIZE@" "${./tahoe/minimize.py}" \
        --replace-fail "@QI_STYLE@" "${./app-store.css}" \
        --replace-fail "@QI_THEME@" "${theme}/share/themes"
    '';
    # Replaced below by an entry that also prepares Flathub.
    postInstall = (old.postInstall or "") + ''
      rm $out/share/applications/io.github.kolunmi.Bazaar.desktop
      install -Dm644 ${../apps-icon/app-store.png} \
        $out/share/icons/hicolor/512x512/apps/app-store.png
    '';
    # Interface languages on distributions without Nix locale data.
    preFixup = ''
      gappsWrapperArgs+=(--set-default LOCALE_ARCHIVE ${pkgs.glibcLocales}/lib/locale/locale-archive)
    '' + old.preFixup;
  });
  launcher = pkgs.writeShellScriptBin "brianos-app-store" ''
    exec ${pkgs.python3}/bin/python3 -I ${./launch.py} ${storePkgs.flatpak}/bin/flatpak \
      ${./flathub.flatpakrepo} ${store}/bin/bazaar-daemon "$@"
  '';
  desktop = pkgs.makeDesktopItem {
    # Matches the application ID, for window grouping and notifications.
    name = "io.github.kolunmi.Bazaar";
    desktopName = "App Store";
    genericName = "Software";
    comment = "Find, install and update apps from Flathub";
    exec = "${launcher}/bin/brianos-app-store %U";
    icon = "app-store";
    categories = [ "System" "PackageManager" ];
    keywords = [ "apps" "software" "install" "flatpak" "flathub" "bazaar" "loja" "aplicativos" "tienda" "aplicaciones" ];
    mimeTypes = [ "x-scheme-handler/appstream" "x-scheme-handler/flatpak" "x-scheme-handler/flatpak+https"
      "application/vnd.flatpak" "application/vnd.flatpak.ref" ];
    startupWMClass = "io.github.kolunmi.Bazaar";
  };
in pkgs.symlinkJoin {
  name = "brianos-app-store";
  paths = [ launcher desktop store ];
  passthru = { inherit store; };
}

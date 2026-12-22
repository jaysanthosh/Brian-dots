{
  description = "BrianOS — complete Tahoe-inspired NixOS/Hyprland desktop";
  inputs = {
    nixgl = { url = "github:nix-community/nixGL"; inputs.nixpkgs.follows = "nixpkgs"; };
    nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";
    nixpkgs-patched.url = "github:NixOS/nixpkgs/9fbb54b33e91ee4ca368e35a78e0613c720600b3";
    hyprland-src.url = "git+https://github.com/hyprwm/Hyprland.git?rev=11cbc6c577b84ffb1edf4df3fc5b6128c3ae6947&submodules=1";
    noctalia-src = { url = "git+https://github.com/noctalia-dev/noctalia.git"; inputs.nixpkgs.follows = "nixpkgs-patched"; };
    noctalia-legacy-src = { url = "git+https://github.com/noctalia-dev/noctalia.git?ref=legacy-v4"; inputs.nixpkgs.follows = "nixpkgs-patched"; };
    eqsh-src = { url = "git+https://github.com/eq-desktop/eqsh.git?submodules=1"; flake = false; };
    rosa-src = { url = "git+https://github.com/fedyaqq34356/rosa.git"; flake = false; };
    brianos-src = { url = "path:./upstream/brianos"; flake = false; };
    caelestia-shell = { url = "git+https://github.com/caelestia-dots/shell.git"; inputs.nixpkgs.follows = "nixpkgs"; };
  };
  outputs = inputs@{ self, nixpkgs, ... }: let
    system = "x86_64-linux";
    demo = nixpkgs.lib.nixosSystem {
      inherit system;
      modules = [ self.nixosModules.default {
        nixpkgs.config.allowUnfree = true;
        brianos = { enable = true; user = "demo"; };
        users.users.demo = { isNormalUser = true; home = "/home/demo"; };
        fileSystems."/" = { device = "none"; fsType = "tmpfs"; };
        boot.loader.grub.enable = false;
        system.stateVersion = "26.05";
      } ];
    };
    gamingTests = import ./nix/gaming-tests.nix {
      pkgs = demo.pkgs;
      inherit (demo.config.system.build) brianosControllers brianosGamingPython brianosGamingStream brianosSource;
    };
  in {
    nixosModules.default = import ./nix/module.nix { inherit inputs; };
    packages.${system} = {
      # The compiled part is public and cached by CI; the package adds Steam's own files.
      wallpaper-engine-core = import ./packages/wallpaper-engine/engine.nix { pkgs = import nixpkgs { inherit system; }; };
      wallpaper-engine = import ./packages/wallpaper-engine.nix { pkgs = import nixpkgs { inherit system; }; engine = self.packages.${system}.wallpaper-engine-core; };
      darling = import ./packages/mac-apps.nix { pkgs = import nixpkgs { inherit system; config.allowUnfree = true; }; };
      darling-experimental = import ./packages/darling-experimental.nix { pkgs = import nixpkgs { inherit system; config.allowUnfree = true; }; };
      darling-language = import ./packages/darling-language.nix { pkgs = import nixpkgs { inherit system; config.allowUnfree = true; }; };
      darling-naturallanguage = import ./packages/darling-naturallanguage.nix { pkgs = import nixpkgs { inherit system; config.allowUnfree = true; }; };
      default = demo.config.system.build.brianos;
      brianos = demo.config.system.build.brianos;
      activity-monitor = demo.config.system.build.brianosActivityMonitor;
      shell = demo.config.system.build.brianos;
      controller-photos = demo.config.system.build.brianosControllerPhotos;
      controllers = demo.config.system.build.brianosControllers;
      gaming-stream = demo.config.system.build.brianosGamingStream;
      gaming-test-tools = gamingTests.tools;
      gaming-tests = gamingTests.tests;
      shell-source = demo.config.system.build.brianosSource;
      glass-plugin = demo.config.system.build.brianosGlass;
      geometry-plugin = demo.config.system.build.brianosGeometry;
      window-frames-plugin = demo.config.system.build.brianosWindowFrames;
      finder-theme = demo.config.system.build.brianosFinderTheme;
      arch-finder = builtins.head (builtins.filter
        (p: p.name == "brianos-finder" || (p.pname or "") == "brianos-finder")
        demo.config.environment.systemPackages);
      app-store = builtins.head (builtins.filter
        (p: p.name == "brianos-app-store") demo.config.environment.systemPackages);
      anima = builtins.head (builtins.filter
        (p: (p.pname or "") == "brianos-anima") demo.config.environment.systemPackages);
      workspace-scripts = builtins.head (builtins.filter
        (p: p.name == "infinite-desktop-scripts") demo.config.environment.systemPackages);
      hyprland-config = builtins.head (builtins.filter
        (p: p.name == "hyprland-config") demo.config.environment.systemPackages);
      rice-shell = demo.config.system.build.riceShell;
      hyprland = demo.config.programs.hyprland.package;
      discord-client = demo.pkgs.discord;
      ardia = import ./nix/ardia { pkgs = demo.pkgs; };
      arch-noctalia = demo.pkgs.noctalia-shell.unwrapped;
      arch-qs-legacy = inputs.noctalia-legacy-src.inputs.noctalia-qs.packages.${system}.default;
      arch-qs = (inputs.caelestia-shell.inputs.quickshell.packages.${system}.default.override {
        withX11 = false; withI3 = false;
      }).unwrapped;
      arch-mesa = import ./nix/gpu { pkgs = nixpkgs.legacyPackages.${system}; mesa = inputs.nixgl.packages.${system}.nixGLIntel; };
      arch = import ./nix/arch.nix { desktop = demo; inherit inputs; };
      installer-setup = import ./installer/setup.nix { desktop = demo; inherit inputs; };
    };
    # A private compositor and software rendering for tests/test_wallpaper_engine_demand.py.
    devShells.${system}.wallpaper-engine-test = let pkgs = import nixpkgs { inherit system; }; in pkgs.mkShellNoCC {
      packages = [ pkgs.sway-unwrapped pkgs.ffmpeg-headless pkgs.grim (pkgs.python3.withPackages (p: [ p.pillow ])) ];
      GBM_BACKENDS_PATH = "${pkgs.mesa}/lib/gbm";
      LIBGL_DRIVERS_PATH = "${pkgs.mesa}/lib/dri";
      __EGL_VENDOR_LIBRARY_FILENAMES = "${pkgs.mesa}/share/glvnd/egl_vendor.d/50_mesa.json";
    };
    # Store paths pinned by installer/render.sh and published as outputs.json.
    archOutputs = let p = self.packages.${system}; in {
      bundle = p.arch.outPath;
      # Only publish references. Optional applications stay out of the CI build.
      ardia = p.ardia.outPath;
      discord = p.discord-client.outPath;
      "arch-mesa" = p.arch-mesa.outPath;
      "installer-setup" = p.installer-setup.outPath;
    };
    checks.${system} = {
      configuration = demo.config.system.build.toplevel;
      gaming = gamingTests.tests;
      gaming-shell = gamingTests.shell;
    };
  };
}

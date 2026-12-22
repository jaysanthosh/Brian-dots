{
  description = "Meu NixOS com BrianOS";
  inputs = {
    brianos.url = "git+ssh://git@github.com/jaysanthosh/BrianOS.git?ref=main";
    nixpkgs.follows = "brianos/nixpkgs";
  };
  outputs = inputs@{ nixpkgs, ... }: {
    nixosConfigurations.meupc = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        ./configuration.nix # mantenha o SEU host, discos e bootloader
        inputs.brianos.nixosModules.default
        {
          nixpkgs.config.allowUnfree = true;
          brianos = {
            enable = true;
            user = "seuusuario";
            discord = { enable = true; clients = [ "canary" ]; };
          };
        }
      ];
    };
  };
}

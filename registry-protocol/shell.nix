let
  packages = rev: narHash: import (builtins.fetchTree {
    type = "github";
    owner = "NixOS";
    repo = "nixpkgs";
    inherit rev narHash;
  }) { };
  pkgs = packages "674a2028661e550a97400c1cc992b9cca9a668a1"
    "sha256-T2+XBfNbf9pecLUWS4+RtuVNZ3W8K5taG5QdV71mWlk=";
  bookPackages = packages "e0464e47880a69896f0fb1810f00e0de469f770a"
    "sha256-zy/ar3GpnzuGRCwrr6zV/QicoZcqd2kNNhkRDECfStU=";
  mdbook = assert bookPackages.mdbook.version == "0.4.40"; bookPackages.mdbook;
  pnpm = assert pkgs.pnpm_10.version == "10.34.7"; pkgs.pnpm_10;
in pkgs.mkShell {
  packages = [ pkgs.git pkgs.nodejs_22 pkgs.python3 pnpm mdbook ];
}

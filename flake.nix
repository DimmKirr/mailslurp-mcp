{
  description = "MailSlurp MCP Server — disposable email inboxes via Model Context Protocol";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = {
    self,
    nixpkgs,
    flake-utils,
  }:
    flake-utils.lib.eachDefaultSystem (system: let
      pkgs = nixpkgs.legacyPackages.${system};

      # Configurable Python version: python310, python311, python312, python313
      python = pkgs.python312;
      pythonPkgs = python.pkgs;

      # mailslurp-client is not in nixpkgs; package it from PyPI.
      # Runtime deps (urllib3, six, certifi, python-dateutil) are all in nixpkgs.
      mailslurp-client = pythonPkgs.buildPythonPackage {
        pname = "mailslurp-client";
        version = "17.3.0";
        src = pythonPkgs.fetchPypi {
          pname = "mailslurp_client";
          version = "17.3.0";
          hash = ""; # nix build will tell you the correct hash on first run
        };
        build-system = [pythonPkgs.setuptools];
        dependencies = with pythonPkgs; [
          urllib3
          six
          certifi
          python-dateutil
        ];
        doCheck = false;
      };

      mailslurpMcp = pythonPkgs.buildPythonApplication {
        pname = "mailslurp-mcp";
        version = "0.1.0";
        src = ./.;
        pyproject = true;
        build-system = [pythonPkgs.setuptools];
        dependencies = with pythonPkgs; [
          fastmcp
          mailslurp-client
        ];
        doCheck = false;
      };
    in {
      packages = {
        default = mailslurpMcp;
        mailslurp-mcp = mailslurpMcp;
      };

      # Dev shell with test dependencies
      devShells.default = pkgs.mkShell {
        packages = [
          (python.withPackages (ps: with ps; [
            fastmcp
            mailslurp-client
            pytest
            pytest-asyncio
            black
          ]))
          pkgs.ruff
        ];
      };
    });
}

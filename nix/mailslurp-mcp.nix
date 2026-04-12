# mailslurp-mcp.nix — MailSlurp MCP server for Claude
# Usage: import in your home-manager configuration
# Pattern follows nixhome/modules/electronics.nix (kicad-mcp)
{pkgs, ...}: let
  # mailslurp-client is not in nixpkgs; package it from PyPI.
  mailslurp-client = pkgs.python3Packages.buildPythonPackage {
    pname = "mailslurp-client";
    version = "17.3.0";
    src = pkgs.python3Packages.fetchPypi {
      pname = "mailslurp_client";
      version = "17.3.0";
      hash = ""; # nix build will tell you the correct hash on first run
    };
    build-system = [pkgs.python3Packages.setuptools];
    dependencies = with pkgs.python3Packages; [
      urllib3
      six
      certifi
      python-dateutil
    ];
    doCheck = false;
  };

  mailslurpMcp = pkgs.python3Packages.buildPythonApplication {
    pname = "mailslurp-mcp";
    version = "0.1.0";
    src = pkgs.fetchFromGitHub {
      owner = "DimmKirr";
      repo = "mailslurp-mcp";
      rev = "main"; # update to release tag when available
      hash = ""; # nix build will tell you the correct hash on first run
    };
    pyproject = true;
    build-system = [pkgs.python3Packages.setuptools];
    dependencies = with pkgs.python3Packages; [
      fastmcp
      mailslurp-client
    ];
    doCheck = false;
  };
in {
  home.packages = [mailslurpMcp];

  devcell.managedMcp.servers."mailslurp-mcp" = {
    command = "mailslurp-mcp";
    args = [];
    # Reads MAILSLURP_API_KEY from the environment at runtime
  };
}

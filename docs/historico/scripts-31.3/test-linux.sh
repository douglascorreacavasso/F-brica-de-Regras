#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Somente em runner/VM descartável: instala e remove o pacote de teste.
sudo apt-get update
sudo apt-get install -y ./releases/FabricaDeRegras-Linux.deb xvfb xauth
trap 'sudo apt-get remove -y fabrica-de-regras' EXIT
xvfb-run -a fabrica-de-regras --self-test "$PWD/releases/smoke-linux.json"
/usr/bin/python3 -c 'import json; assert json.load(open("releases/smoke-linux.json"))["ok"]'
sudo apt-get remove -y fabrica-de-regras
trap - EXIT
! command -v fabrica-de-regras

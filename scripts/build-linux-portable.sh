#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py=${MRE_BUILD_PYTHON:-python}; mkdir -p releases
"$py" -m PyInstaller --noconfirm --clean --onedir --name FabricaDeRegras --add-data 'assets:assets' --paths PROGRAMA --collect-all soundfile --collect-all _soundfile_data --exclude-module pkg_resources --exclude-module setuptools PROGRAMA/desktop.py
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
cp -a dist/FabricaDeRegras "$work/"
tar -C "$work" -czf releases/FabricaDeRegras-Linux-x64-portable.tar.gz FabricaDeRegras
# Verify the actual archive, extracted into a different path, with no Python on PATH.
rm -rf "$work/FabricaDeRegras"
tar -C "$work" -xzf releases/FabricaDeRegras-Linux-x64-portable.tar.gz
xvfb-run -a env -u PYTHONPATH -u PYTHONHOME "$work/FabricaDeRegras/FabricaDeRegras" --self-test "$PWD/releases/smoke-linux-portable.json"
"$py" -c 'import json; assert json.load(open("releases/smoke-linux-portable.json",encoding="utf-8"))["ok"] is True'

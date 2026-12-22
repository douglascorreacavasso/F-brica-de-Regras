#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
arch=$(uname -m); version=$(cat VERSION)
case "$arch" in arm64|x86_64) ;; *) exit 1;; esac
mkdir -p releases
py=${MRE_BUILD_PYTHON:-python}
"$py" -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaDeRegras --osx-bundle-identifier br.edu.opet.douglas.fabrica-regras --icon assets/icone.icns --add-data 'assets:assets' --paths PROGRAMA --collect-all soundfile --collect-all _soundfile_data --exclude-module pkg_resources --exclude-module setuptools PROGRAMA/desktop.py
app="$PWD/dist/FabricaDeRegras.app"
# Verifica o executável dentro do bundle antes de criar o instalador.
"$app/Contents/MacOS/FabricaDeRegras" --self-test "$PWD/dist/smoke-mac.json"
"$py" -c 'import json; assert json.load(open("dist/smoke-mac.json"))["ok"]'
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
mkdir -p "$work/root/Applications"
ditto "$app" "$work/root/Applications/FabricaDeRegras.app"
pkg="$PWD/releases/FabricaDeRegras-macOS-$arch.pkg"
pkgbuild --root "$work/root" --install-location / --identifier br.edu.opet.douglas.fabrica-regras --version "$version" "$pkg"
# Teste de instalação somente em runner descartável.
sudo installer -pkg "$pkg" -target /
/Applications/FabricaDeRegras.app/Contents/MacOS/FabricaDeRegras --self-test "$PWD/releases/smoke-macos-$arch.json"
"$py" -c 'import json,sys; assert json.load(open(sys.argv[1]))["ok"]' "releases/smoke-macos-$arch.json"
sudo rm -rf /Applications/FabricaDeRegras.app
sudo pkgutil --forget br.edu.opet.douglas.fabrica-regras

# Portable fallback: preserve bundle metadata and symlinks with ditto.
zip="$PWD/releases/FabricaDeRegras-macOS-$arch-portable.zip"
(cd "$PWD/dist" && zip -qry "$zip" FabricaDeRegras.app)
mkdir -p "$work/portable"
ditto -x -k "$zip" "$work/portable"
"$work/portable/FabricaDeRegras.app/Contents/MacOS/FabricaDeRegras" --self-test "$PWD/releases/smoke-macos-$arch-portable.json"
"$py" -c 'import json,sys; assert json.load(open(sys.argv[1],encoding="utf-8"))["ok"] is True' "releases/smoke-macos-$arch-portable.json"

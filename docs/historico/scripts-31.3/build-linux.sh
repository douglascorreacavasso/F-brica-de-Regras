#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(cat VERSION)
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
p="$work/pkg"; mkdir -p "$p/DEBIAN" "$p/opt/fabrica-de-regras/PROGRAMA" "$p/opt/fabrica-de-regras/assets" "$p/usr/bin" "$p/usr/share/applications" "$p/usr/share/icons/hicolor/256x256/apps" "$p/usr/share/doc/fabrica-de-regras" releases
cat > "$p/DEBIAN/control" <<CONTROL
Package: fabrica-de-regras
Version: $version
Section: science
Priority: optional
Architecture: all
Maintainer: Douglas Corrêa Cavasso <douglas.cavasso@opet.edu.br>
Depends: python3 (>= 3.10), python3-tk, python3-numpy, python3-scipy, python3-pil, python3-opencv, python3-soundfile
Description: Fabrica de Regras - engenharia de conhecimento local
 Desktop para descoberta de regras e analise multimodal.
CONTROL
for name in desktop fabrica interface identidade_app laboratorio mre mfo mrc meta descoberta evidencia mcr_melhorias; do cp "PROGRAMA/$name.py" "$p/opt/fabrica-de-regras/PROGRAMA/"; done
cp assets/icone.{png,ico,svg} "$p/opt/fabrica-de-regras/assets/"
cp assets/icone.png "$p/usr/share/icons/hicolor/256x256/apps/fabrica-de-regras.png"
cp README.md docs/{USO,BETA_TESTER}.md "$p/usr/share/doc/fabrica-de-regras/"
cat > "$p/usr/bin/fabrica-de-regras" <<'LAUNCH'
#!/bin/sh
exec /usr/bin/python3 /opt/fabrica-de-regras/PROGRAMA/desktop.py "$@"
LAUNCH
chmod 755 "$p/usr/bin/fabrica-de-regras"
cat > "$p/usr/share/applications/fabrica-de-regras.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Fábrica de Regras
Comment=Engenharia de conhecimento local
Exec=fabrica-de-regras
Icon=fabrica-de-regras
Terminal=false
Categories=Science;Utility;
DESKTOP
dpkg-deb --root-owner-group --build "$p" releases/FabricaDeRegras-Linux.deb

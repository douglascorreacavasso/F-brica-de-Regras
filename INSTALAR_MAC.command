#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "$(uname -s)" = Darwin ] || { echo 'Este inicializador é para macOS.' >&2; exit 2; }
arch=$(uname -m)
if [ "$(sysctl -n hw.optional.arm64 2>/dev/null || true)" = 1 ]; then arch=arm64; fi
case "$arch" in arm64|x86_64) ;; *) echo 'Arquitetura não suportada.' >&2; exit 2;; esac
base="$PWD/downloads"
archive="$base/FabricaDeRegras-macOS-$arch-portable.zip"
bootstrap="$base/Instalar-MRE-macOS-$arch"
[ -f "$archive" ] && [ -f "$base/SHA256SUMS.txt" ] && [ -x "$bootstrap" ] || { echo 'Pacote portátil macOS completo e manifesto ainda não disponíveis neste ZIP. Não será iniciada uma instalação parcial.' >&2; exit 2; }
exec "$bootstrap" --offline --local "$base" "$@"

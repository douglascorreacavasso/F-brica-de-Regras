#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "$(uname -s):$(uname -m)" = "Linux:x86_64" ] || { echo 'Este pacote Linux destina-se a x64.' >&2; exit 2; }
base="$PWD/downloads"
archive="$base/FabricaDeRegras-Linux-x64-portable.tar.gz"
bootstrap="$base/Instalar-MRE-Linux-x64"
[ -f "$archive" ] && [ -f "$base/SHA256SUMS.txt" ] && [ -x "$bootstrap" ] || { echo 'Pacote portátil Linux completo e manifesto ainda não disponíveis neste ZIP. Não será iniciada uma instalação parcial.' >&2; exit 2; }
exec "$bootstrap" --offline --local "$base" "$@"

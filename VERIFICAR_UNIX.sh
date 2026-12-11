#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$(uname -s):$(uname -m)" in
 Linux:x86_64) bootstrap=downloads/Instalar-MRE-Linux-x64;;
 Darwin:arm64|Darwin:x86_64) arch=$(uname -m); if [ "$(sysctl -n hw.optional.arm64 2>/dev/null || true)" = 1 ]; then arch=arm64; fi; bootstrap="downloads/Instalar-MRE-macOS-$arch";;
 *) echo 'Sistema/arquitetura ainda não suportado.'; exit 2;;
esac
[ -x "$bootstrap" ] || { echo 'Recuperador nativo ausente. Consulte INSTALACAO.md.'; exit 2; }
if [ "$#" -gt 0 ]; then exec "$bootstrap" --verify-installed --exe "$1"; fi
exec "$bootstrap" --verify-installed

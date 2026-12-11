#!/bin/sh
set -eu
# Operação normal: nunca inicia Python global.
state="$HOME/FabricaDeRegras/ativo.txt"
[ -r "$state" ] || { printf '%s\n' 'Nenhum pacote Unix instalado. Consulte INSTALACAO.md.' >&2; exit 2; }
IFS= read -r executable < "$state"
case "$executable" in "$HOME/FabricaDeRegras/"*) ;; *) echo 'Caminho ativo inválido.' >&2; exit 2;; esac
[ -x "$executable" ] || { echo 'Executável instalado ausente.' >&2; exit 2; }
exec "$executable" "$@"

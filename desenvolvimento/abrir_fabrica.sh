#!/bin/sh
cd "$(dirname "$0")/../PROGRAMA" || exit 1
exec python3 fabrica.py "$@"

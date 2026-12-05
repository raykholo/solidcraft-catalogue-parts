#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$1"
python3 "$here/build.py" --out "$1"
python3 "$here/run_codes.py" "$1"
python3 -m runtime.parametric.native_parse "vendors/atlas-tube/hss/rectangular" "$1"

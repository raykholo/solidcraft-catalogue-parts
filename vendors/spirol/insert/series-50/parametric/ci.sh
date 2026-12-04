#!/bin/bash
set -eu
P=$(dirname "$0")
mkdir -p .lane/spirol-50
export TMPDIR="$PWD/.lane/spirol-50"
export PYTHONPYCACHEPREFIX="$TMPDIR/pycache"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/spirol/insert/series-50" "$1"

#!/bin/bash
set -eu
P=vendors/camcar/socket/screws-metric/parametric
O=$1
export TMPDIR="$PWD/.lane/tmp"
mkdir -p "$TMPDIR"
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.native_parse "vendors/camcar/socket/screws-metric" "$1"

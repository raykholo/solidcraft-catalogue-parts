#!/bin/bash
set -eu
P=vendors/misumi/gear/spur-gear/parametric
O=$1
mkdir -p .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
mkdir -p "$O"
python3 "$P/build.py" --out "$O/build"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.native_parse "vendors/misumi/gear/spur-gear" "$1"

#!/bin/bash
set -eu
P=vendors/misumi/gear/bevel/parametric
O=$1
mkdir -p "$O"
export TMPDIR="$PWD/.lane/tmp-bevel"
mkdir -p "$TMPDIR"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.native_parse "vendors/misumi/gear/bevel" "$O"
cp "$P/gear-bevel.files.json" "$O/gear-bevel.files.json"

#!/bin/bash
set -eu
P=vendors/misumi/gear/rack/parametric
O=$1
mkdir -p "$O"
export TMPDIR="$PWD/.lane/tmp-rack"
mkdir -p "$TMPDIR"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.native_parse "vendors/misumi/gear/rack" "$O"
cp "$P/gear-rack.files.json" "$O/gear-rack.files.json"

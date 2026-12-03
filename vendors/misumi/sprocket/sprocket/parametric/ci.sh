#!/bin/bash
set -eu
P=vendors/misumi/sprocket/sprocket/parametric
mkdir -p .lane "$1"
export TMPDIR="$PWD/.lane"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 "$P/faithfulness.py" "$1/results.json" "$1/faithfulness.json"
cp "$P/sprocket/sprocket.sc" "$1/sprocket.sc.json"
python3 -m runtime.parametric.native_parse vendors/misumi/sprocket/sprocket "$1"

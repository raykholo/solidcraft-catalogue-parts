#!/bin/bash
set -eu
P=vendors/misumi/lb/ball-bushing/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
cp "$P/ball-bushing/ball-bushing.sc" "$O/ball-bushing.sc.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/lb/ball-bushing" "$1"

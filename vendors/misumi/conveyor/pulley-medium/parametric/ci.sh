#!/bin/bash
set -eu
P=vendors/misumi/conveyor/pulley-medium/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
cp "$P/roller/roller.sc" "$O/roller.sc.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/conveyor/pulley-medium" "$1"

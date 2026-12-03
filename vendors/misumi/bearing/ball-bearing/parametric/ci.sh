#!/bin/bash
set -eu
P=vendors/misumi/bearing/ball-bearing/parametric
mkdir -p "$1"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
cp "$P/ball-bearing/ball-bearing.sc" "$1/ball-bearing.sc.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/bearing/ball-bearing" "$1"

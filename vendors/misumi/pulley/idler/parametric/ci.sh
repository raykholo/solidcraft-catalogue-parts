#!/bin/bash
set -eu
P=vendors/misumi/pulley/idler/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
cp "$P/idler/idler.sc" "$O/idler.sc.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/pulley/idler" "$1"

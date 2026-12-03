#!/bin/bash
set -eu
P=vendors/misumi/tube/heat-shrink/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
cp "$P/heat-shrink/heat-shrink.sc" "$O/heat-shrink.sc.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/tube/heat-shrink" "$O"

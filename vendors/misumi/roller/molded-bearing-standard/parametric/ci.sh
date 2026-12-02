#!/bin/bash
set -eu
P="vendors/misumi/roller/molded-bearing-standard/parametric"
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
cp "$P/roller-package.json" "$O/roller-package.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/roller/molded-bearing-standard" "$O"
python3 tools/parametric-verdict "$O/faithfulness.json"

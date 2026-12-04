#!/bin/bash
set -eu
P=vendors/misumi/stage/xy-thin-linear-ball/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/stage" "$O/package-files.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/stage/xy-thin-linear-ball" "$O"

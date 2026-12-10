#!/bin/bash
set -eu
P=vendors/misumi/ls/adjusting-stopper-screw/parametric
mkdir -p "$1"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 "$P/faithfulness.py" "$1/results.json" "$1/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/adjusting-stopper-screw" "$1/package-files.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/ls/adjusting-stopper-screw" "$1"

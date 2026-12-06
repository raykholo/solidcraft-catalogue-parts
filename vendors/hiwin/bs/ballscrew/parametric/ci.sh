#!/bin/bash
set -eu
P=vendors/hiwin/bs/ballscrew/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/fsw-ballscrew" "$O/package-files.json"
# runtime.parametric.native_parse with the rolled build-option adapter.
python3 -m runtime.parametric.native_parse "vendors/hiwin/bs/ballscrew" "$1"

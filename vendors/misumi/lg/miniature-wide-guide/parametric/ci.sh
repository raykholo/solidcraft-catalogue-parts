#!/bin/bash
set -eu
P=vendors/misumi/lg/miniature-wide-guide/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/miniature-guide" "$O/package-files.json"
python3 -m runtime.parametric.links "${P%/parametric}" "$O"
python3 tools/parametric-verdict "$O/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/lg/miniature-wide-guide" "$1"

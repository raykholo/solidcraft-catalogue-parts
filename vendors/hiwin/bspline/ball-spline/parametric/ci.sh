#!/bin/bash
set -eu
P=vendors/hiwin/bspline/ball-spline/parametric
O=$1
mkdir -p "$O" .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
python3 "$P/build.py"
python3 "$P/parity.py"
python3 "$P/run_codes.py" --out "$O"
python3 tools/parametric-verdict "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/ball-spline" "$O/package-files.json"
python3 -m runtime.parametric.native_parse "vendors/hiwin/bspline/ball-spline" "$1"

#!/bin/bash
# Build, insert each resolved row, compare Python and parametric measurements.
set -eu
P=vendors/hiwin/ag/guideway/parametric
O=$1
mkdir -p "$O"
export TMPDIR="$O"
python3 "$P/build.py"
python3 "$P/test_parity.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/ag-guideway" "$O/package-files.json"

python3 -m runtime.parametric.native_parse "vendors/hiwin/ag/guideway" "$O"

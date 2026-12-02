#!/bin/bash
set -eu
P=vendors/misumi/coupling/keyless-bushing/parametric
O=$(realpath -m "$1")
mkdir -p "$O"
export TMPDIR="$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/coupling/keyless-bushing" "$O"
python3 -m runtime.parametric.kit package-files "$P/model" "$O/package-files.json"

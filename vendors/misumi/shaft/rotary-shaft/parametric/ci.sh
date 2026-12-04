#!/bin/bash
set -eu
p=vendors/misumi/shaft/rotary-shaft/parametric
mkdir -p .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
python3 "$p/build.py"
python3 "$p/run_codes.py" --out "$1"
python3 "$p/export.py" "$1/rotary-shaft.package.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/shaft/rotary-shaft" "$1"

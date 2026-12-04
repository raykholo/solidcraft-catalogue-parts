#!/bin/bash
set -eu
mkdir -p .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
P=vendors/misumi/belt/open-end/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/misumi/belt/open-end" "$1"

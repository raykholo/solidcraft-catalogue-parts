#!/bin/bash
set -eu
p=vendors/misumi/shaft/stepped-both-ends/parametric
mkdir -p "$1" .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
python3 "$p/build.py"
python3 "$p/run_codes.py" --out "$1"
python3 "$p/export.py" "$1/stepped-both-ends.package.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/shaft/stepped-both-ends" "$1"

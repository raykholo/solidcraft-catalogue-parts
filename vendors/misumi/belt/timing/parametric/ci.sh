#!/bin/bash
set -eu
mkdir -p .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
P=vendors/misumi/belt/timing/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"

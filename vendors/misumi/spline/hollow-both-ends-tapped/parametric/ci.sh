#!/bin/bash
set -eu
P=$(dirname "$0")
O=$1
mkdir -p "$O"
export TMPDIR="$(cd "$O" && pwd)"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.links "$(dirname "$P")" "$O"
python3 -m runtime.parametric.native_parse "vendors/misumi/spline/hollow-both-ends-tapped" "$1"

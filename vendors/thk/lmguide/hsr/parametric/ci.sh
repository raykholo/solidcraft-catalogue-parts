#!/bin/bash
set -eu
P=vendors/thk/lmguide/hsr/parametric
O=$1
mkdir -p "$O" .lane
export TMPDIR="$PWD/.lane"
export PYTHONDONTWRITEBYTECODE=1
python3 "$P/build.py" --out "$O/packages"
python3 "$P/run_codes.py" "$O" "$O/packages"
python3 -m runtime.parametric.native_parse "vendors/thk/lmguide/hsr" "$1"

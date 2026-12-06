#!/bin/bash
set -eu
P=vendors/spirol/pin/coiled-spring-pin/parametric
O=$(realpath -m "$1")
mkdir -p "$O/tmp"
export TMPDIR="$O/tmp"
export PYTHONDONTWRITEBYTECODE=1
python3 "$P/resolve_checks.py" --out "$O"
python3 "$P/build.py" --out "$O"
python3 "$P/run_codes.py" --out "$O" --package "$O/coiled-spring-pin"
python3 -m runtime.parametric.native_parse "vendors/spirol/pin/coiled-spring-pin" "$1"

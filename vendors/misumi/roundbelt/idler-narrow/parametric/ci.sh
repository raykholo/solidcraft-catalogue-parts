#!/bin/bash
set -eu
P=$(dirname "$0")
mkdir -p "$1"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/misumi/roundbelt/idler-narrow" "$1"

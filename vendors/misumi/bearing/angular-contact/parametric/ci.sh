#!/bin/bash
set -eu
P=vendors/misumi/bearing/angular-contact/parametric
O=$1
mkdir -p "$O"
export TMPDIR="$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.native_parse vendors/misumi/bearing/angular-contact "$O"
python3 -m runtime.parametric.native_parse "vendors/misumi/bearing/angular-contact" "$1"

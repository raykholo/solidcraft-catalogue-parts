#!/bin/sh
set -eu
P=vendors/thk/lmguide/sr/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/thk/lmguide/sr" "$1"

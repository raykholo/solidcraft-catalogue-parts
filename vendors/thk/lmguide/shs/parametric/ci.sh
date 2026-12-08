#!/bin/sh
set -eu
python3 vendors/thk/lmguide/shs/parametric/build.py
python3 vendors/thk/lmguide/shs/parametric/run_codes.py "$1"
python3 -m runtime.parametric.native_parse "vendors/thk/lmguide/shs" "$1"

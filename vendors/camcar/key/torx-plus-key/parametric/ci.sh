#!/bin/bash
set -eu
P=$(dirname "$0")
python3 "$P/build.py"
# Native rebuild and full faithfulness measurements are required before publication.
python3 "$P/run_codes.py" "$1"
python3 tools/parametric-verdict "$1/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/camcar/key/torx-plus-key" "$1"

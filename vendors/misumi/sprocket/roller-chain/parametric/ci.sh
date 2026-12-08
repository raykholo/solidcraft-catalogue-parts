#!/bin/bash
# Called from the repository root with SC_CLI and RHAI_RUN set.
set -eu
P=vendors/misumi/sprocket/roller-chain/parametric
O=$1
mkdir -p "$O"
O=$(cd "$O" && pwd)
mkdir -p "$O/tmp"
export TMPDIR="$O/tmp"
python3 "$P/build.py" --out "$O/packages"
python3 "$P/parity.py" "$O/packages"
python3 "$P/run_codes.py" --packages "$O/packages" --out "$O"
python3 -m runtime.parametric.native_parse vendors/misumi/sprocket/roller-chain "$1" "$O/packages"

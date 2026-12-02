#!/bin/sh
# Run through the build queue --work. All transient output stays in the lane scratch tree.
set -u
O=${1:-.lane/offline}
mkdir -p "$O"
mkdir -p .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
export PYTHONPYCACHEPREFIX="$PWD/.lane/pycache"
P=vendors/misumi/pulley/timing-pulley
status=0
run() {
    label=$1
    shift
    "$@" > "$O/$label.txt" 2>&1
    result=$?
    printf '%s: exit %s\n' "$label" "$result" >> "$O/summary.txt"
    if [ "$result" -ne 0 ]; then status=1; fi
}
: > "$O/summary.txt"
run compile python3 -m compileall -q "$P/src" "$P/parametric" runtime/package_export/misumi_pulley_timing_pulley.py
run catalogue python3 "$P/parametric/test_catalogue.py"
run lint python3 tools/lint
run provenance python3 tools/provenance "$P" --check
run export python3 tools/export-package "$P" --check
run index python3 tools/build-index --check
run runtime python3 tools/test-parametric-runtime
exit "$status"

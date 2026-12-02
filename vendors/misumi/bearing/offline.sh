#!/bin/bash
# Regenerate catalogue-derived artifacts and run offline contracts; no SolidCraft.
set -u
mkdir -p .lane
export TMPDIR="$PWD/.lane"
export PYTHONPYCACHEPREFIX="$PWD/.lane/pycache"
status=0
for p in vendors/misumi/bearing/*/generator.toml; do
    folder=${p%/generator.toml}
    python3 "$folder/parametric/build.py" --package-only || status=1
    python3 -m py_compile "$folder"/src/*.py "$folder"/parametric/*.py || status=1
done
python3 -m py_compile runtime/bearing_housing*.py || status=1
python3 tools/provenance vendors/misumi/bearing/*/ || status=1
python3 tools/export-package || status=1
python3 tools/build-index || status=1
PYTHONWARNINGS=ignore python3 tools/test-parametric-runtime || status=1
python3 tools/lint || status=1
exit "$status"

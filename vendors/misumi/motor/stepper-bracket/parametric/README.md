# Native bracket form

`build.py` writes the catalogue resolver tables and manifest, then builds one native parameter model with a configuration per standalone bracket. `--package-only` writes just the text assets. The dimension parameters drive the same profile, bore and mounting centres as Python. Tapped thread alternatives and clearance-hole cuts are individually suppressed by configuration; no designation is guessed from a release number.

`ci.sh OUTPUT` builds the model, resolves every valid and rejected code, checks both builds with the same spec checker, and emits faithfulness.json, link and native parsing results. `tools/parametric-verdict` judges these without relaxed tolerances. No identical verdict is claimed before execution. Run builds and checks on a worker; the source package intentionally has no untested native model binary.

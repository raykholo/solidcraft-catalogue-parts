# Configuration model and faithfulness

`prepare.py` exports the cited catalogue rows into tables/configs.csv and writes
the v2 manifest and Rhai resolver. `build.py` builds one native configuration
model. Topology variants have distinct feature groups and configuration
suppression columns; numeric catalogue values are named parameters. Variable
lengths and supported shaft options are resolver overrides. Optional roller
bodies and taps have suppression rules, so saved parameter edits rebuild them.

`run_codes.py` uses runtime.parametric.harness for every codes.txt entry, including
refusal messages and a saved configuration switch. Its spec-support object is
reconstructed from the package tables and Rhai result, independently of the
Python parser. `ci.sh` also probes the native parse surface. The unchanged
`tools/parametric-verdict` decides whether geometry, body/face counts and checks
are identical. No passing verdict is asserted before CI produces it.

Appearance details retain the same names and geometry in both forms. Catalogue
source ids and pages remain attached to every exported configuration row.

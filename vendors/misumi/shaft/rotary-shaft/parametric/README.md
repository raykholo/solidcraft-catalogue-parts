# Parametric rotary shafts

`build.py --out OUTPUT` builds `OUTPUT/rotary-shaft/rotary-shaft.sc`: one reusable
native model with five shaft sections, eight grooves, sixteen slots, two taps
and two specified chamfers. Configuration rules suppress absent features.
Thread size alternatives retain literal catalogue designations on older hosts.

`rotary-shaft/generator.toml` declares the ordering template;
`generator.rhai` resolves the ordering code independently from Python, reading
copies of the cited CSVs. It returns the base configuration and parameter
bindings. `fields` preserves the original code for inverse mapping.

`run_codes.py --out OUTPUT --rhai-only` compares valid geometry and bindings,
inverse mappings and rejection messages for every fixture without SolidCraft.
Without that flag, it also builds the Python part, inserts a configuration of
the parametric model and runs the same catalogue checks. The shared measurement
and verdict writers produce `faithfulness.json` for tools/parametric-verdict.
Differences remain failures.

`ci.sh OUTPUT` builds, checks and exports a self-contained generator/2 package
using `runtime.parametric.kit.package_files_json`. The built model and resulting
package are worker artifacts; no successful build or identical verdict is
claimed until CI has produced them. Generator/1 publication through
`tools/export-package` remains subject to its existing Checked-level gate.

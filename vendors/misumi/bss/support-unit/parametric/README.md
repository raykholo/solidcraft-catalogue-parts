# Configured support housing

build.py builds support-unit/support-unit.sc from the table-driven Python
geometry commands. Each catalogue row has an independently suppressed feature
group; there are no free dimensional overrides. This deliberately trades model
size for exact reuse of the Python geometry, including omitted appearance.
The dimension CSV remains the single source of dimensions.

generator.rhai resolves complete ordering codes through the copied table.
Unsupported options receive the same refusal as Python.
Run ci.sh with an output directory, then tools/parametric-verdict on its
faithfulness.json. The shared harness checks every codes.txt entry, reference
geometry, spec measurements, refusal text and cross-family row switches.
The model must be generated on a SolidCraft worker. The table copies and
manifest are generated separately by build.py --metadata-only, allowing offline
runtime checks before the native model is available.
tools/test-parametric-runtime covers configuration selection, source IDs,
package command equivalence and real-Rhai resolution/refusal parity.
The model has not yet been validated by SolidCraft.

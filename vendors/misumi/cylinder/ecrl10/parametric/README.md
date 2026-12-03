# Parametric form

`build.py` writes the exact supported-code table, package manifest and a single parameter-driven model with one configuration per catalogue stroke. It uses the same geometry construction as Python; the body length is an expression. No SolidCraft result or equivalence verdict is claimed.

Run `ci.sh OUTPUT` to build and compare all fixtures using the shared strict verdict harness. Saved-model configuration rebuilds cover stroke 100 -> 50 -> 150 -> 100, including radial hole positions and suppression. Spec-check objects are reconstructed from package table properties independently of the Python parser. SolidCraft execution remains untested.

Sensor configurations cover C0 through C3. Three sensor creation features
are suppressed individually by configuration; saved-model rebuilds also
cover C0 -> C3 -> C0. Sensor positions follow the body length expression.

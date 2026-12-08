# Parametric form

`build.py` writes the exact supported-code table, package manifest and a single parameter-driven model with one configuration per catalogue stroke. It uses the same geometry construction as Python; the body length is an expression. No SolidCraft result or equivalence verdict is claimed.

Run `ci.sh OUTPUT` to build and compare all fixtures using the shared strict verdict harness. Saved-model configuration rebuilds cover stroke 100 -> 50 -> 150 -> 100, including radial hole positions and suppression. Spec-check objects are reconstructed from package table properties independently of the Python parser. SolidCraft execution remains untested.

Sensor configurations cover C0 through C3. Three sensor creation features
are suppressed individually by configuration; saved-model rebuilds also
cover C0 -> C3 -> C0. Sensor positions follow the body length expression.


Configuration scaling: the model stores one configuration per catalogue stroke.
`tables/orders.csv` retains supported order codes and their properties;
`tables/codes.csv` lists the stroke configurations. `tables/values.csv` stores
numeric geometry and suppression values factored by their actual dependencies.
The resolver returns those values as parameter overrides. Dimensionless `off_*`
parameters drive feature suppression rules, including sensors, folded housings,
motor-thread alternatives and stroke-dependent holes. `order_code` preserves
inverse code printing. Motor bodies remain omitted. No catalogue geometry or
supported ordering options changed in this restructuring; native equivalence
and memory use still require a current-release build.

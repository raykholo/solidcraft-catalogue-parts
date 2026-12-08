# Parametric gripper

The envelope, jaws and optional rotary carrier are modelled once and driven by configuration parameters. Interface coordinates and depths are row parameters; different thread/orientation/owner topologies are selected by feature suppression. Every configuration writes every parameter, including defaults for inactive interfaces.

`opening` is restricted to zero (drawn) or one (full printed total travel). It moves the jaws and their interface sketches together. The resolver accepts exactly the catalogue codes and their OPEN presentation options from the generated table. `fields` returns a canonical L5 code and preserves the pose.

`build.py --package-only` regenerates tables and manifest. `ci.sh OUT` builds the native model, checks all codes and poses through the shared runtime, runs the reverse-code round trip and verifies saved opening edits in both directions. The unchanged verdict tool judges the results. No equivalence result is asserted before execution.

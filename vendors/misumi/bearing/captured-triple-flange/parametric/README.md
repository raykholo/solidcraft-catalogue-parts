# Parametric bearing housing package

The shared builder draws each optional feature once, uses named dimensions and
suppresses the alternatives per catalogue configuration. Both forms use the
same geometry definitions. The resolver selects a cited table row, validates
length and pilot position ranges where applicable, and refuses unsupported
sizes and options. `build.py --package-only` exports the v2 manifest, Rhai
resolver and table without invoking SolidCraft. `ci.sh OUT` additionally builds
the model and runs every fixture through the shared spec/faithfulness harness.
No faithfulness result is claimed before that execution.

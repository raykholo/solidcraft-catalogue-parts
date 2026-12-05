# Parametric form

One package contains a single design with key and bit configurations. The
`bit` parameter drives suppression rules for the alternative geometry branches.
Numeric and symbolic geometry use the same command builder, including the
catalogue arm extents. All package table rows remain `needs_review` until the
release checks pass.

On a SolidCraft worker, run `python3 parametric/build.py`. Use
`--tables-only --out <package>` to write only the manifest, resolver and tables.
CI must exercise every code, compare geometry and run the Python spec checks.
No native geometry or faithfulness result is claimed before execution.

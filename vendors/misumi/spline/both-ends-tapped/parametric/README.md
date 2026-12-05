# Native parametric ball spline

`build.py --package-only` refreshes tables and the package manifest without
SolidCraft. `build.py` also creates the native configuration model. The model
uses the same profile construction as Python, with dimension expressions rather
than numeric coordinates. Catalogue rows select straight or round nut features;
NTW drives the second nut and thread choices drive per-designation features.

The independent Rhai resolver reads only the exported catalogue tables. The
shared runtime proof builds every codes.txt code through Python and through
Rhai/configuration insertion, measures both, and runs the unchanged spec check.
It compares rejection messages, descriptions and round trips. Rebuild fixtures
change length and compare against a fresh model. `ci.sh OUT` writes the common
faithfulness result for the unchanged `tools/parametric-verdict`.

No passing geometry, rebuild or faithfulness result is claimed until CI runs.
The envelope omissions are the same as those in the generator manifest.

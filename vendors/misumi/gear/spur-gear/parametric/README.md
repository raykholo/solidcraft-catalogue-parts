# Expression-driven spur gear

`build.py` writes the SolidCraft model, catalogue configuration rows and copied tables. Run `ci.sh OUTDIR` on a SolidCraft worker. The shared harness compares the Python form against configured model insertion and rebuilds, using independent Rhai validation and the generator's spec check. Results are untested; no identical verdict is claimed.

There are 120 tooth sketch extrusions. Suppression rules activate only the selected tooth count and the selected hub, keyway and tap. Module, teeth, pressure, tip/root diameters, width, hub dimensions and bore drive expressions. The Python form uses the identical construction evaluated numerically. Root transition and sampled geometry remain appearance, approximate.

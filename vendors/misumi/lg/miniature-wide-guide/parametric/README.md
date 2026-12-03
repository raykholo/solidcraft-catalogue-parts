# Parametric miniature guide

`miniature-guide/` contains the v2 manifest, Rhai resolver/inverse and catalogue tables. `package.toml.head` is the manifest source; `build.py --package-only` reproduces the manifest and table. `build.py` builds `guide.sc` on SolidCraft.

One model contains a suppressed feature branch per catalogue section, preserving literal thread designations and the short-block two-hole topology on release hosts. Each configuration enables exactly one branch. Rail length is a shared free integer parameter; mounting count and end distances rebuild as expressions. Configuration rules enforce each section's length range. Material and preload codes are numeric ordering metadata parameters with no effect on the geometry.

`ci.sh OUTDIR` builds the model, exercises every codes.txt entry through real Rhai, compares Python and inserted geometry/spec checks, tests a length rebuild, writes faithfulness.json, checks optional link edits and native parsing, then invokes the unchanged parametric verdict. Refusals and inverse ordering round trips use the same grammar as Python. No recorded result is claimed until that worker job runs.

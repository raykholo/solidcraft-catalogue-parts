# Parametric envelope

`bash parametric/ci.sh OUTPUT` (from the repository root, using this generator's
full path) builds and verifies the parametric package on a SolidCraft worker.
All intermediate files live below OUTPUT. The source package directory contains
the manifest and Rhai resolver; `build.py --out OUTPUT` produces the .sc model,
configuration provenance and table copies beside those files under OUTPUT.

One six-vertex revolve is driven by `od`, `tip`, `chamfer` and `length`. Each
size/material pair is a configuration. `rowno` selects the catalogue rules;
`finish_index` preserves the chosen metadata finish for code round trips.
Rules restrict lengths to that material's shaded cells, finish to allowed
material/diameter combinations and envelope parameters to their tabulated
values. All 316 sizes are available as explicit library selections. No
manufacturer ordering code is invented for them.

The Rhai resolver reads copied catalogue tables independently of the Python
parser. It returns configuration, length/finish overrides, identity and cited
outputs. `fields` prints the canonical compact ordering code (or the explicitly
labelled 316 library selector). Invalid codes must produce the Python parser's
message verbatim.

`run_codes.py` checks every codes.txt entry both ways, compares measured geometry
and the shared spec check, metadata and code round trips, and exercises saved
configuration edits in both directions for every duty/unit family. Native
`generator.parse` is swept when the host exposes it; older hosts record that
capability as blocked. An invalid saved length must actually be refused: a host
that accepts it produces a difference, not a relaxed verdict. Results use the
unmodified `tools/parametric-verdict` schema. No identical result is claimed
before the harness runs.

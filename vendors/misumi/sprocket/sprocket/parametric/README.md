# Parametric sprockets

build.py creates sprocket/sprocket.sc using the shared configuration builder.
One design has 35 roller seats and tangent openings; suppression rules retain
only the selected tooth count. Keyway and M4/M5/M6/M8/M10 tap alternatives
also use suppression rules. All dimensions are named parameters, and every
complete ordering combination has a configuration row.

pkgfiles.py regenerates the resolver CSV tables and row provenance from data/.
package.toml.head is the editable manifest header. The structured ordering
template is followed by a raw fallback for explanatory refusals. generator.rhai
accepts only complete published combinations and supplies metadata; its inverse
prints the selected catalogue configuration.

ci.sh builds the model, exercises every valid and rejected codes.txt entry
through Python and the configured inserted model, and converts results to
faithfulness.json for tools/parametric-verdict. It preserves the .sc artifact
and also runs the native parser proof. No unmeasured result is committed.

The offline runtime contract test compares all data-only exported commands with
Python and verifies the structured templates and resolver table copies.
SolidCraft geometry, spec checks, rendered preview and equivalence remain for CI.

# Parametric ball bushing

The model is built once by build.py; rows.py reads every catalogue row in ../data/dimensions.csv. Each row selects a grooved straight revolve, round flange revolve, or plain revolve joined to a square or compact flange. The parameter `double` selects single/double retainer metadata; the case geometry stays identical, as printed in the catalogue.

ball-bushing/generator.rhai resolves E-LBB[shape]bore[L] into a configuration and the retainer selector. Dimensions come from exported CSV tables only. pkgfiles.py exports the manifest, dimensional table and per-code metadata from the same Python data/parser used by the reference form. The fields function prints the ordering code back.

ci.sh builds the model and exported tables, runs every valid/rejected code through Python and Rhai, inserts configured parts, measures both forms, calls the row spec check on both and writes the shared faithfulness verdict, then sends every codes.txt line through the native package parser (recorded as blocked on a SolidCraft without it). It also tests changing the retainer selector on a built part. A verdict difference remains a difference; no tolerance or verdict tool has been loosened.

The native .sc model, preview and measured faithfulness results must be produced on a SolidCraft worker or CI. None is claimed to have passed yet. The compiled .sc is a build output, not a hand-written stand-in. Offline preparation is available through prepare.py; it exports tables and the manifest without running SolidCraft.

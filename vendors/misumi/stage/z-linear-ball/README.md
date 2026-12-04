# MISUMI Economy ZSG manual positioning stages

Catalogue geometry at neutral travel. Dimensions are rows of `data/dimensions.csv`; all table mounting holes are rows of `data/table-holes.csv`. Every row cites the supplied manufacturer page. `data/appearance.csv` contains only explicitly approximate choices and inactive modelling tools.

The table includes all drawn threaded mounting groups and the central thread or locating hole. Horizontal stages include the back locating hole. The base has all four mounting holes and the specified counterbores. Z stages include the upright support and foot. The guide and feed internals are not inferred.

Ordering accepts the standard codes and the single alterations in `data/alterations.csv`. Undocumented suffixes, combinations, sizes and leading-zero size spellings receive an explicit refusal. Alterations change the approximate feed/clamp presentation; they do not change the catalogue mounting interfaces. `MN` removes the feed presentation. Standalone micrometer heads are excluded because their dimension pages are absent from the supplied volume.

The spec check measures each body datum, every mounting pitch and diameter, all thread positions/designations/depths, locating-hole depths and counterbore depths. Approximate plate splits, support webs, foot thickness, edge offsets, feed shapes and altered envelopes are never dimension-checked. Published default projection dimensions are checked only for standard codes.

Source interpretation: ZSG40 has M3 depth 4 in the mounting-hole detail and depth 5 in the overview; the dedicated interface detail is used. The supplied pages do not include a ZSG alteration table, so all ZSG suffixes are rejected. Z base holes use the published row offsets; the ZSG25 edge offset is unlabelled and remains approximate.

The parametric form uses the same expression-driven geometry with literal thread alternatives suppressed by catalogue configuration. Its resolver and table reconstruction are independent of the Python parser. CI must supply the current-release checks, rendered preview and strict Python/parametric faithfulness verdict before any Checked claim or publication.

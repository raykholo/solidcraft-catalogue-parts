# Parametric timing belts

`bash parametric/ci.sh OUTDIR` builds timing-belt/timing-belt.sc, its
configuration table and the cited resolver tables, then runs the standard
faithfulness harness. Every catalogue length/width combination is a configuration;
all four section dimensions are expressions. Tooth count and repeat count are parameters. Five grouped sector alternatives
and only the catalogue remainder variants replace the per-count rings. Each
solid circular pattern has at most 500 instances; sector cuts retain the original
root chords and tooth vertices.
Ordering codes resolve through the field template and Rhai table lookup.

The harness sweeps every configuration, checks refusals and round trips, measures
Python and inserted geometry, invokes the complete section checker on both, and
switches S2M to L on a saved design. No differences are waived. No build or
faithfulness result is claimed yet. The exhaustive topology and row cross product
can be expensive and must be evaluated on a worker before publication.

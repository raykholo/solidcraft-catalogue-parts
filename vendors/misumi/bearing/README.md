# MISUMI Economy bearings with housings

Twelve generator folders cover the requested flange and T-shaped families from
the Thailand FA Economy series Products Catalog 2025, printed 09-040 to 09-080.
Only the supplied manufacturer's page text and drawings were consulted.

| Generator | HTML pages | Coverage |
|---|---|---|
| compact-flange | 813 | Compact flange, retained and non-retained |
| standard-flange | 814–817 | Single bearing, round/square/compact, retained and non-retained |
| guided-flange | 818–819 | Single bearing, retained, three flange shapes |
| double-bearing-flange | 820–825 | Short and long guide flange, retention variants |
| pilot-flange | 826–829 | Selectable length and pilot position, retention variants |
| configurable-pilot-flange | 830 | Integer length/position ranges, omitted position default |
| combined-bearing-flange | 831–832 | Needle/thrust bearing envelope, standard and guided compact flange |
| t-shape | 833–837, 852 | Single/double, retained/non-retained, datum/key groove and captured |
| captured-double-flange | 844–847 | Radial short and deep-groove long/pilot flange |
| captured-triple-flange | 848–851 | Radial pair plus deep-groove bearing, long/pilot flange |
| lightweight-flange | 853 | Retained/non-retained/embedded lightweight flange |
| lightweight-t-shape | 853 | Lightweight T profile |

Pages 811–812 are overview pages. Rectangular blocks, L-shapes and front mounts
on pages 838–843 are outside the requested flange/T scope.

The shared runtime reads each folder's tables. It contains feature definitions,
not product dimensions or valid-size lists. Both forms use the same definitions;
the parametric form draws alternatives once and suppresses them by row. The
runtime contract tests exercise row coverage, feature selection and configurable
bounds. Actual SolidCraft measurements and the unchanged faithfulness verdict
remain required before any Checked claim or index/package publication.

`offline.sh` regenerates the v2 package sources and provenance, then invokes the
repository exporters, index builder, runtime contracts and lint. The existing
v1 exporter and index builder retain their Checked gates; unverified families
must not be published merely to make an artifact-generation command succeed.

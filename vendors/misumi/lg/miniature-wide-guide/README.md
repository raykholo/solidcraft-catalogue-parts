# MISUMI Economy miniature linear guides

Catalogue set codes only: E-GMLG / E-SMLG (narrow) or E-GMLGW / E-SMLGW (wide), nominal size, block style, and integer rail length. S denotes short, H long; absence denotes standard. The wide range has no short block.

The supplied miniature pages sell sets with one block, not separate block or rail codes. Pages 410–411 describe E-ELGH medium-load products outside this family. Separate miniature components are rejected rather than inventing order codes.

ZF, Z1 and Z2 preload alterations change metadata only. MC, B2–B4 and ES/EB alterations are explicitly refused pending dimensioned implementation. Too-short rails remain valid catalogue products; the block may project beyond the rail.

All dimensions are transcribed from the supplied manufacturer drawings. Rail holes use the published hole-count interval thresholds and centred end distance. The channel and end caps are appearance approximations. Internal balls, seals, grease ports, chamfers and surface treatments are not modelled. No load or accuracy guarantee is made.

The spec check measures WR, HR, rail length, hole diameters, counterbore floors, pitch, end distances, WB, W, L1, L2, H, H1, N, thread designation/depth/count/positions, B, B1 and C. L2 is a published overall envelope; undimensioned cap splits, profile and channel shape remain appearance only. Size/style and permitted lengths select the cited row; the mounting-count intervals encode the published hole-count table.

The `parametric/miniature-guide/` package contains a manifest, Rhai ordering resolver/inverse and the same dimension table. `parametric/build.py` creates one model with configuration-controlled section branches and a free rail length. `parametric/ci.sh OUTDIR` compares every code, refusal and length rebuild with the Python form using the unchanged verdict tool. Both families have additive data-package export descriptions in `runtime/package_export/`; offline contracts compare their expanded commands exactly with the Python generator.

Validation remains pending on a SolidCraft worker. Publication is blocked until every code passes tools/check. `tools/provenance`, `tools/export-package` and `tools/build-index` own the generated artifacts; the latter two correctly refuse generators below Checked. See LANE-TESTS.md for queued commands and pending checks.

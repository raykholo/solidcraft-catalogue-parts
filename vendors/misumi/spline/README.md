# MISUMI Economy ball splines

Ten generators cover the solid and hollow straight/round flange catalogue
families on pages 495–510, with 124 size/type rows. Page 495 combines plain solid
nuts, pages 496–507 cover machined solid ends, and pages 508–510 cover hollow
shafts. Pages 511–513 concern oil-free bushings and do not add spline sizes.

| Generator | Shaft/end family | Types |
|---|---|---|
| ball-spline | Solid, plain | E-BSSS/M |
| both-ends-tapped | Solid, both ends tapped | E-BSHS/M |
| one-end-tapped | Solid, one end tapped | E-BSFS/M |
| both-ends-stepped | Solid, both ends stepped | E-BSJS/M |
| one-end-stepped | Solid, one end stepped | E-BSDS/M |
| stepped-threaded-tapped | Solid, double step/thread and opposite tap | E-BSBS/M |
| stepped-threaded | Solid, double step/thread | E-BSKS/M |
| hollow-ball-spline | Hollow, plain | E-BKSS/M |
| hollow-both-ends-tapped | Hollow, both ends tapped | E-BKHS/M |
| hollow-one-end-tapped | Hollow, one end tapped | E-BKFS/M |

Each folder owns its tables, citations, ordering declarations, code fixtures,
icon, checks and parametric entry points. Shared source implements the envelope
construction, independent Rhai resolver, native configuration model and proof.
There is no shared runtime change or change to another generator's geometry.

All catalogue selections for the end families are represented in the parser
and fixture corpus. SC, FC, PKC, QKC, TA, TB and MC are additional machining
alterations outside this envelope scope and are explicitly rejected. NTW and
NKR are supported. A zero in a dimension column denotes an absent feature, not
a measured zero-sized hole or flange. Fields with no selection in a family
are empty. Load ratings and toleranced manufacturing surfaces are not modelled.

The published B restriction also refers to coarse pitch and incomplete-thread
length. No numeric pitch table is supplied on these pages. The generator uses
the host's coarse thread designation and draws its nominal B extent, with no
runout geometry. Its resolver validates the printed B range, M <= P and
F >= B + 2; pitch-dependent minimum effective engagement is not certified.

`python3 -m vendors.misumi.spline.refresh` regenerates parametric metadata and
provenance and invokes the existing package/index exporters. Those exporters
refuse publication until real SolidCraft checks give each family Checked status.
The export descriptions and offline command-equivalence contracts are present;
no publication gate or faithfulness threshold has been relaxed.

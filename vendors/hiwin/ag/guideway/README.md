# HIWIN AG angle linear guideway

`hiwin.ag.guideway` builds one crossing block between perpendicular X/Y rails,
from HIWIN Linear Guideways G99TE24-2410 (2024), section 2-12, printed pages
202-210. All five dimension rows are covered: AG20H, AG25C, AG25H, AG30C,
and AG30H. AG20C is not in the dimension table and is rejected.

Examples: `AG25C1R220/T280ZAPI`, `AG30H1T600/T760Z0PI`.
The independent rail mount letters select counterbored R or bottom-tapped T
holes, using the HG rail dimensions explicitly referenced by the AG chapter.
Preload Z0/ZA/ZB, precision P and matched-rail count I/II/III/IV are recorded
in the part number. Block-only and rail-only codes are not interchangeable AG
products. Special E parts, accessories and multi-block axis layouts are
explicitly rejected with messages. Only the standard Es end distance is
supported; both lengths must be within 100..1200 mm and satisfy the printed
pitch/end-distance equation. The 1200 mm maximum takes precedence over the
contradictory longer entries in the chapter's standard-length list.

Coordinates: X rail along X at z=0; Y rail along Y inverted at z=H-HR.
Both rails are centred at the origin. The steel block occupies H1..H-H1 with
orthogonal channels. Mounting threads lie on the exposed perpendicular side
faces: C blocks have two per face; H blocks five per face. The opposite face
layout is rotated and inverted. The check measures each rail's full bounds,
hole count/positions, counterbore depth, thread designation/depth and the
block's envelope and mounting threads against cited CSV rows.

Not guaranteed: the unlabelled detailed casting outline and raceway profiles
are replaced by a square L1 envelope with rectangular channels (appearance,
approximate). End caps/seals to the overall L dimension, lubrication hardware,
rail screws, grooves and chamfers are omitted. Nominal geometry does not model
preload, accuracy tolerances or material finishes. No vendor CAD, images or
logos were used. Every catalogue dimension is a cited CSV cell.

The parametric form uses the same topology with independent rail lengths and
configuration rows for every size/type/mount combination. See `parametric/`.
Release spec results, preview and parametric faithfulness are pending the
maintainer's run. The generator is not claimed Checked until those results
exist. Package/index publishing must obey that guarantee gate.

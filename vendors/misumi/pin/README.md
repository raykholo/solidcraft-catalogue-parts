# MISUMI Economy pivot pins and cantilever shafts

Catalogue: manufacturer's FA Economy series Products Catalog 2025, Thailand. The supplied page images, not flattened text, establish merged table cells and drawing datums. Each generator cites its HTML page, image URL and printed page. The overview pages 864–867 and retaining-ring accessory listing on 883 supply no additional pin or shaft ordering dimensions.

| Printed page | Generator folders | Scope |
|---|---|---|
| 10-005 | pivot-pin | Fixed-length C-HCDG and C-CDG |
| 10-006 | straight-cotter-pin | Straight cotter pins |
| 10-007 | shouldered-ring-pin | Shouldered retaining-ring pins |
| 10-008 | straight-ring-pin | Straight retaining-ring pins |
| 10-009 | shouldered-cotter-pin | Shouldered cotter pins |
| 10-010 | lock-nut-pin | Two-flat head, standard nut or U-nut |
| 10-011 | socket-lock-nut-pin | Socket head, standard nut or U-nut |
| 10-012 | socket-tapped-pin | Socket head, tapped end |
| 10-013 | tapped-pin | Two-flat head, tapped end |
| 10-014 | low-head-lock-nut-pin | Low socket head, lock nut |
| 10-015–016 | tolerance-ring-pin, tolerance-lock-nut-pin, tolerance-tapped-pin, tolerance-set-screw-pin | Six diameter-tolerance choices, four drawn shapes |
| 10-017 | standard-ring-shaft, hex-ring-shaft | Standard or hex head, fixed/configurable mounting thread length |
| 10-018 | standard-tapped-shaft | Standard, tapped end, fixed/configurable mounting thread length |
| 10-019 | screw-tapped-shaft, screw-ring-shaft | Screw mount, tapped end or retaining-ring groove |

All materials, finishes, hardness types and published availability exclusions are represented in the tables. Release fixtures sample at most 60 valid codes per generator; offline tests cover every catalogue row.

For screw-tapped shafts, page 10-019 (HTML page 882, S1) defines t = Y + F - 2×MA and requires t to meet the table minimum. D20 with Y17/F25 and MA10 or MA12 fails this rule; the fixtures use Y20 and Y24 respectively (t = 25 mm). Unsupported codes are rejected with messages. The cotter-pin L datum is a hole tangent, not its center; the printed L1 offset establishes the total length. Reference relief and undocumented accessory geometry are omitted (appearance, approximate).

common.py holds only ordering logic and geometry recipes. Dimensions and limits reside in each family's data/configurations.csv. check_common.py checks measured shaft and groove diameters, lengths, groove edges, wrench and socket flats, cotter hole axes and thread designations/depths. The fixed-length generator retains its independent profile-volume check.

parametric_common.py consumes the same recipes as Python. Each family's parametric/model/ contains its field template, resolver and copied tables; build.py produces the native .sc model. The shared runtime tests exercise all table rows and refusals, compare v1-export commands with Python, and capture the configuration builder without executing SolidCraft. CI discovers each parametric/ci.sh automatically and runs the existing faithfulness verdict.

The v1 export adapters are in runtime/package_export/misumi_pin*.py. The existing export and index tools require Checked evidence. They must regenerate published artifacts after tools/check supplies actual results; no checks, preview or guarantee level is fabricated. Run tools/check-pin-offline through the build queue for geometry-free validation and provenance regeneration.

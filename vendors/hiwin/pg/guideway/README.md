# HIWIN PG positioning guideway

Uses HIWIN Linear Guideways G99TE24-2410 (2024), section 2-14, printed pp.216-232. Covers all 58 tabulated block variants: PGHH20-55 CA/HA; PGHW20-55 CA/HA/CB/HB/CC/HC; PGHL25-55 CA/HA.

Assembly example: `PGHH20CA1/2R1000ZAHI/II+S+01110`. The counts are sensor blocks / total blocks, then magnetic-strip rails / total rails. One rail is modelled. Standard sensor cable selections are metadata. Unsupported special parts, external sensors, bottom-mounted rails, dust/lubrication accessories, translators and displays produce rejection messages. Only standard end-distance lengths are accepted.

The rail and steel block dimensions and mounting holes come from the tables. The first selected sensor blocks have separate read-head bodies with the published W1 x L2 plan envelope, present in both Python and parametric forms. Read-head height, profile, channel and placement are appearance, approximate; their dimensions are not checked. Magnetic tape is appearance only. End-cap split, non-sensor cap envelopes, raceways, flange outlines, fittings, finishes and block spacing are also approximate.

PDF drawing review and runtime/geometry verification remain pending on the pushed draft. No Checked or identical verdict is claimed; the dispatcher supplies previews and SolidCraft specification results. See LANE-TESTS.md.

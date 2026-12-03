# MISUMI Economy lead screws and flanged nuts

Clean-room generator from the Thailand FA Economy series Products Catalog
2025. No vendor CAD, photos or logos are included. The generator remains below
Checked until the current SolidCraft release has built and checked every code.

## Ordering codes

Straight C-MTSR/L and C-MTSTR/L shafts cover every catalogue diameter 8–25.
Machined-end A/W/K/C/X types cover the sizes offered in their tables. V/B/D
keyway types include the catalogue's key width/depth, C length, J end gap and
open-ended J0 variant. D types accept B0 or the printed bearing-thread range.
Support-unit-end C-MTWK, C-MTWLK, C-MTSWK and C-MTSWLK cover D12–25, including
support-side retaining grooves and the D20–25 shoulder collar.

Examples:

- `C-MTSR12-400`
- `C-MTSRW10-300-F20-V7-S20-Q7`
- `C-MTSRD16-400-T20-Q12-S20-E8-C10-J5-B10`
- `C-MTWK12-300-S50`
- `C-MTSFRC12` and `C-MTSPNRC14`

Nuts include standard F/N/G/C round, two-hole double-flat, four-hole double-flat
and square flanges, and compact PF/PN round and double-flat flanges, in both
thread hands and every offered size. Unavailable shape/size combinations and
unsupported optional alterations produce explicit rejection messages.

## Geometry and sources

The axis is X and the overall left end is zero. Shaft overall length includes
all machined ends. Nut L1 includes flange thickness. Four-hole double-flat
flanges use the printed 30-degree offsets on the PCD. Every catalogue number
is stored in a cited data row; see `sources.toml` and generated provenance.

`parametric/` supplies one editable model, independent Rhai code resolution,
and the same dimensional checker as the Python form. The package export is
implemented in `runtime/package_export/misumi_ls_lead_screw.py` and retains the
repository's Checked gate. Package and index publication require real checks.

## Not guaranteed

Thread form (appearance, approximate) is represented by nominal cylindrical
shaft envelopes and nominal nut bores. Helical lead-screw and bearing-nut
threads, including the B/A thread extents, are not drawn; the ordering ranges
are validated. Chamfers, shoulder reliefs and keyway bottom corner radii
(appearance, approximate) are omitted. Nominal keyway widths and depths are
modelled; machining tolerances and roughness are not simulated. Neither pitch
accuracy nor mechanical performance is guaranteed. Optional alterations such
as end tapping, NAR, RC, flats and extra keyways are rejected.

See the root LANE-TESTS.md for checks run and the checks still required by CI.

# STANLEY Engineered Fastening (Camcar) inch shoulder-screws

Generator `camcar.socket.shoulder-screw`, version 0.1.0. Python geometry and the
parameter-driven form are implemented; release execution checks are pending.
No Checked or Reviewed guarantee level is claimed until those checks pass.

## Ordering

Compact syntax: `CS:size:series:length:drive:material[:ZINC]`.
For example `CS:1/4:UNC:3/4:HEX:ALLOY`. `N0`, `N1`, ..., `N10` denote numbered screw sizes;
`1` denotes one inch, so number 1 and one inch never collide. Fractional sizes
use their printed form (`1/4`, `1-1/4`). Lengths accept fractions, mixed fractions
or decimal inches. `series` is `UNC` or `UNF`; `drive` is `HEX` or `IP` (the
catalogue drive name is TORX PLUS); `material` is `ALLOY` or `SS`.

The catalogue's designation format is also accepted, including
`1/4 x 0.75 Hex Socket Head Shoulder Screw, Alloy Steel`.
Replace `Hex` with `TORX PLUS Drive` for that drive. An explicit TPI suffix on
the nominal size selects a published coarse or fine thread; omitted TPI defaults
to coarse. Decimal size equivalents are accepted. Stainless designations use
`Stainless Steel` or `302 Stainless Steel`. The p.15 example with `Alloy Steel
Zinc Plated` is supported for cap screws. Unsupported sizes, drives, thread
series, materials, finish combinations and nonstandard lengths raise messages.

`codes.txt` covers each dimensioned size, supported drive, published thread
series and material combination, grip-table transitions on standard lengths,
boundaries and rejections. Catalogue designations containing spaces are tested
by `parametric/run_codes.py` in addition to the compact fixtures, because the
repository fixture format treats spaces as options and `#` as a comment.

## Sources and dimensions

The sole source is the manufacturer's Camcar Socket Screws Technical Manual,
Rev 2024, cited in `sources.toml`. PDF page N equals printed page N on pp.12-22.
Every data row includes source, printed page/table and published status. All CSV
dimensions are inches; code converts to millimetres using exact 25.4 mm/in.
Numbered sizes have an internal `N` prefix; printed nominal values are unchanged.

Head and body/shoulder diameters and head height use the printed maxima.
Hex geometry uses the nominal fraction when printed, retaining the rounded
catalogue decimal as reference data. Engagement uses the printed minimum.
The TORX PLUS reference recess dimension sets the approximate outline envelope.
Threads are native cosmetic external threads with catalogue designations and
axial extents, not modelled helices. Class 3A rows come from Table I-1 and
Class 2A for the two largest cap screws from Table I-2, both p.12.

The tip is at Z=0. The head bearing plane is at L for cap screws and E+L for
shoulder screws. A shoulder screw's nominal length excludes its thread portion.
The shoulder model uses the printed thread-neck diameter maximum G and width
maximum W; its cosmetic full-form thread extends from the tip to E-W. The
optional underhead neck is omitted.

## Verification

`src/check.py` measures closed-body count, overall length, head and shank
cylinders, diameter limits, head-bearing plane and height, socket floor and
six hex walls, thread designation and axial extent, material and metadata.
Shoulder checks also inspect neck diameter and its axial boundaries. Only
applicable rows are checked for a configured part. Unused limit columns,
optional fillets, thread profile tolerances and mechanical data are reference
information and are not represented as successful geometry checks.

Run `tools/check vendors/camcar/socket/shoulder-screw` on the current release, then
`tools/preview` and `tools/provenance`. Run
`bash vendors/camcar/socket/shoulder-screw/parametric/ci.sh OUTPUT` followed by
`tools/parametric-verdict OUTPUT/faithfulness.json` for Python/parametric parity.
Execution results, rendered previews and generated metadata are pending; see
`LANE-TESTS.md`.

## Not guaranteed

- TORX PLUS lobe outline (appearance, approximate): the catalogue does not
  specify the lobe curve. This is a six-lobe polygonal illustration, not a
  guaranteed drive fit. Its outline is never dimension-checked.
- Head and point chamfer widths (appearance, approximate); knurling, surface
  colour and plating thickness are not guaranteed.
- Helical thread profile, root radii, runout transition and optional underhead
  neck and fillets are omitted. The smooth cylindrical thread blank is not
  a fit gauge. No strength, torque or tolerance simulation is claimed.
- Catalogue fillet envelopes and other unused limit columns remain reference
  data. Neither geometry checks nor parametric parity establish manufacturing
  compliance for those details.

## Shoulder-screw rules

All six Table I-13 sizes are present, each with both dimensioned drives.
Only alloy steel and coarse threads are published for this family (p.22
notes 11 and 14). Length increments are 1/8 from 1/4 to 3/4, 1/4 from 3/4 to
5, and 1/2 above 5; the catalogue specifies no upper limit for the last band.
The parametric resolver supplies length as an override of the same model.

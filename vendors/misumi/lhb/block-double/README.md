# misumi.lhb.block-double: double bearings, bottom mounting, without retaining ring (E-LBGBW)

Ordering code in (`E-LBGBW6200ZZ-30-30`), native SolidCraft assembly out: the housing as dimensioned (bearing seat, lower bore, mounting holes), two bearing envelopes. The bearing body reuses `misumi.bearing.ball-bearing`. The logic is shared in `runtime/bearing_housing.py`.

## Ordering code

```
E-LBGBW[B|A|SA|S]<bearing>ZZ-<T>-<h>[-KKC|-KCC][-NA]
```

Bearings: 624, 625, 608, 6900, 6200, 6001, 6002, 6903, 6003, 6904, 6005, 6006, 6206, 623, 605, 606, 626, 628, 6000, 6901, 6201, 6203, 6004, 6204, 6205, 6902, 6202. Selections per bearing: `data/sizes.csv`. Refused with a message: any unlisted bearing, a selection not offered, any other suffix.

## Not guaranteed

- Bearing internals (balls, cage, raceways, shields) are omitted (appearance, approximate): each bearing is the nominal d x D x B envelope
- The height selections h and width selections T of a size are read from merged cells where the size's own row prints none
- Mounting holes are placed G from each end face (reading of the labels G / 4-M; not dimension-checked)
- The bearings sit flush with the end faces (the note on 0.1 to 0.2 mm protrusion is not modelled)
- Tapped hole depth 1.5 x M (reading of the label M x 1.5) is not dimension-checked
- Alterations: KKC / KCC are 45 degree chamfers on the two top side edges; the position of loose parts with NA is appearance
- Tolerances (D H7, h +-0.02, B), bearing accuracy class, surface finish colours, loads and masses are not modelled

## Run

```
tools/gen E-LBGBW6200ZZ-30-30
tools/check vendors/misumi/lhb/block-double
tools/preview vendors/misumi/lhb/block-double
tools/provenance vendors/misumi/lhb/block-double
```

See `PROVENANCE.md` (generated) and `sources.toml` (S1: catalogue page 840).

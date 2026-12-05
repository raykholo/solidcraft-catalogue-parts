# misumi.lhb.block-single: single bearing, rectangular block, bottom mounting, with retaining ring (E-LBGBK)

Ordering code in (`E-LBGBK6000ZZ-30`), native SolidCraft assembly out: the housing as dimensioned (bearing seat, lower bore, mounting holes), a bearing envelope and a retaining ring. The bearing body reuses `misumi.bearing.ball-bearing`. The logic is shared in `runtime/bearing_housing.py`.

## Ordering code

```
E-LBGBK[B|A|SA|S]<bearing>ZZ-<h>[-KKC|-KCC][-NA]
```

Bearings: 623, 624, 605, 625, 606, 626, 608, 628, 6900, 6000, 6200, 6901, 6001, 6201, 6002, 6903, 6003, 6203, 6904, 6004, 6204, 6005, 6205, 6006, 6206, 6902, 6202. Selections per bearing: `data/sizes.csv`. Refused with a message: any unlisted bearing, a selection not offered, any other suffix.

## Not guaranteed

- Bearing internals (balls, cage, raceways, shields) are omitted (appearance, approximate): each bearing is the nominal d x D x B envelope
- Retaining ring (thickness, groove, opening), its groove in the housing and the front land are not printed (appearance, approximate); the bearing has an approximate axial clearance behind the ring
- Ring thickness, groove depth and axial clearance are appearance, approximate
- Tapped hole depth 1.5 x M (reading of the label M x 1.5) is not dimension-checked
- Alterations: KKC / KCC are 45 degree chamfers on the two top side edges; the position of loose parts with NA is appearance
- Tolerances (D H7, h +-0.02, B), bearing accuracy class, surface finish colours, loads and masses are not modelled

## Run

```
tools/gen E-LBGBK6000ZZ-30
tools/check vendors/misumi/lhb/block-single
tools/preview vendors/misumi/lhb/block-single
tools/provenance vendors/misumi/lhb/block-single
```

See `PROVENANCE.md` (generated) and `sources.toml` (S1: catalogue page 839).

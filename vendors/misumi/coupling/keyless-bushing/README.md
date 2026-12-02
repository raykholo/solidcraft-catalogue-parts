# MISUMI Economy keyless-bushing

Catalogue pages 621, 622, 623 (printed 06-034, 06-035, 06-036). Only the supplied MISUMI catalogue text and drawings were consulted. No vendor CAD, photos or logos are included.

All table sizes and unordered bore pairs (d1 <= d2) are enumerated in `codes.txt`. Decimal bore lists are kept distinct for clamp and set-screw series. Unsupported selections and keyway alterations produce messages. `data/sizes.csv` stores published geometry; bore-dependent slit clamp offsets are in `data/clamps.csv`. `src/check.py` measures the configured part against each selected source row.

The model contains separate hubs/spacers, clamp or set-screw holes, and flexure slots as appropriate. Disc LF, LP and d3 are modelled when printed. Keyless bushings include the flange, inner and outer sleeves, published engagement lengths and supplied screw count and nominal shank dimensions. Unprinted internal radial profiles remain approximate.

## Not guaranteed

- Unprinted hub lengths for Oldham/jaw and single-disc set-screw types; spacer outlines, disc pack details, taper radii, flexure cuts, slit widths, seats, chamfers and hardware head shapes (appearance, approximate)
- Keyless bushing screw circle, screw head diameter, sockets and internal taper geometry (appearance, approximate); nominal supplied screw shanks and published screw count/length are represented
- Jaw clamp assignment where the table gives two M alternatives without a bore mapping (appearance, approximate); first printed alternative is rendered
- Bore tolerances, torque, speed, mass, stiffness, temperature and misalignment ratings are not simulated; nominal geometry only
- Keyway alterations LK/RK are refused with an explicit unsupported-option message

Page 617 lists two M alternatives for some jaw clamp sizes without an explicit bore mapping. Both alternatives are preserved in the source table. The rendered assignment uses the first and is appearance only. Printed performance ratings are not guarantees of the model.

## Validation

`parametric/ci.sh OUTDIR` builds one parameter-driven family model, resolves catalogue codes through Rhai, compares measured Python/parametric geometry with the unchanged spec checker, and writes the common faithfulness verdict input. No equality or Checked status is claimed before SolidCraft executes. See `LANE-TESTS.md`.

The common body-length column L aliases L3; on straight types L3 aliases the printed L1 and D1 aliases D. These are derived aliases, not additional printed dimensions.

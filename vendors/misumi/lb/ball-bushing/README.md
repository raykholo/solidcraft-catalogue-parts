# MISUMI Economy non-circulating ball bushings

`misumi.lb.ball-bushing` covers every size and both retainer options printed on catalogue pages 482-483 (04-097/04-098). It is distinct from `misumi.lb.linear-bushing`: these balls do not circulate, the available stroke is limited, and the ordering codes have no UU suffix or selectable plating.

| Family | Ordering type | Nominal bores (mm) |
| --- | --- | --- |
| Straight | E-LBB | 5, 6, 8, 10, 12, 13, 16, 20, 25, 30, 35, 40, 45, 50 |
| Round flanged | E-LBBF | 6, 8, 10, 12, 13, 16, 20, 25, 30, 35, 40, 45, 50 |
| Square flanged | E-LBBK | same as round |
| Compact flanged | E-LBBH | same as round |

Append the bore to the type; omit the suffix for single, append `L` for double. Catalogue examples are `E-LBB10`, `E-LBBF12`, `E-LBBK16`, `E-LBBH12`. Every valid combination is in codes.txt (106 codes), together with rejected sizes and unsupported options. Invalid codes raise CodeError with a message.

The case length L is identical for single and double. The retainer length (ell / ell1), ball-row count and maximum stroke change with the suffix and are recorded in metadata. No retainer or balls are drawn. This is a case envelope with a nominal cylindrical bore, not an operating bearing simulation. All cases are equivalent to SUJ2, 58HRC~, electroless nickel plated.

Every dimensional input is in data/dimensions.csv, with source and page. Sources are the supplied manufacturer page images, not the promotional page 395. The compact flange width includes the printed exceptions: D+8 at 35 and 50, D+10 at 40, D+11 at 45. Small compact flanges have two mounting holes, sizes 16 and above have four.

Not guaranteed: balls, ball tracks, retainer and seals (appearance, approximate), not drawn; actual fit within tolerances (nominal geometry only); chamfers and edge breaks (not drawn); square corner clipping, compact circular ends, groove centring and counterbore face interpretation (appearance, approximate). Load ratings, eccentricity and perpendicularity are not simulated or certified by this model. Retainer length, ball count and stroke are metadata only and are never dimension-checked.

The Python spec check measures the case, bore, grooves, flanges and mounting holes for every code, covering every cited row and both options. The parametric build uses the same catalogue CSV and the established linear-bushing feature construction. See parametric/README.md for validation status.

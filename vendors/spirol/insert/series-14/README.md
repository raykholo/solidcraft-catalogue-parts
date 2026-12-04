# SPIROL Series 14

Every listed metric and Unified thread and short/long length is in data/sizes.csv.
Ordering codes use the printed inch length tokens, including for metric threads.
Series 14 M5 is metric-only; its codes use the printed metric lengths 6.73S and 11.13L.
UK printed pages map to PDF pages by adding two. The UK guide prints both inch
and metric conversion columns; the model uses its printed metric conversions.

Named parameters hole_d, hole_depth, hole_end_d and hole_taper describe the host
hole without adding a second solid. Depth is L plus two thread pitches (p.5).
Boss diameter outputs are optimum guidance (2A–3A), not a minimum wall guarantee.
The insert axis is X; the bearing end is X=0. Band positions and groove geometry
are approximate because the catalogue gives no numeric axial band dimensions.

Draft: SolidCraft checks, preview, and parametric verdict await CI. No Checked claim.

## Metric-only M5 ordering lengths

Both guides, printed p.10 (PDF p.12), state `INS (Series #)/Thread Size /
Length, Material, Finish` and illustrate the long suffix with `.312L`.
The M5 short/long rows print dashes for inch L and **6.73 / 11.13** for
metric L. The ordering instruction does not restrict Length to inch units.
Consequently M5 uses `INS14/M5/6.73SEK` and `INS14/M5/11.13LEK` (brass,
plain), taking the values directly from the metric L column and the S/L
family names. `.265S` and `.438L` are not printed M5 ordering lengths and
are rejected. This does not equate M5 with the adjacent Unified sizes.

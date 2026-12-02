# MISUMI Economy molded-bearing-screw

Catalogue: Thailand FA Economy Series Products Catalog 2025, p.978 (11-095), p.979 (11-096). All 269 supported ordering combinations are explicit, cited CSV rows. The parser rejects unsupported sizes and options with a message.

The native recipes model the printed profiles, bores, bearing seats, lining thickness, shoulders and applicable tapped holes, keyways and screw rods. Bearing rings use the published mounting envelope; their internals are appearance only. All dimensions and derived recipe coordinates are stored in data/sizes.csv; code reads tables.

Not guaranteed:

- Bearing internals, seals, cages, balls and retaining ring cross sections (appearance, approximate)
- Chamfers, edge breaks, knurl texture, surface finish and colors (appearance, approximate)
- Crown curves between the printed endpoint and maximum radii use straight segments (appearance, approximate)
- Fits and tolerance extremes are recorded nominally; hardness, loads, runout and service life are not simulated
- The pipe d1 and C-series dh reference diameters are nominal drawing representations (appearance, approximate)
- Unprinted screw rod head contour, hex socket depth, thread runout and edge breaks (appearance, approximate)

Parametric: run parametric/ci.sh OUTDIR on a SolidCraft worker. It builds the configuration model, checks every code through the independent table/Rhai resolver and compares both forms using the unchanged parametric verdict. Checks, previews and faithfulness results are pending; no Checked/Reviewed claim is made.

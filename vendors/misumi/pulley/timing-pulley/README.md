# MISUMI Economy timing pulleys

`misumi.pulley.timing-pulley` models the standard S2M, S3M, S5M, S8M, L, XL,
MXL, T5 and T10 timing pulleys in MISUMI's FA Economy series Products Catalog
2025, Thailand. It also includes high-torque S5M and S8M keyless pulleys
(ST/SH bushings) and the S5M centering-bushing HHAA and HHTA families.

The vendor's published basic-html pages 648–671, printed 07-009–07-032,
are the only dimensional source. Each CSV row gives its source id and printed
page; sources.toml includes the HTML and corresponding page-image URLs.
The product overviews on pages 646–647 do not define ordering dimensions.
No vendor CAD, logos, photographs or third-party dimensions were used.

Standard ordering is `<type><teeth><profile><width>-<A|B|K>-<H|P|N|NK><bore>`.
Keyless ordering is `<type><teeth><profile><width>-<E|F>-<bore>`. Examples:

- `E-HTPA14S2M040-A-H3`
- `E-HTPA24S5M150-B-N10`
- `E-ATP10L050-A-H6`
- `E-TTPA12T10150-A-H12.7`
- `E-HTLA22S5M100-E-8`
- `E-HHAA20S5M100-E-6`

The manifest declares both grammars, catalogue examples and negative examples.
The parser checks every combination against the tables and rejects unsupported
sizes, shapes, materials, widths and bores with a message. It does not infer a
Cartesian product. K is limited to small pulleys and has one flange. Keyless
ranges intersect the discrete bushing sizes; 9 or 13 is not a bushing selection.
Fractional H/P footnotes apply within the printed range, rather than enlarging
that range. NK10 selects the alternate 4 mm keyway; N10 uses the 3 mm keyway.

## Geometry and checks

The pulley axis is Z. The first flange starts at zero; W is the rear flange
plane for A/B. B/K hubs end at L, and K's hub starts directly after the tooth
face. The tooth blank occupies A between the shoulders.
Keyless bushings are separate bodies; no screw models are included. Printed
nominal rack depth, flank angles, root/crest radii and S flank radii drive the
groove sections. The virtual pitch
diameter is recorded in the part description rather than added as a false solid
surface. Each catalogue diameter is preserved as printed, including rounded
values that differ slightly from `pitch * teeth / pi`.

`src/check.py` measures body closure, flange extents, axial faces, outside/seat/
hub/bore cylinders, nominal groove depth, root/crest and S flank radii, rack
angles and groove count, printed keyway b/t,
threads and keyless bushing dimensions. It checks metadata for the virtual pitch
circle. `codes.txt` includes the vendor examples, explicit rejection reasons,
material variants, every standard structural row and bore endpoints, and the
keyless discrete bore choices. The offline prepare script adds this deterministic
row sweep. The parametric harness uses an independently resolved part record for
its spec checks; it does not parse the Python ordering code to bless a result.

## Not guaranteed

See the full list in generator.toml. The finished, rolled tooth flank is not
fully dimensioned for each tooth count: the catalogue explicitly says groove
dimensions vary. The nominal model uses the printed rack depth and root/crest
radii, straight flank angles and circular S flank radii. Their tooth-count-specific
rolling, S root-flat width and flank placement remain **appearance, approximate**.
The printed rack callouts are retained in tooth_profiles.csv; exact engagement
and rolling corrections are not dimension-checked.

Flanges are plain discs at the printed F, reference t and W; their slope,
staking and attachment are approximate. Tap placement/depth, unprinted large-
bore keyway proportions, keyless tapers, screw geometry and unprinted insertion
depths are approximate. Threads beyond a printed tap-size range are omitted
rather than assigned an invented size. No load/torque, fit, manufacturing or
exact tooth-engagement guarantee is made. Nominal H7 and keyway tolerances are
not converted into an arbitrary tolerance-offset solid.

## Parametric form and publication

`parametric/build.py --package-only` writes the v2 resolver tables from data/.
Without that flag it builds one parameter-driven model with catalogue activation
rules. `parametric/ci.sh OUT` builds, resolves and measures the same codes in both
forms, applies the generator's checker to each, exercises a bore rebuild and link
fixtures, and writes the strict shared faithfulness report. The v1 export adapter
is `runtime/package_export/misumi_pulley_timing_pulley.py`; package JSON is generated
only by tools/export-package. Both formats share the derived tables.

Run offline checks and generators through the build queue. SolidCraft results, preview and
faithfulness are pending; no Checked/Reviewed result is claimed. tools/provenance
writes PROVENANCE.md. tools/export-package and tools/build-index keep the
repository's existing Checked publication gate; until the spec results exist,
they must refuse publication rather than manufacture an index entry or badge.

## Catalogue questions preserved

- Page 670 says S8M350 in its width overview; page 671's ordering table says
  S8M300 for A=33 and W=38. The ordering table is used; S8M350 is rejected.
- T10's H12.7 example conflicts with the adjacent 1 mm increment heading.
  That exact printed example is accepted; other fractional T10 bores are rejected.
- L width annotations mention d=60/72, but the ordering table ends at 50 teeth.
  Those annotations do not create additional ordering codes.
- XL 26-tooth PD is printed as 42.01. It is preserved, not recomputed.
- HHAA lists width 100 with E and width 150 with F. HHTA width 100 lists E
  only; these are separate table selections rather than interchangeable shapes.

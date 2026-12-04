# MISUMI Economy left right ball screw

Catalogue-driven nominal shaft and nut assemblies from the manufacturer's FA Economy series Products Catalog 2025.
Only the supplied catalogue text and drawing images were used. No vendor CAD, logo or photo is included.

The table records every standard ordering size / lead combination in the supplied family pages and both length bounds.
Ordering format: TYPE + two-digit ordering size + two-digit lead + hyphen + integer length in millimetres.
Ordering size 15 uses an actual diameter of 16 for leads 5 and 10, and diameter 15 for the larger leads.
EK and BK rolled shaft ends retain their distinct published journal lengths.

The shaft profile includes nominal journals and retaining grooves. Miniature precision shafts include the enlarged end
and wrench flats; left/right shafts include centre flats and the 0401 accessory collar. The nut uses the drawing's barrel,
clipped circular flange, thickness, offset and mounting holes. C-KBS1004 includes the specified counterbores.
External threads use catalogue nominal diameter, pitch and length. Root radii labelled as maximums are represented
by sharp shoulders. Nominal geometry does not replace manufacturing tolerance or screw accuracy specifications.

Precision screws accept RLC nut reversal. Other alterations are rejected explicitly. Rolled-screw alterations refer the
reader to a website without supplying dimensions here, and are rejected. Unsupported keyways, custom end dimensions,
NC/RNC, TFC and other alteration codes are not silently accepted. See codes.txt for valid and rejected examples.

`parametric/ci.sh OUT` builds catalogue configurations and proves each code against the Python form using the shared
runtime and unchanged verdict tool. Every catalogue row has increasing and decreasing length rebuild cases.
`runtime/package_export/` supplies the declarative package description used by tools/export-package.
The package and index tools enforce the repository's Checked gate; publishing must wait for real SolidCraft results.

Not guaranteed: ball grooves and recirculation internals (appearance, approximate), omitted; nut bore and illustrated
nut position (appearance, approximate). No appearance dimensions are checked. Check results, rendered previews and
faithfulness are pending CI. LANE-TESTS.md records the validation status.

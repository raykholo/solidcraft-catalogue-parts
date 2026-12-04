# MISUMI Economy square-section racks

Source: MISUMI Thailand FA Economy series Products Catalog 2025, pages 762–769 (printed 08-029–08-036). Only the supplied catalogue text and drawings were consulted. `sources.toml` links HTML and page images; every CSV row identifies its source, page and status. Round racks and the other product chapters are outside this generator.

Includes fixed-length end-face racks (E-RGSA, E-RGSAS), configurable hole positions (E-SRGSA, E-SRGSAS), configurable lengths (E-RGSAL, E-RGSASL), configurable hole quantities (E-LRGSA, E-LRGSAS), and induction-hardened counterparts E-RGSAH, E-SRGSAH, E-RGSAHL and E-LRGSAH. Stainless section dimensions use the parenthesized values in the tables. Hardened teeth have the catalogue's 45–55 HRC specification, which is a manufacturing property rather than a geometric guarantee.

Examples:

- `E-RGSA1.0-100-N`: fixed nominal length with no holes.
- `E-SRGSA1.0-300-HT-A30-B50-C70`: hole centres at 30, 80 and 150 mm. A, B and C are successive increments.
- `E-RGSAL1.5-ST-374-A23-B38-C100-D78`: free length and up to four hole positions.
- `E-LRGSA1.5-ST-400-K5-B50`: five equally spaced holes, centred with equal end distances.
- `E-RGSAS2.0-500-Z-WMC5`: stainless fixed-length rack, side counterbores and both ends tapped.

HT is bottom tapped, ST side tapped and Z side counterbored. The catalogue supplies M×1.5 mounting thread depths, d1/d2/Z1 counterbores, and M×2 end taps. Configurable hole positions must sum to at most L−5. Quantity options require K=2–12, B=50–500 and F≥15. The printed B30 ordering example contradicts the B50–500 table; it is explicitly rejected with a message. Nominal 100 fixed-hole rows have no hole count and accept N only. MC/WMC selections follow the per-module table.

The rack profile is the infinite pitch-radius limit of an involute, with straight flanks at the published 20 degree pressure angle. Pitch is derived as pi×module and checked against the rounded published P. H and h set the addendum and pitch-line height. Root depth and root transitions are appearance, approximate; no root dimension is certified. Root blanks and a patterned tooth feature support length changes without a fixed sketch tooth count. The final end is trimmed to L.

**Not guaranteed:** root depth/fillets, edge breaks, manufactured tolerances, tooth accuracy, heat treatment, hardness, finish, strength and meshing performance. No vendor photos or geometry are included.

The Python and parametric forms use one expression-driven design. Optional holes and end taps have suppression rules driven by the resolver parameters. CI inserts the exported model with a configuration row, applies code overrides through a working-copy row, and runs the same spec checker against both forms. The code battery covers every section, fixed length, type, hole mode and alteration. Real SolidCraft results, previews and faithfulness remain pending; no Checked guarantee is claimed.

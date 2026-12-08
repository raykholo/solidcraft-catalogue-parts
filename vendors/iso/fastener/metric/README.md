# ISO metric fasteners

`iso.fastener.metric` selects screws, style-1 nuts and normal-series washers by designation. Dimensions are transcribed from REYHER Technical Information, 2019 EN edition, using the supplied page images to separate adjacent standards.

| Family | Example | Source |
|---|---|---|
| Socket head cap screw | `ISO 4762 M6x20`, `DIN 912 M6x20` | TI-12 |
| Button head screw | `ISO 7380 M6x16`, `ISO 7380-1 M6x16` | TI-14 |
| Countersunk socket screw | `ISO 10642 M6x20` | TI-14 |
| Full-thread hexagon screw | `ISO 4017 M8x30`, `DIN 933 M8x30` | TI-15 |
| Hexagon nut | `ISO 4032 M8`, `DIN 934 M8` | TI-62 |
| Plain washer | `ISO 7089 8`, `ISO 7089 M8`, `DIN 125 8` | TI-84 |

Codes are case insensitive. Optional `-8.8`, `-10.9`, `-12.9`, `-A2` and `-A4` suffixes affect metadata only. No property class is certified.

TI-6 to TI-8 describe standard conversion. ISO and DIN wrench widths differ at M10, M12, M14 and M22; nuts also use the separately printed ISO/DIN heights. DIN-only starred nut and washer sizes are accepted only with DIN designations. TI-12's M39 reference size is retained and is not represented as a standardized size. TI-14's M22/M24 countersunk entries are DIN 7991 dimensions and are excluded from ISO 10642. DIN 7991 is refused because the source explicitly reports changed dimensions, not dimensional equivalence.

The source does not publish length ranges. `data/lengths.csv` is an assumed preferred series, with approximate status, rather than a stock-availability promise. Countersunk lengths at or below the head height are refused. Other sizes and lengths absent from the tables are refused with a message.

Length is measured from the tip to the bearing face for cap, button and hex screws, and to the head top for countersunk screws. Printed thread length b is clipped at the head; TI-12 and TI-14 print a single b, so no longer-length increments are invented. Hex screws are fully threaded. Button thread extent is assumed. Threads are cosmetic metric designations, not helical geometry.

Socket depth, button crown, nut bore, runout, fillets, chamfers and washer-face details are appearance, approximate or omitted. Manufacturing tolerances, strength, fit, finish and availability are not certified. See the manifest's complete `not_guaranteed` list.

`src/check.py` measures the selected row's envelope, head height, drive or exterior hexagon width, washer bore and thickness, cosmetic thread extent, and one closed solid. No invented socket depth or bore dimension is checked. Parametric sources are in `parametric/`; release geometry, previews and parity are pending dispatcher verification. No Checked claim is made.

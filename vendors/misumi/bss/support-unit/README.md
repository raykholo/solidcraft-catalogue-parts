# MISUMI Economy ball screw support housings

Eight fixed-side and supported-side families: C-TEK/TEF (square),
C-TBK/TBF (narrow pitch), C-TFK/TFF (round pilot with square flange),
and E-TLK/TLF (low profile). All sizes printed in the cited tables are
listed in codes.txt, including the 8S and 10S fixed-side variants.

Dimensions come exclusively from the manufacturer's 2025 Thailand catalogue,
basic HTML pages 348–352, printed 03-051–03-055. See sources.toml.
The adjacent overview, assembly instructions and motor bracket pages do not
supply additional support housing sizes.

The Z axis follows the screw. Square housing bases sit at Y=0.
Round pilots start at Z=0 and their flanges start at F.
Internal bearings and loose accessories are omitted. Supported-side
housings have a V bearing seat, not a d shaft bore. Fixed-side housings
use a simplified d opening. See generator.toml for every limitation.

SET assemblies and unsupported alterations are refused explicitly.
These are nominal housing models, not bearing load or preload simulations.

## Open questions

SolidCraft build, face measurements, preview and configuration switching
await worker validation. No Checked guarantee is claimed. Round flange
corner radii and internal fixed-side seats are not dimensioned.

## Packages and validation

The solidcraft-generator/1 export adapter is
runtime/package_export/misumi_bss_support_unit.py. It derives command argument
columns from the same catalogue rows and preserves Python command order.
Run tools/export-package after the generator passes tools/check; the standard
Checked publication gate also applies to tools/build-index.

The native configured form lives under parametric/. Its CSV and manifest can
be regenerated without SolidCraft using build.py --metadata-only.
Runtime tests cover source IDs, every configuration, package command parity,
and, when a Rhai host is available, native resolution and refusal text.
parametric/ci.sh supplies the full geometry and configuration-switch proof
to the automatically discovered parametric CI matrix.

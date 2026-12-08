# Parametric form

`build.py` builds one SolidCraft model driven by table dimensions. Python and
parametric geometry use the same expression topology; Python evaluates the
expressions with selected catalogue values. Configuration rows select size,
thread series, drive and, for cap screws, standard length. Material and plating
are metadata. Shoulder length remains a parameter override on the selected row.

The manifest carries no `[rows]` entries, which would exceed its 256 KiB limit
for this many configurations. Each configuration's source id, catalogue page and
review status are its row in `socket-screw/tables/catalog.csv`.
Package tables need unique first-column keys, so copied data tables whose first
column repeats gain a leading `key` column.

`socket-screw/generator.rhai` resolves both compact and catalogue designations
from copied catalogue tables and a generated joined table. The builder uses
`runtime/parametric/thread_table.py` to collapse external-thread alternatives
when the shared behavioral probe supports parameter-driven designations;
otherwise explicit per-designation alternatives remain. The normal Spec
builder also retains the runtime's thread-units capability handling. No host
version is assumed to provide either feature.

`ci.sh OUTPUT` builds the model and runs every fixture both ways through the
unchanged shared Harness, including configured geometry and spec checks.
The harness writes `faithfulness.json`; `tools/parametric-verdict` decides
identical or different. No result is asserted before that execution. Appearance
approximations are the same in both forms and do not become catalogue guarantees.

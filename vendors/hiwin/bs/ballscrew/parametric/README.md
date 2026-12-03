# FSW parametric form

Run build.py --package-only for resolver tables and manifest. Run build.py on a
SolidCraft worker to construct fsw-ballscrew/fsw-ballscrew.sc with configuration
rows for all ground and rolled nut tables. Length drives the centered nut datum;
deviation is preserved for code round trips and does not drive geometry.

The raw field template passes ordering text to an independent Rhai resolver.
A trailing `rolled` word adapts the Python build option. fields() reconstructs
the ordering code from configuration, length and deviation. run_codes.py adapts
codes.txt options before invoking the shared strict comparison harness. It does
not change the verdict, tolerances or spec checks. Rebuild proof changes length
300 -> 500 and compares against a freshly resolved Python and inserted part.

ci.sh OUT runs model building, Python and parametric builds, measurement,
spec checks and faithfulness conversion. No successful native model build or
faithfulness result is claimed until those jobs execute. No placeholder .sc or
fabricated faithfulness report is committed.

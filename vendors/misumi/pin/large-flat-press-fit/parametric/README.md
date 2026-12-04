# Parametric locating pins

The shared native model builder creates alternative profile histories for the
family's discrete topology and thread sizes. Configurations select the history
and drive continuous dimensions through native parameters. Each ordering row
retains its source in generator.toml and tables/sizes.csv.

The independent Rhai resolver validates ranges, increments, choices and relational
constraints using those tables. ci.sh builds the native model, inserts every valid
code, checks it and compares it with Python through the unchanged verdict tool.
Negative codes compare the exact refusal messages. Models and verdicts are
SolidCraft-generated artifacts; no execution result is asserted here.

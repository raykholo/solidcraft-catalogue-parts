# MISUMI Economy servo brackets

The published drawing and both tables on catalogue p.353 (printed 03-056) define every row in data/brackets.csv. The front lies in X/Z, the pilot axis runs along Y at Z=h, and the base is Z=0. Thickness T is centred on Y=0. The mounting outline is extruded without the undimensioned edge breaks.

Supported standalone brackets: E-TSMP40-22, E-TSMP40-25, E-TSMP60-30, E-TSMA40-22, E-TSMA40-25, E-TSMA60-30. Case is ignored. The -S and -SET bundles are refused with a message: the catalogue names the contents but sends the reader to the website for the actual support models. Other flange/height combinations and alterations are refused too.

The servo rows distinguish Panasonic E-TSMP (PCD 45 on flange 40, M3/M4) from E-TSMA (PCD 46 on flange 40, M4/M5). E-TSMP40-25 has T=12; E-TSMA40-25 has T=14.

Nominal interfaces and mounting patterns are checked by src/check.py for every code. D H8 and the printed shaft-height tolerance are echoed in metadata. No edge chamfers, finishes, loads or support units are guaranteed. See generator.toml for the complete not_guaranteed list.

The parametric form has one native model and one configuration per catalogue row. Dimension parameters drive the same profile and cuts as Python. Thread alternatives and clearance holes are suppressed per row. Its independent table resolver must pass the unchanged spec checker and parametric verdict before it can be called identical. SolidCraft checks, previews and that verdict are pending; see LANE-TESTS.md.

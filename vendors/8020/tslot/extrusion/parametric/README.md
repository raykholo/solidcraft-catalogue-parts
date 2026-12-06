# Configured extrusion model

Nine fixed section sketches share the free `length` parameter (mm). The resolver
accepts inches and converts once. `build.py` creates the model on a SolidCraft
worker; no prebuilt model or successful faithfulness verdict is claimed.
Run `ci.sh OUTPUT` for every ordering-code case and native parser checks.

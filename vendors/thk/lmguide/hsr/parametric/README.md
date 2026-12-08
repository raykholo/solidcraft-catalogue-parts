# Parametric form

`build.py` creates one editable model per printed block row, under
`.lane/thk-hsr-packages`. Each model has length and block count parameters,
cited `needs_review` configuration rows for every printed seal and QZ symbol, feature patterns and suppression rules for a
single block or rail hole. Fixed thread designations remain specific to each
block topology. `build(package_only=True)` emits manifests and Rhai without
running geometry. PKG can be overridden by a packaging caller.

Geometry, resolver parity, native parsing and faithfulness have not been
validated on a release. The release script builds multiple packages, runs the parity harness and then
native parsing. Refusal wording and feature-pattern replay must pass on a release
before this form can be certified.
No identical verdict is claimed. Seal and QZ configurations select the cited block length; preload and accuracy remain ordering metadata.

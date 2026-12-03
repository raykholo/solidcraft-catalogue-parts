# Parametric heat shrink tubes

build.py constructs a shared parameter-driven cylinder and bore, with one
configuration for every catalogue code. Open configurations use a through bore
that follows length; capped configurations retain the published blind depth.
The native length parameter is the open tube cut-length input (100 mm default).
The CSV tables retain recovered values, tolerances, limit semantics and sources.

ci.sh runs the shared identity harness for all valid and rejected codes.
Identity and saved-model checks still require CI; no verdict is asserted here.

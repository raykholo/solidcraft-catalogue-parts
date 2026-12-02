"""Catalogue adapter for this bearing housing family."""
from pathlib import Path
from runtime.bearing_housing import Catalogue
CATALOGUE = Catalogue(Path(__file__).resolve().parent.parent)
parse = CATALOGUE.parse
parse_build = CATALOGUE.parse_build

"""Screenshot scene and view (tools/shots, tools/preview)."""
from runtime import bearing_housing as bh
from . import part


def scene(code):
    return part.parse_build(code)


def views(s):
    return bh.view(s)

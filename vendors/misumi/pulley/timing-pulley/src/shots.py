"""Rendered view, never a vendor photo."""
from .pulley import parse_build


def scene(code):
    return parse_build(code)


def views(part):
    return [('', {'target': [0, 0, part.dims['w']/2], 'yaw': -.6, 'pitch': .6,
                  'distance': max(part.dims['f'], part.dims['length'])*2.5})]

"""Generated model views; no manufacturer images are used."""
from . import build

def scene(code):
    return build.parse_build(code)

def preview(code):
    return build.parse_build(code)

def views(part):
    length = part.rail_length or part.block['L']
    return [('', {'target': [length / 2 if part.rail_length else 0, 0, part.block['H'] / 2],
                  'yaw': -0.6, 'pitch': 0.55, 'distance': max(length * 1.2, part.block['W'] * 3)})]

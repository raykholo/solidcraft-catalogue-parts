"""ISO 261 metric coarse pitches and SolidCraft cosmetic designations."""

# Standard pitches are thread nomenclature, not additional part dimensions.
COARSE_PITCH = {
    1: .25, 1.2: .25, 1.4: .3, 1.6: .35, 1.8: .35,
    2: .4, 2.5: .45, 3: .5, 3.5: .6, 4: .7, 4.5: .75,
    5: .8, 6: 1, 7: 1, 8: 1.25, 9: 1.25, 10: 1.5,
    11: 1.5, 12: 1.75, 14: 2, 16: 2, 18: 2.5, 20: 2.5,
    22: 2.5, 24: 3, 27: 3, 30: 3.5, 33: 3.5, 36: 4,
    39: 4, 42: 4.5, 45: 4.5, 48: 5, 52: 5, 56: 5.5,
    60: 5.5, 64: 6, 68: 6,
}


def thread_designation(printed):
    """Omit a printed pitch only when it is the ISO coarse pitch."""
    fields = printed.replace('×', 'x').split('x')
    diameter = float(fields[0][1:])
    if len(fields) == 1:
        return 'M%g' % diameter
    pitch = float(fields[1])
    if COARSE_PITCH.get(diameter) == pitch:
        return 'M%g' % diameter
    return 'M%gx%g' % (diameter, pitch)

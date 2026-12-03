"""Common expression-driven feature construction for Python and parametric forms.

The catalogue does not give the tooth-count-specific rolled flank. The nominal
rack groove has the printed depth and root, crest and flank radii; its rolling and
flange construction remain explicitly approximate. No vendor geometry is used.
"""
from __future__ import annotations
from . import pulley as p

BODY = 'Pulley'
BUSH = 'Keyless bushing (appearance, approximate)'

# Nominal rack construction. The straight flank meets the printed OD circle at
# its catalogue angle; the S flank is a circular arc with the printed radius.
# The mouth tangent outside that circle permits the printed crest fillet to
# round the material edge. Rolling corrections remain approximate.
DERIVED = [
    ('gm', 'tan(angle)', ''),
    ('gb', 'bottom_half-gm*(od/2-depth)', 'mm'),
    ('smy', '(-gm*gb+sqrt((1+gm*gm)*(od/2)*(od/2)-gb*gb))/(1+gm*gm)', 'mm'),
    ('smx', 'gm*smy+gb', 'mm'),
    ('cmx', 'mouth_half', 'mm'),
    ('cmy', 'sqrt((od/2)*(od/2)-cmx*cmx)', 'mm'),
    ('cdx', 'cmx-bottom_half', 'mm'),
    ('cdy', 'cmy-(od/2-depth)', 'mm'),
    ('chord', 'sqrt(cdx*cdx+cdy*cdy)', 'mm'),
    ('sag', 'flank_r-sqrt(flank_r*flank_r-chord*chord/4)', 'mm'),
    ('arc_x', '(bottom_half+cmx)/2-sag*cdy/chord', 'mm'),
    ('arc_y', '(od/2-depth+cmy)/2+sag*cdx/chord', 'mm'),
]


def c(command, **params):
    return {'command': command, 'params': params}


def values(part):
    d = dict(part.dims)
    d.update(clearance=p.APPEARANCE['clearance'], keyed=float(d['key_b'] > 0),
             keyless=float(part.family != 'standard'), hubbed=float(d['hub'] > 0))
    # Inert positive values keep suppressed alternative features buildable.
    d['hub'] = d['hub'] or d['clearance']
    d['key_b'] = d['key_b'] or d['clearance']
    d['key_t'] = d['key_t'] or d['clearance']
    d['bush_h'] = d['bush_h'] or d['clearance']
    d['head_t'] = d['head_t'] or d['clearance']
    d['tap_radius'] = part.dims['hub_d']/2 if part.shape in ('B', 'K') else part.dims['od']/2
    return d


def parameters(part):
    return [c('parameters.add', name=k, expression=f'{v:.12g}', unit='' if k in UNITLESS else 'mm')
            for k, v in values(part).items()] + [c('parameters.add', name=n, expression=e, unit=u) for n,e,u in DERIVED]


UNITLESS = {'teeth', 'angle', 'tap_angle', 'flange_right', 'tap', 'keyed', 'keyless', 'hubbed', 'collared', 'no_n_taps', 'curved'}


def groove_points(curved):
    mx, my = ('cmx', 'cmy') if curved else ('smx', 'smy')
    ox = f'{mx}+4*tip_r*{my}/(od/2)'
    oy = f'{my}-4*tip_r*{mx}/(od/2)'
    bottom = [['-bottom_half', 'od/2-depth'], ['bottom_half', 'od/2-depth']]
    upper = [[mx,my], [ox,oy], [ox,'od/2+4*tip_r'],
             [f'-({ox})','od/2+4*tip_r'], [f'-({ox})',oy], [f'-{mx}',my]]
    return bottom, upper


def units():
    """(feature names, commands, activation predicate) in dependency order."""
    yield ['Core'], [c('solid.cylinder', diameter='e', height='w', base=[0, 0, 0], axis='Z',
                       operation='new', body_name=BODY, name='Core')], 'always'
    yield ['Tooth blank'], [c('solid.cylinder', diameter='od', height='a', base=[0, 0, 'shoulder'], axis='Z',
                              operation='join', targets=[BODY], name='Tooth blank')], 'always'
    front, rear = 'Front flange (appearance, approximate)', 'Rear flange (appearance, approximate)'
    yield [front], [c('solid.cylinder', diameter='f', height='flange_t', base=[0, 0, 0], axis='Z',
                      operation='join', targets=[BODY], name=front)], 'always'
    yield [rear], [c('solid.cylinder', diameter='f', height='flange_t', base=[0, 0, 'w-flange_t'], axis='Z',
                     operation='join', targets=[BODY], name=rear)], 'flange_right'
    yield ['Hub'], [c('solid.cylinder', diameter='hub_d', height='hub', base=[0, 0, 'hub_start'], axis='Z',
                      operation='join', targets=[BODY], name='Hub')], 'hubbed'
    yield ['Mounting bore'], [c('solid.cylinder', diameter='mount', height='length+2*clearance', base=[0, 0, '-clearance'], axis='Z',
                                operation='cut', targets=[BODY], name='Mounting bore')], 'always'
    yield ['Keyway (appearance, approximate)'], [
        c('solid.box', length='key_b', width='bore/2+key_t', height='length+2*clearance',
          corner=['-key_b/2', 0, '-clearance'], operation='cut', targets=[BODY],
          name='Keyway (appearance, approximate)')], 'keyed'
    for m in sorted({int(r['M']) for r in p.table('threads')}):
        names = []
        cmds = []
        printed_angle = float(next(iter(p.DETAILS.values()))['tap_angle'])
        for j, angle in enumerate((0, printed_angle)):
            name = f'Tap M{m} {j+1} depth (appearance, approximate)'
            names.append(name)
            cmds.append(c('solid.hole', position=[f'tap_radius*cos({angle})', f'tap_radius*sin({angle})', 'tap_z'],
                          direction=[-math_cos(angle), -math_sin(angle), 0], thread=f'M{m}', targets=[BODY], name=name))
        yield names, cmds, f'tap:{m}'
    # Fixed alternative units let a single saved design rebuild between tooth
    # counts without relying on undocumented pattern command argument names.
    maximum = max(int(r['teeth']) for r in p.table('diameters'))
    for i in range(maximum):
        for curved in (False, True):
            tag = 'curved' if curved else 'straight'
            sketch = f'Groove sketch {i+1} {tag}'
            cut = f'Groove {i+1} {tag} rolling (appearance, approximate)'
            phi = f'{i}*360/teeth'
            bottom, upper = groove_points(curved)
            cmds = [c('sketch.create', plane={'origin':[0,0,'shoulder'],
                       'x_dir':[f'cos({phi})',f'sin({phi})',0],
                       'y_dir':[f'-sin({phi})',f'cos({phi})',0]}, name=sketch),
                    c('sketch.line', points=bottom)]
            if curved:
                # Create all lines first so their l1..l6 aliases do not depend
                # on how a host numbers intervening arc entities.
                cmds.append(c('sketch.line', points=upper))
                cmds.append(c('sketch.arc.three_point', start=bottom[1], through=['arc_x','arc_y'], end=upper[0]))
                cmds.append(c('sketch.arc.three_point', start=upper[-1], through=['-arc_x','arc_y'], end=bottom[0]))
            else:
                cmds.append(c('sketch.line', points=[bottom[1],upper[0]]))
                cmds.append(c('sketch.line', points=upper))
                cmds.append(c('sketch.line', points=[upper[-1],bottom[0]]))
            cmds += [c('sketch.fillet', points=['l1.start','l1.end'], radius='root_r'),
                     c('sketch.fillet', points=['l2.start','l6.end'] if curved else ['l2.end','l7.end'], radius='tip_r'),
                     c('sketch.finish'), c('solid.extrude', distance='a', operation='cut', targets=[BODY], name=cut),
                     c('browser.visibility', items=[sketch], visible=False)]
            yield [sketch,cut], cmds, f'tooth:{i}:{int(curved)}'
    yield [BUSH], [c('solid.cylinder', diameter='bush_d', height='bush_h', base=[0, 0, 'bush_z'],
                     axis='Z', operation='new', body_name=BUSH, name=BUSH)], 'keyless'
    yield ['Centering head'], [c('solid.cylinder', diameter='head_d', height='head_t', base=[0, 0, 'head_z'],
                                 axis='Z', operation='join', targets=[BUSH], name='Centering head')], 'collared'
    yield ['Bushing shaft bore'], [c('solid.cylinder', diameter='bore', height='bush_h+2*clearance',
                                    base=[0, 0, 'bush_z-clearance'], axis='Z', operation='cut', targets=[BUSH], name='Bushing shaft bore')], 'keyless'
    yield ['Centering sleeve bore'], [c('solid.cylinder', diameter='sleeve_bore', height='bush_h-head_t',
                                      base=[0, 0, 'bush_z+head_t'], axis='Z', operation='cut', targets=[BUSH], name='Centering sleeve bore')], 'collared'


def math_cos(angle):
    import math
    return math.cos(math.radians(angle))


def math_sin(angle):
    import math
    return math.sin(math.radians(angle))


def active(condition, d):
    if condition == 'always':
        return True
    if condition.startswith('tap:'):
        return d['tap'] == int(condition.split(':')[1])
    if condition.startswith('tooth:'):
        _, index, curved = condition.split(':')
        return int(index) < d['teeth'] and int(curved) == int(d['curved'])
    return bool(d[condition])


def commands(part):
    d = values(part)
    cmds = parameters(part) + [c('component.create', name=part.code)]
    for _, group, condition in units():
        if active(condition, d):
            cmds.extend(group)
    cmds += [c('component.metadata.set', component=part.code, part_number=part.code,
               description=part.description, material=f'{part.material}; {part.surface}'),
             c('document.metadata.set', values={'part_number': part.code, 'description': part.description})]
    return cmds

"""Measure catalogue nominal geometry, with no checks of appearance dimensions.

Every codes.txt part uses its own cited rows. Dimensions not physically present
(such as the virtual pitch circle) are identified as such rather than fabricated
as measured faces. Geometry measurements come only from the built model.
"""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from . import pulley as p
from .model import BODY, BUSH


def check(s, sc, out):
    replies = run_measure(sc, [{'command': 'inspect.measure', 'params': {}},
                               {'command': 'model.faces', 'params': {'body': BODY}},
                               {'command': 'model.threads', 'params': {}},
                               {'command': 'document.metadata', 'params': {}}], out, slug(s.code))
    measure, face_reply, threads, metadata = replies
    faces = face_reply['faces'] if isinstance(face_reply, dict) else face_reply[0]['faces']
    groups = cyl_groups(faces)
    bodies = measure['bodies']
    core = next((b for b in bodies if b['name'] == BODY), None)
    R = Rows()
    src = ', '.join(dict.fromkeys(r['source'] + ' ' + r['page'] for r in s.citations))
    R.true('Pulley body exists', core is not None, src)
    R.eq('Closed solids', 1 if s.family == 'standard' else 2, sum(bool(b['closed']) for b in bodies), src)
    if core is None:
        return R
    lo, hi = core['bbox']['min'], core['bbox']['max']
    for axis in (0, 1):
        R.num(f'Flange F extent {axis}', s.dims['f'], hi[axis]-lo[axis], .01, src)
    R.num('Overall pulley length', s.dims['length'], hi[2]-lo[2], .01, src)
    for key, label in (('od', 'Tooth outside diameter'), ('e', 'Flange seat E'), ('mount', 'Mounting bore')):
        radius = round(s.dims[key]/2, 3)
        R.true(label + ' cylinder', radius in groups, src)
    if s.shape in ('B', 'K'):
        R.true('Hub D cylinder', round(s.dims['hub_d']/2, 3) in groups, src)
    axial_planes = [x['centroid'][2] for x in faces if x.get('plane_normal') and abs(abs(x['plane_normal'][2])-1) < 1e-6]
    for name, value in [('W rear shoulder', s.dims['w']), ('A first tooth face', s.dims['shoulder']),
                        ('A last tooth face', s.dims['shoulder']+s.dims['a'])]:
        # A has no hub: W is its end face. K's sole flange leaves the hub
        # transition at W on the annular shoulder around D.
        if s.shape == 'K' and name == 'W rear shoulder':
            continue
        R.true(name, any(abs(z-value) < .01 for z in axial_planes), src)
    for value in (s.dims['flange_t'], s.dims['w']-s.dims['flange_t']):
        if value == s.dims['w']-s.dims['flange_t'] and s.shape == 'K':
            continue
        R.true('Reference flange thickness t face', any(abs(z-value) < .01 for z in axial_planes), src)
    R.true('Printed root radius on nominal groove', round(s.dims['root_r'], 3) in groups, src,
           'Rolled flank is appearance; the root radius is a printed rack callout.')
    R.true('Printed crest radius on nominal groove', round(s.dims['tip_r'],3) in groups, src)
    if s.dims['curved']:
        R.true('Printed nominal S flank radius', round(s.dims['flank_r'],3) in groups, src)
    floors = [x['centroid'][1] for x in faces if x.get('plane_normal') and
              abs(abs(x['plane_normal'][1])-1)<1e-6 and abs(x['centroid'][0])<.005 and x['centroid'][1]>0]
    R.num('Nominal groove depth', s.dims['depth'], s.dims['od']/2-max(floors) if floors else None, .005, src)
    if not s.profile.startswith('S'):
        angles = [math.degrees(math.atan2(abs(x['plane_normal'][1]),abs(x['plane_normal'][0])))
                  for x in faces if x.get('plane_normal') and abs(x['plane_normal'][2])<1e-6]
        R.num('Printed rack flank angle', s.dims['angle'], min(angles,key=lambda x:abs(x-s.dims['angle'])) if angles else None, .01, src)
    # Axes of the root fillet cylinders identify each nominal tooth groove.
    root_axes = groups.get(round(s.dims['root_r'], 3), [])
    R.at_least('Root round faces for every tooth', 2*s.teeth, len(root_axes), src)
    if s.dims['tap']:
        ts = threads.get('threads', [])
        R.eq('Two coarse tapped holes', 2, sum(t.get('designation') == f'M{s.dims["tap"]:g}' for t in ts), src)
    elif s.spec == 'H' or s.family != 'standard' or s.dims['no_n_taps']:
        R.eq('No tapped holes', 0, len(threads.get('threads', [])), src)
    if s.spec in ('N', 'NK'):
        row = next((x for x in p.table('keyways') if x['spec'] == s.spec and f'{s.bore:g}' in p.choices(x['bores'])), None)
        if row:
            xs = sorted({x['centroid'][0] for x in faces if x.get('plane_normal') and abs(abs(x['plane_normal'][0])-1) < 1e-6
                         and abs(abs(x['centroid'][0])-s.dims['key_b']/2) < .01})
            R.num('Printed keyway width b', s.dims['key_b'], xs[-1]-xs[0] if len(xs)>1 else None, .01, src)
            R.true('Printed keyway depth t', any(x.get('plane_normal') and abs(abs(x['plane_normal'][1])-1)<1e-6
                        and abs(x['centroid'][1]-(s.bore/2+s.dims['key_t']))<.01 for x in faces), src)
    if s.family != 'standard':
        bush = next((b for b in bodies if b['name'] == BUSH), None)
        R.true('Separate keyless bushing', bush is not None, src)
        if bush:
            br = run_measure(sc, [{'command':'model.faces', 'params':{'body':BUSH}}], out, slug(s.code)+'.bush')[0]
            bg = cyl_groups(br['faces'] if isinstance(br, dict) else br[0]['faces'])
            R.true('Bushing outside diameter', round(s.dims['bush_d']/2,3) in bg, src)
            R.true('Shaft bore dH7 in bushing', round(s.bore/2,3) in bg, src)
            if s.family == 'HHAA':
                R.true('Centering head G', round(s.dims['head_d']/2,3) in bg, src)
                R.true('Centering sleeve internal diameter', round(s.dims['sleeve_bore']/2,3) in bg, src)
                bf = br['faces'] if isinstance(br, dict) else br[0]['faces']
                zfaces = [x['centroid'][2] for x in bf if x.get('plane_normal') and abs(abs(x['plane_normal'][2])-1)<1e-6]
                for z in (s.dims['head_z'], s.dims['head_z']+s.dims['head_t']):
                    R.true('Centering head reference n face', any(abs(x-z)<.01 for x in zfaces), src)
            if s.shape == 'E':
                # The outward reference L (or B for HHAA) is represented without
                # inventing a taper or bolt-head construction.
                R.num('Outward bushing reference length', -s.dims['bush_z'], -bush['bbox']['min'][2], .01, src)
    R.eq('Part number metadata', s.code, find_key(metadata, 'part_number'), src)
    R.true('Virtual pitch diameter declared', f'pitch diameter {s.dims["pd"]:g} mm' in (find_key(metadata, 'description') or ''), src,
           'Pitch diameter is a virtual reference, not an exterior solid face.')
    return R

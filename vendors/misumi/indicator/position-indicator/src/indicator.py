"""MISUMI catalogue position indicators and optional CSE reducing collars."""
import re
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv
DATA = Path(__file__).resolve().parents[1] / 'data'
SIZES = {r['type']: r for r in read_csv(DATA / 'sizes.csv')}
PITCHES = {r['pitch'] for r in read_csv(DATA / 'options.csv')}
BORES = {r['bore'] for r in read_csv(DATA / 'bores.csv')}
COLLARS = {r['option']: r for r in read_csv(DATA / 'collars.csv')}
GRAMMAR = 'Expected E-DPNR3, E-DPNR3-CSE10 or E-DSTR3-10; unsupported indicator type or option'
class CodeError(ValueError):
    pass
@dataclass
class Indicator:
    code: str
    row: dict
    bore: float
    pitch: str
    sleeve: dict | None = None
    @property
    def description(self):
        return f'MISUMI {self.code}; nominal F7 bore; housing contour (appearance, approximate)'
    @property
    def material(self):
        return 'ABS / steel' if self.code[3]=='P' else 'ABS / SUS304'
def parse(code):
    code = code.strip().upper()
    m = re.fullmatch(r'(E-D[PS][NMT][RL])([0-9]+)(?:-([A-Z0-9]+))?', code)
    if not m:
        raise CodeError(GRAMMAR)
    typ, pitch, opt = m.groups()
    if pitch not in PITCHES:
        raise CodeError('Spindle pitch must be 1 through 5')
    r = SIZES[typ]
    sleeve = None
    if typ[3] == 'P':
        if opt is not None and opt not in COLLARS:
            raise CodeError('Steel collar option must be CSE6, CSE8, CSE10 or CSE12')
        sleeve = COLLARS.get(opt)
        bore = r['bore']
    else:
        if opt not in BORES:
            raise CodeError('Stainless collar requires bore selection 6, 8, 10, 12 or 14')
        bore = opt
    return Indicator(code, r, float(bore), pitch, sleeve)

def effective_nose_chamfer(row):
    """The printed nose chamfer, reduced where the wall cannot hold it and the front bore chamfer.

    The printed overall length governs: a nose chamfer that would meet the bore chamfer
    behind the front face is cut back to what the radial wall leaves.
    """
    wall = (float(row['diameter']) - float(row['bore'])) / 2
    edge, nose = float(row['edge_chamfer']), float(row['nose_chamfer'])
    return round(wall - edge, 6) if edge + nose > wall else nose

def values(s):
    keys = ('width','height','depth','total_depth','boss_diameter','pin_diameter','pin_offset','pin_length','bottom_offset','screw_offset')
    v = {k: float(s.row[k]) for k in keys}
    # Inactive sleeve has a valid default geometry; all its features are suppressed.
    sleeve = s.sleeve or next(iter(COLLARS.values()))
    v.update(bore=s.bore, sleeve_enabled=int(s.sleeve is not None))
    for k in ('bore','diameter','length','cross_diameter','cross_offset','edge_chamfer','nose_chamfer'):
        v['sleeve_'+k] = float(sleeve[k])
    v['sleeve_nose_chamfer'] = effective_nose_chamfer(sleeve)
    return v

def geometry(v):
    """Shared geometry; topology selectors bind to literal resolved points."""
    out = []
    def add(c, **kw): out.append(dict(command=c, params=kw))
    add('solid.box', length='width', width='height', height='depth', corner=['-width/2','-bottom_offset',0], operation='new', body_name='Housing (appearance, approximate)', name='Housing envelope (appearance, approximate)')
    add('solid.cylinder', diameter='boss_diameter', height='total_depth-depth', base=[0,0,'depth'], axis='Z', operation='new', body_name='Collar', name='Collar')
    add('solid.cylinder', diameter='bore', height='total_depth', base=[0,0,0], axis='Z', operation='cut', targets=['Housing (appearance, approximate)','Collar'], name='Shaft bore')
    add('solid.hole', position=[0,'boss_diameter/2','total_depth-screw_offset'], direction=[0,-1,0], thread='M4', depth='(boss_diameter-bore)/2', targets=['Collar'], name='Set screw thread')
    add('solid.cylinder', diameter='pin_diameter', height='pin_length', base=[0,'pin_offset','-pin_length'], axis='Z', operation='new', body_name='Locating pin', name='Locating pin')
    add('solid.cylinder', diameter='sleeve_diameter', height='sleeve_length', base=[0,0,'total_depth-sleeve_length'], axis='Z', operation='new', body_name='Reducing sleeve', name='Reducing sleeve')
    add('solid.cylinder', diameter='sleeve_bore', height='sleeve_length', base=[0,0,'total_depth-sleeve_length'], axis='Z', operation='cut', targets=['Reducing sleeve'], name='Sleeve bore')
    add('solid.chamfer', edges=[[v['sleeve_diameter']/2,0,v['total_depth']-v['sleeve_length']]], distance='sleeve_edge_chamfer', body='Reducing sleeve', name='Sleeve rear outer chamfer')
    add('solid.chamfer', edges=[[v['sleeve_bore']/2,0,v['total_depth']-v['sleeve_length']],[v['sleeve_bore']/2,0,v['total_depth']]], distance='sleeve_edge_chamfer', body='Reducing sleeve', name='Sleeve bore chamfers')
    add('solid.chamfer', edges=[[v['sleeve_diameter']/2,0,v['total_depth']]], distance='sleeve_nose_chamfer', body='Reducing sleeve', name='Sleeve nose chamfer')
    add('solid.cylinder', diameter='sleeve_cross_diameter', height='sleeve_diameter', base=[0,'-sleeve_diameter/2','total_depth-sleeve_cross_offset'], axis='Y', operation='cut', targets=['Reducing sleeve'], name='Sleeve cross hole')
    return out
SLEEVE_FEATURES = ('Reducing sleeve','Sleeve bore','Sleeve rear outer chamfer','Sleeve bore chamfers','Sleeve nose chamfer','Sleeve cross hole')
def commands(s):
    v = values(s)
    cmds = [dict(command='parameters.add', params=dict(name=k,expression=str(n),unit='' if k=='sleeve_enabled' else 'mm')) for k,n in v.items()]
    cmds.append(dict(command='component.create',params=dict(name=s.code)))
    cmds.extend(c for c in geometry(v) if s.sleeve or c['params']['name'] not in SLEEVE_FEATURES)
    cmds += [dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=s.material)),
             dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
    return cmds

def parse_build(code):
    s = parse(code)
    return s, commands(s)

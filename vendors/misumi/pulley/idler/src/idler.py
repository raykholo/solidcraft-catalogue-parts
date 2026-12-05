"""Catalogue envelopes; tooth flanks and bearing internals are not dimensioned."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
import re

DATA = Path(__file__).resolve().parents[1] / 'data'
_ROWS=read_csv(DATA / 'sizes.csv')
SIZES = {r['code']: {k: num(v) for k, v in r.items()} for r in _ROWS}
if len(SIZES) != len(_ROWS):
    raise ValueError('Duplicate catalogue ordering code')
MESSAGE = 'Unsupported ordering code or option: select an exact catalogue row from codes.txt'
BODY = 'Idler (appearance, approximate)'
APPEARANCE = {r['name']: float(r['value']) for r in read_csv(DATA / 'appearance.csv')}

@dataclass
class Idler:
    row: dict

    def __getattr__(self, name):
        try:
            return self.row[name]
        except KeyError:
            raise AttributeError(name) from None

    @property
    def description(self):
        return f'MISUMI Economy idler {self.code}; tooth groove shape, flange section and bearing internals (appearance, approximate)'

    @property
    def material(self):
        return 'Aluminium alloy' if self.type[2] in 'AK' else 'Stainless steel' if self.type[2] == 'S' else 'Steel'

    @property
    def surface(self):
        if self.type == 'E-AKTFW': return 'Hard anodized'
        return {'A': 'Clear anodized', 'K': 'Hard anodized', 'B': 'Black oxide', 'M': 'Electroless nickel plating', 'S': 'Uncoated'}[self.type[2]]

def parse(code):
    code = code.strip().upper()
    # The printed examples alternate concatenation and a separator before the belt.
    code = re.sub(r'^(E-[A-Z]+TF)([0-9]+)-((?:S[0-9]+M|AT[0-9]+|T[0-9]+|MXL|XL|L|H)[0-9]+)$', r'\1\2\3', code)
    if code not in SIZES:
        raise ValueError(MESSAGE)
    return Idler(SIZES[code])

def geometry(v, active=0):
    """One fixed feature graph; every tooth groove has a suppression column."""
    def c(name, dia, height, base, operation):
        kw = dict(name=name, diameter=dia, height=height, base=base, axis='Z', operation=operation)
        if operation == 'new': kw['body_name'] = BODY
        else: kw['targets'] = [BODY]
        return dict(command='solid.cylinder', params=kw)
    OD,F,W,d,lip,far,A,n,ratio = (v[k] for k in ('OD','F','W','d','lip','far','A','teeth','groove_ratio'))
    cmds = [c('Idler blank',v['E'],W,[0,0,0],'new'),
            c('Tooth land',OD,A,[0,0,lip],'join'),
            c('Near flange (appearance, approximate)',F,v['flange_h'],[0,0,v['near_z']],'join'),
            c('Far flange (appearance, approximate)',F,v['flange_h'],[0,0,far],'join'),
            c('Internal clearance',v['clearance'],W,[0,0,0],'cut')]
    if not v.get('_toothed',True): cmds=[c for c in cmds if c['params']['name']!='Tooth land']
    if not v.get('_flanged',True): cmds=[c for c in cmds if 'flange (' not in c['params']['name']]
    count=int(v.get('_count',2))
    for j in range(count):
        z=v['bearing_z'+str(j+1)]
        cmds.append(c(f'Bearing seat {j+1}',v['bearing_D'],v['bearing_B'],[0,0,z],'cut'))
        name=f'Bearing {j+1} (appearance, approximate)'
        cmds.append(dict(command='solid.cylinder',params=dict(name=f'Bearing {j+1}',body_name=name,
          diameter=v['bearing_D'],height=v['bearing_B'],base=[0,0,z],axis='Z',operation='new')))
        cmds.append(dict(command='solid.cylinder',params=dict(name=f'Bearing bore {j+1}',targets=[name],
          diameter=d,height=v['bearing_B'],base=[0,0,z],axis='Z',operation='cut')))
    for i in range(active):
        angle=f'(360 deg * {i} / max({n}, 2))'
        name=f'Groove {i+1} (appearance, approximate)'
        cmds.append(c(name,f'{ratio} * {OD} / max({n}, 2)',A,
                      [f'{OD} / 2 * cos({angle})',f'{OD} / 2 * sin({angle})',lip],'cut'))
    return cmds

def bearing_count(s):
    return 2 if s.layout=='sides' or str(s.bearing).endswith('x2') else 1

def parameters(s):
    lip=(s.W-s.A)/2
    h=lip/2 if lip else s.W/2
    D=s.D or (s.OD+s.d)/2  # Flat idler bearing OD is not printed.
    count=bearing_count(s)
    z1=0 if s.layout=='sides' else s.S
    z2=s.W-s.B if s.layout=='sides' else z1+s.B
    return dict(OD=s.OD,F=s.F,E=s.E or s.OD,W=s.W,d=s.d,lip=lip,
                far=s.W-lip if lip else s.W/2,A=s.A,flange_h=h,near_z=lip-h if lip else 0,
                teeth=s.teeth or 0,groove_ratio=APPEARANCE['groove_ratio'],
                bearing_D=D,bearing_B=s.B,bearing_z1=z1,bearing_z2=z2,pair=count-1,
                clearance=s.Dh or (D+s.d)/2)


def commands(s):
    v = parameters(s)
    cmds = [dict(command='component.create', params=dict(name=s.code))] + geometry(dict({k:str(int(x)) if x == int(x) else repr(x) for k,x in v.items()},_count=bearing_count(s),_toothed=bool(s.teeth),_flanged=s.F>s.OD), s.teeth or 0)
    cmds += [dict(command='component.metadata.set', params=dict(component=s.code, part_number=s.code, description=s.description, material=s.material+'; '+s.surface)),
             dict(command='document.metadata.set', params=dict(values=dict(part_number=s.code, description=s.description)))]
    return cmds

def parse_build(code):
    s = parse(code)
    return s, commands(s)

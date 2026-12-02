"""MISUMI Economy coupling geometry, read exclusively from cited CSV tables.

The Python and parametric forms use the same parameter-driven feature plan.
Unprinted slot widths, hub divisions and internal shapes are appearance only.
"""
from pathlib import Path
from dataclasses import dataclass
import math,re
from runtime.table import read_csv
from runtime.expr import text
from runtime.parametric.build import Unit
DATA=Path(__file__).resolve().parents[1]/'data'
ROWS=read_csv(DATA/'sizes.csv')
FAMILY=ROWS[0]['family']
APP={r['name']:float(r['value']) for r in read_csv(DATA/'appearance.csv')}
CLAMPS=read_csv(DATA/'clamps.csv') if (DATA/'clamps.csv').exists() else []
THREAD_SIZES=sorted({float(r['M'][1:]) for r in ROWS+CLAMPS if r.get('M')} | {float(m) for r in CLAMPS for m in r.get('alternatives','').split()})
MAX_SCREWS=max((int(r.get('quantity') or 1) for r in ROWS))
class CodeError(ValueError):
    """A selection or ordering grammar is not in the published catalogue."""
class NotModelled(CodeError):
    """An explicitly unsupported ordering alteration."""
@dataclass
class Part:
    code: str
    row: dict
    d1: float
    d2: float
    @property
    def D(self):return float(self.row.get('D1') or self.row['D'])
    @property
    def L(self):return float(self.row.get('W') or self.row['L'])
    @property
    def material(self):return 'S45C; no surface treatment' if FAMILY=='keyless-bushing' else 'Aluminum alloy; clear anodized'
    @property
    def description(self):
        return ('MISUMI Economy '+self.code+'; catalogue nominal dimensions; '+
                ('stainless steel discs' if FAMILY=='disc' else 'PA66 spacer' if FAMILY=='oldham' else 'polyurethane spacer' if FAMILY=='jaw' else 'mechanical lock' if FAMILY=='keyless-bushing' else 'slit coupling')+
                '; slots, internal geometry, screw seats and screw shapes (appearance, approximate). Nominal bores; published fits and operating ratings are not simulated. '+ '; '.join(k+'='+str(self.row[k]) for k in ('L1','L2','L3','B','screw_length','M') if self.row.get(k)))

def row_code(r):
    if r.get('d'):return r['type']+r['d']
    return r['type']+r['D']+(('L'+r['L']) if FAMILY in ('oldham','jaw') else '')

def parse(raw):
    c=raw.strip().upper()
    if re.search(r'-(?:LK|RK)',c):raise NotModelled('Unsupported option: keyway alterations are not modelled')
    for r in ROWS:
        prefix=row_code(r)
        if r.get('d') and c==prefix:return Part(c,r,float(r['d']),float(r['d']))
        if not r.get('d') and c.startswith(prefix+'-'):
            fields=c[len(prefix)+1:].split('-')
            if len(fields)!=2 or any(not re.fullmatch(r'\d+(?:\.\d+)?',s) for s in fields):raise CodeError('Invalid ordering grammar or unsupported option; expected type/size-d1-d2')
            a,b=map(float,fields)
            if a>b:raise CodeError('Catalogue requires d1 <= d2')
            allowed=set(map(float,r['bores'].split()))
            if a not in allowed or b not in allowed:raise CodeError('Bore combination is not published for this size')
            return Part(c,r,a,b)
    raise CodeError('No published size or invalid ordering grammar')

def values(p):
    r=p.row;D=float(r['D']);L=float(r['L']);clamp=int(r['clamp'])
    v=dict(od=D,length=L,left=p.d1,right=p.d2,hub=float(r.get('LF') or L*APP['hub_fraction']),midbore=float(r.get('d3') or max(p.d1,p.d2)),midod=D*APP['insert_diameter_ratio'],midlen=float(r.get('LP') or L*APP['insert_length_ratio']),offset_left=float(r.get('A') or (D+p.d1)*APP['clamp_radius_ratio']),offset_right=float(r.get('A') or (D+p.d2)*APP['clamp_radius_ratio']),f=float(r.get('F') or 0),m_left=float((r.get('M') or 'M1')[1:]),m_right=float((r.get('M') or 'M1')[1:]),clamp=clamp,extra=int(FAMILY=='oldham' and D>=50 and clamp),slot=APP['slot_width'],count=1,screw_length=1,body_length=L,flange_length=1,sleeve_length=1,flange_dia=D,head_height=1,engagement=1)
    v.update({k:APP[k] for k in ['flexure_first_ratio', 'flexure_pitch_ratio', 'flexure_depth_ratio', 'flexure_count', 'neck_ratio', 'head_diameter_ratio', 'head_clearance_ratio', 'slit_length_ratio']})
    if FAMILY=='disc':
        if not r.get('LP'):v['midlen']=L-2*v['hub']
        # Single-disc packs fill the separation; double-disc packs flank LP.
        v['midod']=D*APP['disc_diameter_ratio']
    if FAMILY=='jaw' and clamp:
        cr=next(x for x in CLAMPS if float(x['D'])==D and float(x['L'])==L)
        # The table lists alternatives without a bore-to-thread mapping.
        # Render the first published alternative; this assignment is appearance only.
        v['m_left']=v['m_right']=float(cr['alternatives'].split()[0])
    if FAMILY=='slit' and clamp:
        for side,bore in [('left',p.d1),('right',p.d2)]:
            cr=next(x for x in CLAMPS if float(x['D'])==D and float(x['lo'])<=bore<=float(x['hi']))
            v['m_'+side]=float(cr['M'][1:]);v['offset_'+side]=float(cr['G'])
    if FAMILY=='keyless-bushing':
        body=float(r['L3']);v.update(length=float(r['W']),body_length=body,flange_dia=float(r['D1']),flange_length=body-float(r['L1']),sleeve_length=float(r.get('L2') or r['B']),head_height=float(r['W'])-body,count=int(r['quantity']),screw_length=float(r['screw_length']),engagement=float(r.get('B') or r['L2']))
        if r['type']=='E-MCZ':
            v['flange_length']=body-max(float(r['L1']),float(r['L2']));v['sleeve_length']=min(float(r['L1']),float(r['L2']))
        # Straight types have no separate flange: the face ring ends at L1-B.
        if r['type'] in ('E-MLA','E-MLAT'):v['flange_length']=float(r['L1'])-float(r['B'])
    return v

def c(command,**params):return dict(command=command,params=params)
def plan():
    """Units with stable feature/body names, independent of the chosen size."""
    units=[]
    def unit(cmds,names=(),temp=False):units.append(Unit(cmds,list(names),temp))
    def cyl(name,d,h,z,op='new',body=None,target=None):
        kw=dict(diameter=d,height=h,base=[0,0,z],axis='Z',operation=op,name=name)
        if body:kw['body_name']=body
        if target:kw['targets']=[target]
        return c('solid.cylinder',**kw)
    def ring(body,d,h,z,bore):
        unit([cyl(body,d,h,z,body=body),cyl(body+' bore',bore,h,z,op='cut',target=body)])
    if FAMILY=='keyless-bushing':
        # Three non-overlapping radial regions. Only their printed axial
        # lengths and outer mounting diameters are guaranteed; taper radii are
        # appearance. This exposes B/L1/L2 as independently measurable faces.
        ring('Inner sleeve','(left + od) / 2','engagement','body_length - engagement','left')
        ring('Sleeve','od','sleeve_length','body_length - sleeve_length','(left + od) / 2')
        ring('Front ring','flange_dia','flange_length','0','left')
        # Neck connects the flange and outer sleeve across the L1/L2 interval.
        unit([cyl('Neck','od * neck_ratio','body_length - sleeve_length - flange_length','flange_length',body='Neck'),cyl('Neck bore','(left + od) / 2','body_length - sleeve_length - flange_length','flange_length',op='cut',target='Neck')],['Neck','Neck bore'],True)
        for i in range(MAX_SCREWS):
            nm=f'Clamp screw {i+1} (appearance, approximate)'
            angle=f'2 * pi * {i} / count'
            x=f'(left + flange_dia) / 4 * cos({angle})';y=f'(left + flange_dia) / 4 * sin({angle})'
            unit([c('solid.cylinder',name=nm,diameter='min(m_left * head_diameter_ratio, (flange_dia - left) / 2 * head_clearance_ratio)',height='head_height',base=[x,y,'-head_height'],axis='Z',operation='new',body_name=nm),c('solid.cylinder',name=f'Supplied screw shank {i+1}',diameter='m_left',height='screw_length',base=[x,y,0],axis='Z',operation='new',body_name=f'Supplied screw shank {i+1}')], [nm,f'Supplied screw shank {i+1}'])
        return units
    if FAMILY=='slit':
        ring('Coupling','od','length','0','left')
        unit([cyl('Right bore','right','length / 2','length / 2',op='cut',target='Coupling')])
        for i in range(int(APP['flexure_count'])):
            unit([c('solid.box',name=f'Flexure slot {i+1} (appearance, approximate)',length='od',width='od * flexure_depth_ratio',height='slot',corner=['-od / 2','-od / 2' if i%2==0 else 'od * (0.5 - flexure_depth_ratio)',f'length * (flexure_first_ratio + {i} * flexure_pitch_ratio)'],operation='cut',targets=['Coupling'])])
        bodies=['Coupling','Coupling']
    else:
        ring('Left hub','od','hub','0','left')
        ring('Right hub','od','hub','length - hub','right')
        ring('Spacer (appearance, approximate)','midod','midlen','(length - midlen) / 2','midbore')
        if FAMILY=='disc':
            for name,z in [('Left disc pack','hub'),('Right disc pack','(length + midlen) / 2')]:
                unit([cyl(name+' (appearance, approximate)','midod','(length - 2 * hub - midlen) / 2',z,body=name+' (appearance, approximate)'),cyl(name+' bore','midbore','(length - 2 * hub - midlen) / 2',z,op='cut',target=name+' (appearance, approximate)')],[name+' (appearance, approximate)',name+' bore'],True)
        bodies=['Left hub','Right hub']
    for side,body,z in [('left',bodies[0],'f'),('right',bodies[1],'length - f')]:
        # Clamp slits are not dimensioned; suppress for set-screw variants.
        nm=side+' clamp slit (appearance, approximate)'
        unit([c('solid.box',name=nm,length='slot',width='od / 2 + slot',height='hub' if FAMILY!='slit' else 'length * slit_length_ratio',corner=['-slot / 2','-od / 2','0' if side=='left' else 'length - hub' if FAMILY!='slit' else 'length * (1 - slit_length_ratio)'],operation='cut',targets=[body])],[nm],True)
        for m in THREAD_SIZES:
            for kind in ['clamp','set X','set Y','extra']:
                nm=f'{side} {kind} M{m:g}'
                off=f'offset_{side}'
                pos=[f'sqrt(od * od / 4 - {off} * {off})',f'-{off}',z]
                direction=[-1,0,0]
                if kind=='set X':pos=['od / 2',0,z]
                if kind=='set Y':pos=[0,'od / 2',z];direction=[0,-1,0]
                if kind=='extra':pos=[f'sqrt(od * od / 4 - {off} * {off})',off,z]
                unit([c('solid.hole',name=nm,position=pos,direction=direction,thread=f'M{m:g}',targets=[body])],[nm],True)
    return units

def suppressed(v):
    off=set()
    if FAMILY=='keyless-bushing':
        return {f'Clamp screw {i+1} (appearance, approximate)' for i in range(int(v['count']),MAX_SCREWS)} | {f'Supplied screw shank {i+1}' for i in range(int(v['count']),MAX_SCREWS)} | ({'Neck','Neck bore'} if v['body_length']-v['sleeve_length']-v['flange_length'] < 1e-7 else set())
    if FAMILY=='disc' and v['length']-2*v['hub']-v['midlen']<1e-7:
        off|={'Left disc pack (appearance, approximate)','Right disc pack (appearance, approximate)','Left disc pack bore','Right disc pack bore'}
    for side in ['left','right']:
        if not v['clamp']:off.add(side+' clamp slit (appearance, approximate)')
        for m in THREAD_SIZES:
            for kind in ['clamp','set X','set Y','extra']:
                live=m==v['m_'+side] and ((kind=='clamp' and v['clamp']) or (kind.startswith('set') and not v['clamp']) or (kind=='extra' and v['extra']))
                if not live:off.add(f'{side} {kind} M{m:g}')
    return off

def commands(p):
    v=values(p);out=[c('component.create',name=p.code)]+[c('parameters.add',name=k,expression=text(x),unit='' if k in ('clamp','extra','count','flexure_count') or k.endswith('_ratio') else 'mm') for k,x in v.items()]
    off=suppressed(v)
    for u in plan():
        # Disabled alternatives need not be evaluated by the direct Python builder.
        if u.names and all(n in off for n in u.names):continue
        out.extend(u.cmds)
    out.extend([c('component.metadata.set',component=p.code,part_number=p.code,description=p.description,material=p.material),c('document.metadata.set',values=dict(part_number=p.code,description=p.description))])
    return out

def parse_build(code):
    p=parse(code);return p,commands(p)

"""Catalogue-only sprockets; roller seating circles derived from pitch and roller diameter."""
from dataclasses import dataclass
from pathlib import Path
import math
from runtime.table import read_csv
DATA = Path(__file__).resolve().parent.parent / 'data'
SIZES = {r['code']: r for r in read_csv(DATA / 'sizes.csv')}
KEYS = {(r['family'],r['D']):r for r in read_csv(DATA / 'keyways.csv')}
GEOMETRY = {r['family']:r for r in read_csv(DATA / 'geometry.csv')}
APPEARANCE = {r['name']:float(r['value']) for r in read_csv(DATA / 'appearance.csv')}
APPX = '(appearance, approximate)'
REFUSAL = 'Unsupported ordering combination: choose a published C-SPA/C-SPB B-hub row and its S/N bore option'
class CodeError(ValueError): pass
@dataclass
class Sprocket:
    code: str
    row: dict
    @property
    def description(self):
        return f'MISUMI Economy sprocket {self.code}; S45C equivalent; nominal bore; tooth flanks, edge breaks and screw depth (appearance, approximate).'
    @property
    def values(self):
        r=self.row
        v={k:float(r[k]) for k in ('teeth','Dp','Do','H','L','ell','pitch','roller','thickness','GD','relief_width')}
        v['tap_angle_deg']=float(GEOMETRY[r['family']]['tap_angle_deg'])
        v['bore']=float(r['D'].replace('K','')); v['keyed']=int(r['spec']=='N')
        k=KEYS.get((r['family'],r['D']))
        v['tap_z']=v['L']-v['ell'] if v['ell'] else (v['L']+v['thickness'])/2
        v.update(b2=float(k['b2']) if k else APPEARANCE['key_width'], t2=float(k['t2']) if k else APPEARANCE['key_depth'], msize=float(k['M']) if k else APPEARANCE['tap_size'])
        return v

def parse(code):
    c=code.strip().upper()
    if c not in SIZES: raise CodeError(REFUSAL)
    return Sprocket(c,SIZES[c])

def commands(s, parametric=False):
    v=s.values; cmds=[]
    def add(c,**p): cmds.append({'command':c,'params':p})
    def expr(e):
        if parametric:return e
        return eval(e,{'__builtins__':{}},dict(v,sin=math.sin,cos=math.cos,pi=math.pi,sqrt=math.sqrt))
    body='Sprocket' if parametric else s.code
    add('component.create',name='Sprocket' if parametric else s.code)
    def cyl(name,d,h,z,op='cut',base=None):
        p=dict(diameter=expr(d),height=expr(h),base=base or [0,0,expr(z)],axis='Z',operation=op,name=name)
        if op=='new':p['body_name']=body
        else:p['targets']=[body]
        add('solid.cylinder',**p)
    cyl('Toothed plate '+APPX,'Do','thickness','0','new')
    # Seat-circle centres lie on the theoretical pitch circle p / (2 sin(pi/T)).
    # Flank blending is not specified by these catalogue pages.
    for i in range(35):
        if not parametric and i>=v['teeth']:continue
        a=f'2*pi*{i}/teeth'
        base=[expr(f'pitch/(2*sin(pi/teeth))*cos({a})'),expr(f'pitch/(2*sin(pi/teeth))*sin({a})'),0]
        cyl(f'Seat{i} '+APPX,'roller','thickness','0',base=base)
        if parametric and i>=v['teeth']:add('timeline.suppress',feature=f'Seat{i} '+APPX,suppressed=True)
        # Open the seat to the outside. The tangential sides meet the roller
        # circle at its pitch-circle centre; their continuation is appearance.
        add('sketch.create',plane='XY',name=f'Flank sketch {i}')
        points=[]
        for rad,side in [('pitch/(2*sin(pi/teeth))',-1),('Do',-1),('Do',1),('pitch/(2*sin(pi/teeth))',1)]:
            points.append([expr(f'({rad})*cos({a})-({side}*roller/2)*sin({a})'),expr(f'({rad})*sin({a})+({side}*roller/2)*cos({a})')])
        add('sketch.line',points=points,closed=True)
        add('sketch.finish')
        add('solid.extrude',distance=expr('thickness'),operation='cut',targets=[body],name=f'Flank{i} '+APPX)
        if parametric and i>=v['teeth']:add('timeline.suppress',feature=f'Flank{i} '+APPX,suppressed=True)
    # Starred width starts at the rear plate face, toward the hub end.
    cyl('Hub neck','GD','relief_width','thickness','join')
    cyl('Hub','H','L-thickness-relief_width','thickness+relief_width','join')
    cyl('Bore','bore','L','0')
    if parametric or v['keyed']:
        add('solid.box',length=expr('b2'),width=expr('bore/2+t2'),height=expr('L'),corner=[expr('-b2/2'),0,0],operation='cut',targets=[body],name='Keyway')
        if parametric and not v['keyed']:add('timeline.suppress',feature='Keyway',suppressed=True)
        # ell is the end-to-tap-centre distance. Where omitted, mid-hub is appearance.
        z= 'tap_z'
        for m in (4,5,6,8,10):
            if not parametric and m!=v['msize']:continue
            for j in range(2):
                a=f'(pi/2-{j}*tap_angle_deg*pi/180)'
                add('solid.hole',position=[expr(f'H/2*cos({a})'),expr(f'H/2*sin({a})'),expr(z)],direction=[expr(f'-cos({a})'),expr(f'-sin({a})'),0],thread=f'M{m}',depth=expr('(H-bore)/2+1'),targets=[body],name=f'Tap{m}_{j} '+APPX)
                if parametric:add('timeline.suppress',feature=f'Tap{m}_{j} '+APPX,suppressed=True)
    if not parametric:
        add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material='S45C equivalent')
        add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return cmds

def parse_build(code):
    s=parse(code);return s,commands(s)

"""Ordering and native profile construction shared by locating-pin families.

The per-family tables own all catalogue dimensions and allowed combinations.
Unlabelled reliefs, tool terminations and centering holes are appearance only.
"""
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
import math
import re
from runtime.table import read_csv

DIMENSIONS = ('D','P','L','B','E','A','R','C','M','ML','depth','H','T','W','d','d1','h','F','G','PCD','S1','S2','fixing','notch_angle','W_small','thread_ratio','flank_angle')

class CodeError(ValueError):
    """A catalogue ordering constraint failed."""

@dataclass
class Pin:
    code: str
    row: dict
    values: dict
    directory: Path
    def __getattr__(self, key):
        if key in self.values: return self.values[key]
        raise AttributeError(key)
    def tolerance_text(self, field):
        cls=self.row['dtol' if field=='D' else 'ptol']
        fits=self.directory/'data/fits.csv'
        if fits.exists():
            for r in read_csv(fits):
                if r['class']==cls and float(r['min'])<=self.values[field]<=float(r['max']):
                    return cls+f" {float(r['upper']):+.3f}/{float(r['lower']):+.3f} mm"
        key=cls[0].upper()
        for r in read_csv(self.directory/'data/tolerances.csv'):
            if (len(cls)==1 or cls.endswith('7')) and r['key'].startswith(key) and float(r['min'])<=self.values[field]<=float(r['max']):
                return cls+f" {float(r['upper']):+.3f}/{float(r['lower']):+.3f} mm"
        return cls
    @property
    def description(self):
        dims='; '.join(f'{n}{v:g}' for n,v in self.values.items() if v)
        return f"MISUMI {self.directory.name}; {dims}; {self.row['material']}; {self.row['surface']}; {self.row['hardness']}; D tolerance {self.tolerance_text('D')}; P tolerance {self.tolerance_text('P')}; reliefs and centering holes omitted (appearance, approximate)"

class Catalogue:
    def __init__(self, directory):
        self.directory=Path(directory)
        self.rows={r['key']:r for r in read_csv(self.directory/'data'/'sizes.csv')}
    def parse(self, code):
        code=code.strip().upper()
        m=re.fullmatch(r'([A-Z-]+)(\d+T?)((?:-[A-Z0-9.]+)*)',code)
        if not m: raise CodeError('Expected a catalogue prefix, size and ordered dimension options')
        prefix,size,tail=m.groups()
        key=prefix+size
        if key not in self.rows: raise CodeError('Unsupported catalogue type, shape, tolerance or size combination')
        r=self.rows[key]; order=r['order'].split('|') if r['order'] else []
        tokens=tail[1:].split('-') if tail else []
        if len(tokens)!=len(order): raise CodeError('Required options in order: '+', '.join(order))
        v={n:float(r.get(n) or 0) for n in DIMENSIONS}
        v['fixing']=0.0
        for name,token in zip(order,tokens):
            if name=='position':
                if token not in ('X','Y'): raise CodeError('Fixing position must be X or Y')
                v['fixing']=float(token=='Y');continue
            arg=token[len(name):] if name not in ('number','length') and token.startswith(name) else token if name in ('number','length') else ''
            if not re.fullmatch(r'\d+(?:\.\d+)?',arg): raise CodeError('Expected numeric option '+name)
            x=Decimal(arg); field='P' if name=='number' else 'L' if name=='length' else name
            allowed=r.get('length_values','') if name=='length' else r.get(field+'_values','')
            if allowed:
                if x not in [Decimal(a) for a in allowed.split('|')]: raise CodeError(field+' is not a listed catalogue choice')
            else:
                if x<Decimal(r[field+'_min']) or r.get(field+'_max') and x>Decimal(r[field+'_max']): raise CodeError(field+' is outside the catalogue range')
                step=Decimal(r[field+'_step'])
                if step and x%step: raise CodeError(field+' must use the catalogue increment')
            v[field]=float(x)
        if r['tip']=='taper' and v['E'] and v['P']-2*v['E']*math.tan(math.radians(v['A']))<float(r['tip_min']):
            raise CodeError('P - 2 E tan A must be at least '+f"{float(r['tip_min']):g}"+' mm')
        if r['tip']=='round-taper' and r.get('radius_bands'):
            band=next((x.split(':') for x in r['radius_bands'].split(';') if float(x.split(':')[0])<=v['P']<=float(x.split(':')[1])),None)
            if band is None or not float(band[2])<=v['E']<=float(band[3]) or v['R'] not in [float(x) for x in band[4].split('|')]:
                raise CodeError('E and R must satisfy the P-dependent catalogue table')
        if r['tip']=='cap' and v['R']<v['P']/2: raise CodeError('R must be at least P/2')
        if r['tip']=='round-cone' and v['R']>v['P']/2: raise CodeError('R must be at most P/2')
        if r['tip']=='truncated' and v['G']>v['P']: raise CodeError('G must be at most P')
        if r['mount']=='screw-z' and v['G']>=v['P']: raise CodeError('G must be smaller than P')
        if r.get('polished_min') and v['P']<float(r['polished_min']): raise CodeError('Polished type requires P at least '+r['polished_min'])
        if r.get('C_short') and v['L']<v['D']:v['C']=float(r['C_short'])
        if r['mount']=='threaded-hex': v['ML']=v['thread_ratio']*v['M']
        return Pin(code,r,v,self.directory)
    def parse_build(self, code):
        s=self.parse(code)
        return s,commands(s)

def bounded(a,b,upper=False):
    from .expressions import Expression
    value=min(float(a),float(b)) if upper else max(float(a),float(b))
    if isinstance(a,Expression) or isinstance(b,Expression):
        left=a.text if isinstance(a,Expression) else str(a)
        right=b.text if isinstance(b,Expression) else str(b)
        return Expression(('min' if upper else 'max')+'('+left+','+right+')',value)
    return value

def profile(s):
    """Upper half of the axisymmetric drawing; arcs are true circular arcs."""
    v=s.values; d,p,l,b,e,a,r,c=(v[k] for k in ('D','P','L','B','E','A','R','C'))
    shoulder=v['T']; h=v['H']; tip=s.row['tip']; mount=s.row['mount']
    # Straight families use L as the cylinder length, with no second barrel B.
    straight=s.row['head']=='straight'
    if straight: p=d; b=0
    if d==0: d=p
    x=l+shoulder+b
    if not l:
        pts=[[0,0],[0,p/2-c],[c,p/2]] if c else [[0,0],[0,p/2]]
    else:
        pts=[[0,0],[0,d/2-c],[c,d/2],[l,d/2]] if c and l>c else [[0,0],[0,d/2],[l,d/2]]
    if shoulder:
        pts += [[l,h/2],[l+shoulder,h/2],[l+shoulder,p/2]]
    elif not straight and l: pts += [[l,p/2]]
    if x!=l+shoulder: pts.append([x,p/2])
    arc=None
    if tip=='taper':
        pts += [[x+e,p/2-e*math.tan(math.radians(a))],[x+e,0]]
    elif tip in ('sphere','cap'):
        r=p/2 if tip=='sphere' else bounded(r,p/2)
        sag=r-math.sqrt(max(0,r*r-p*p/4)); end=x+sag
        cx=end-r
        start_angle=math.atan2(p/2,x-cx)
        mid=start_angle/2
        arc=([x,p/2],[cx+r*math.cos(mid),r*math.sin(mid)],[end,0])
    elif tip=='round-taper':
        # Circular flank tangent to the cylindrical head at x, radius R.
        # E fixes the axial endpoint; its radius follows the printed R and E.
        r=bounded(r,e)
        tipr=p/2-r+math.sqrt(max(0,r*r-e*e))
        theta=math.asin(e/r)
        arc=([x,p/2],[x+r*math.sin(theta/2),p/2-r+r*math.cos(theta/2)],[x+e,tipr])
    elif tip=='truncated':
        e=(p-v['G'])/(2*math.tan(math.radians(a)))
        pts += [[x+e,v['G']/2],[x+e,0]]
    elif tip=='round-cone':
        r=bounded(r,p/2,upper=True)
        theta=math.radians(a)
        end=x+p/2/math.tan(theta)+r-r/math.sin(theta)
        cx=end-r
        ax=cx+r*math.sin(theta); ay=r*math.cos(theta)
        pts.append([ax,ay])
        mid=(math.radians(90)-theta)/2
        if r: arc=([ax,ay],[cx+r*math.cos(mid),r*math.sin(mid)],[end,0])
    else:
        if mount=='eccentric' and c:
            pts[-1:]=[[x-c,p/2],[x,p/2-c]]
        elif c and b:
            pts[-1:]=[[x-c,p/2],[x,p/2-c]]
        pts += [[x,0]]
    if arc:
        if pts[-1]!=arc[0]: pts.append(arc[0])
    return pts,arc

def commands(s):
    cmds=[]
    def add(command,**params): cmds.append({'command':command,'params':params})
    add('component.create',name=s.code)
    pts,arc=profile(s)
    # Adjacent duplicate vertices arise legitimately at a zero-length shoulder.
    clean=[]
    for pt in pts:
        if not clean or pt!=clean[-1]: clean.append(pt)
    add('sketch.create',plane='XY',name='Profile')
    add('sketch.line',points=clean,closed=arc is None)
    if arc:
        add('sketch.arc.three_point',start=arc[0],through=arc[1],end=arc[2])
        last=arc[2]
        if last[1]: add('sketch.line',points=[last,[last[0],0],[0,0]])
        else: add('sketch.line',points=[last,[0,0]])
    add('sketch.finish')
    add('solid.revolve',axis='x',name='Pin',body_name=s.code)
    if s.row['mount']=='tapped':
        add('solid.hole',position=[0,0,0],thread=f'M{s.M:g}',depth=s.depth,targets=[s.code],name='Catalogue tap')
    if s.row['mount'] in ('threaded','fully-threaded','threaded-hex'):
        length=s.ML
        add('solid.cylinder',diameter=s.M,height=length,base=[-length,0,0],axis='X',operation='join',targets=[s.code],name='Threaded stem')
        add('solid.thread',face=[-length/2,s.M/2,0],designation=f'M{s.M:g}',extent='length',length=length,from_=[-length,s.M/2,0],name='External thread')
        # The command's JSON field is named `from`.
        cmds[-1]['params']['from']=cmds[-1]['params'].pop('from_')
    if s.row['mount']=='threaded-hex':
        end=s.L+s.B+s.E
        af=s.S2 if s.M>=6 else s.S1
        radius=af/math.sqrt(3)
        poly=[[radius*math.cos(k*math.pi/3),radius*math.sin(k*math.pi/3)] for k in range(6)]
        add('sketch.create',plane={'origin':[end-s.depth,0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name='Catalogue hex socket')
        add('sketch.line',points=poly,closed=True);add('sketch.finish')
        add('solid.extrude',distance=s.depth,operation='cut',targets=[s.code],name='Hex socket')
    if s.row['mount']=='eccentric':
        add('solid.cylinder',diameter=s.d,height=s.L+2,base=[-1,-s.G,0],axis='X',operation='cut',targets=[s.code],name='Eccentric clearance')
        add('solid.cylinder',diameter=s.d1,height=s.h,base=[0,-s.G,0],axis='X',operation='cut',targets=[s.code],name='Eccentric counterbore')
    if s.row['mount']=='notched':
        big=max(s.D,s.P)*3
        cut=[[0,s.D/2-s.H+(s.L-s.G)*math.tan(math.radians(s.notch_angle))],[s.L-s.G,s.D/2-s.H],[s.L-s.G,big],[0,big]]
        angle=math.radians(s.fixing*90)
        add('sketch.create',plane={'origin':[0,big/2*math.sin(angle),-big/2*math.cos(angle)],'x_dir':[1,0,0],'y_dir':[0,math.cos(angle),math.sin(angle)]},name='Catalogue mounting notch')
        add('sketch.line',points=cut,closed=True);add('sketch.finish')
        add('solid.extrude',distance=big,operation='cut',targets=[s.code],name='Mounting notch')
    if s.row['mount'].startswith('flange-'):
        for yy,zz in ([(0,s.PCD/2),(0,-s.PCD/2)] if s.row['mount']=='flange-compact' else [(0,s.PCD/2),(0,-s.PCD/2),(s.PCD/2,0),(-s.PCD/2,0)]):
            add('solid.cylinder',diameter=s.d,height=s.T,base=[s.L,yy,zz],axis='X',operation='cut',targets=[s.code],name='Flange clearance')
            add('solid.cylinder',diameter=s.d1,height=s.h,base=[s.L+s.T-s.h,yy,zz],axis='X',operation='cut',targets=[s.code],name='Flange counterbore')
        if s.row['mount']=='flange-compact' and s.G:
            big=s.H*2
            for sign in [-1,1]:
                add('solid.box',length=s.T,width=big,height=big,corner=[s.L,s.G/2 if sign>0 else -s.G/2-big,-big/2],operation='cut',targets=[s.code],name='Compact flange flat')
    if s.row['mount'] in ('screw','screw-z'):
        extent=max(pt[0] for pt in clean)+(s.E if arc else 0)
        add('solid.cylinder',diameter=s.d,height=extent+2,base=[-1,0,0],axis='X',operation='cut',targets=[s.code],name='Bolt clearance')
        add('solid.cylinder',diameter=s.d1,height=s.h,base=[extent-s.h,0,0],axis='X',operation='cut',targets=[s.code],name='Counterbore')
    if s.row['shape']=='diamond':
        # Four 60-degree flanks; W is explicitly reference-only in the catalogue.
        # These cuts are appearance and are never used as a dimension assertion.
        x0=s.L+s.T; end=max(pt[0] for pt in clean)+(s.E if arc else 0)
        big=max(s.D,s.P)*3
        for sign in [-1,1]:
            for angle in [-s.flank_angle/2,s.flank_angle/2]:
                # A cutting prism outside n dot (y,z) = W/2*cos(30).
                t=math.radians(angle); ny=sign*math.cos(t); nz=math.sin(t)
                distance=(s.W_small if s.row['mount']=='notched' and s.D>=s.P else s.W if s.W else s.P/2)/2*math.cos(math.radians(s.flank_angle/2))
                coords=[]
                for u,w in [(distance,-big),(distance,big),(big,big),(big,-big)]:
                    coords.append([ny*u-nz*w,nz*u+ny*w])
                add('sketch.create',plane={'origin':[x0,0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name='Diamond flank (appearance, approximate)')
                add('sketch.line',points=coords,closed=True); add('sketch.finish')
                add('solid.extrude',distance=end-x0,operation='cut',targets=[s.code],name='Diamond cut (appearance, approximate)')
    add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material=s.row['material'])
    add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return cmds

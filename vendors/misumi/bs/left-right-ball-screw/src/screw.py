"""Table-driven MISUMI ball screws; dimensions are exclusively catalogue rows."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
from runtime.table import read_csv, num

class CodeError(ValueError):
    """Unsupported or invalid catalogue ordering code."""

DATA = Path(__file__).resolve().parent.parent / 'data'
TABLE = [{k: num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')]

@dataclass
class Screw:
    code: str
    L: int
    row: dict
    reverse: bool = False

    @property
    def description(self):
        return f"MISUMI {self.row['type']}, shaft {self.row['D']} mm, lead {self.row['lead']} mm; nominal catalogue geometry"


def parse(code):
    code=code.strip().upper()
    m=re.fullmatch(r'(C-TBS[EB]|C-KBS|E-KBS|E-KLR)(\d{2})(\d{2})-(\d+)(.*)',code)
    if not m:
        raise CodeError('Expected TYPE followed by two-digit shaft size, two-digit lead and -integer length')
    typ,size,lead,L,tail=m.groups()
    row=next((r for r in TABLE if (r['type'],r['size'],r['lead'])==(typ,int(size),int(lead))),None)
    if row is None:
        raise CodeError('Shaft size / lead / machining type is not in this family catalogue table')
    if tail not in ('', '-RLC') or typ.startswith('C-TBS') and tail:
        raise CodeError('Unsupported alteration; only RLC nut reversal is supported for precision screws')
    if not row['lmin']<=int(L)<=row['lmax']:
        raise CodeError(f"Length must be {row['lmin']}..{row['lmax']} mm in 1 mm increments")
    if typ!='E-KLR' and int(L)-row['support_L']-row['fixed_L']-row['tip_L']<=row['nut_length']:
        raise CodeError('Nut movement range must exceed full nut length')
    return Screw(code,int(L),row,tail == '-RLC')


def commands(s):
    r=s.row; L=s.L; cmds=[]
    def add(c,**p):cmds.append(dict(command=c,params=p))
    def cyl(name,D,x,h,op='new',target=None,y=0,z=0):
        p=dict(diameter=D,height=h,base=[x,y,z],axis='X',operation=op,name=name)
        if op=='new':p['body_name']=target or name
        else:p['targets']=[target]
        add('solid.cylinder',**p)
    add('component.create',name=s.code)
    shaft=s.code+' shaft'
    start=r['support_L']; end=L-r['fixed_L']-r['tip_L']-r['step_L']
    # A single revolved profile retains the dimensioned journal and groove shoulders.
    segments=[]
    if start:
        gend=r['groove_end']; gstart=gend-r['groove_W']
        segments.extend([(0,gstart,r['support_D']), (gstart,gend,r['groove_D']), (gend,start,r['support_D'])])
    segments.append((start,end,r['D']))
    pos=end
    if r['step_L']:
        segments.append((pos,pos+r['step_L'],r['step_D']));pos+=r['step_L']
    segments.extend([(pos,L-r['tip_L'],r['fixed_D']), (L-r['tip_L'],L,r['tip_D'])])
    points=[[0,0]]
    for i,(a,b,diam) in enumerate(segments):
        # Grooves retain square shoulders. The printed C applies to the larger shoulder.
        c=r['shaft_C'] if i>=3 or not start else 0
        before=segments[i-1][2]/2 if i else 0
        after=segments[i+1][2]/2 if i+1<len(segments) else 0
        left=min(c,max(0,diam/2-before))
        right=min(c,max(0,diam/2-after))
        points.extend([[a,diam/2-left],[a+left,diam/2],[b-right,diam/2],[b,diam/2-right]])
    points=[p for i,p in enumerate(points) if not i or p!=points[i-1]]
    points.append([L,0])
    add('sketch.create',plane='XY',name='Shaft profile')
    add('sketch.line',points=points,closed=True)
    add('sketch.finish')
    add('solid.revolve',axis='x',name='Shaft',body_name=shaft)
    for x,h,w,diam in ([(end+r['step_L']-r['flat_L'],r['flat_L'],r['flat_W'],r['step_D'])] if r['step_L'] else [] ) + ([(start+(end-start)/2-r['center_L']/2,r['center_L'],r['center_W'],r['D'])] if r['center_L'] else []):
        for sign in [-1,1]:
            y=w/2 if sign>0 else -diam
            add('solid.box',length=h,width=diam-w/2,height=2*diam,corner=[x,y,-diam],operation='cut',targets=[shaft],name='Wrench flat')
    # S339 p.339: M3x0.5 over 6 mm on the fixed journal. Select the
    # finished shaft face after wrench cuts, which can invalidate thread references.
    # Cosmetic ISO thread preserves the nominal catalogue journal surface.
    tx=L-r['tip_L']-r['thread_L']
    add('solid.thread',face=[tx+r['thread_L']/2,r['fixed_D']/2,0],designation=f"M{r['fixed_D']:g}x{r['thread_pitch']:g}",extent='length',length=r['thread_L'],**{'from':[tx,r['fixed_D']/2,0]},name='Fixed journal thread')
    if r['collar_L']:
        name=s.code+' collar'
        cx=L-r['tip_L']-r['fixed_L']
        cyl('Accessory collar',r['collar_D'],cx,r['collar_L'],target=name)
        cyl('Collar bore',r['collar_bore'],cx,r['collar_L'],'cut',name)
    # Nut positions are illustration choices inside each available travel interval.
    count=2 if r['type']=='E-KLR' else 1
    travel=end-start
    for i in range(count):
        x=start+travel*(i+.5)/count-r['nut_length']/2
        body=f'{s.code} nut {i+1}'
        cyl('Nut barrel',r['N'],x,r['nut_length'],target=body)
        offset=r['flange_offset'] if (i==0) != s.reverse else r['nut_length']-r['flange_offset']-r['T']
        fx=x+offset
        cyl('Mounting flange',r['H'],fx,r['T'],'join',body)
        # The flange is the published circle clipped by two parallel flats.
        for sign in [-1,1]:
            y=r['W']/2 if sign==1 else -r['H']
            add('solid.box',length=r['T'],width=r['H']-r['W']/2,height=2*r['H'],corner=[fx,y,-r['H']],operation='cut',targets=[body],name='Flange flat')
        cyl('Nut bore (appearance, approximate)',r['D'],x,r['nut_length'],'cut',body)
        angles=[0,45,135,180,225,315] if r['holes']==6 else ([0,180] if r['holes']==2 else [30,150,210,330])
        for a in angles:
            t=math.radians(a)
            cyl('Mounting hole',r['hole'],fx,r['T'],'cut',body,y=r['PCD']/2*math.sin(t),z=r['PCD']/2*math.cos(t))
            if r['cb_D']:
                cyl('Mounting counterbore',r['cb_D'],fx+r['T']-r['cb_depth'],r['cb_depth'],'cut',body,y=r['PCD']/2*math.sin(t),z=r['PCD']/2*math.cos(t))
    add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material='S55C equivalent shaft; catalogue steel nut')
    add('document.metadata.set',values=dict(part_number=s.code,description=s.description))
    return cmds


def parse_build(code):
    s=parse(code)
    return s,commands(s)

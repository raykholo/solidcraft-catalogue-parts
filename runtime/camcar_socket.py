"""Catalogue-only Camcar inch socket screw construction and inspection."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
from runtime.table import read_csv
from runtime.camcar_thread import solid_thread_designation

class CodeError(ValueError):
    """A designation or length absent from the cited tables."""

@dataclass
class Screw:
    code: str
    family: str
    head: dict
    thread: dict
    length: float
    drive: str
    grip: float = 0

    @property
    def description(self):
        return f"Camcar {self.family}, {self.thread['key']}, {self.length:g} inch, {self.drive}; catalogue Rev 2024. Rounded profiles and drive lobe profile (appearance, approximate)."

    @property
    def height(self): return float(self.head['height']) * 25.4
    @property
    def L(self): return self.length * 25.4
    @property
    def D(self): return float(self.head['diameter']) * 25.4
    @property
    def A(self): return float(self.head['head_max']) * 25.4
    @property
    def depth(self): return float(self.head['hex_depth' if self.drive == 'HEX' else 'torx_depth']) * 25.4
    @property
    def width(self): return float(self.head['hex' if self.drive == 'HEX' else 'torx_width']) * 25.4
    @property
    def thread_length(self): return max(0, self.L-max(self.grip*25.4, self.height if self.family=='flat-head' else 0))

def parse(data, code):
    family=data.parent.name
    original=code.strip()
    product={'button-head':'Button Head','flange-button-head':'Flange Button Head','low-head':'Low Head','flat-head':'Flat Countersunk Head'}[family]
    human=re.fullmatch(r'(#[0-9]+|[0-9]+/[0-9]+)(?:-([0-9]+))? x ([0-9]+(?:\.[0-9]+)?) (Hex|TORX PLUS Drive) Socket '+product+r' Cap Screw',original,re.I)
    if human:
        size,tpi,length,drive=human.groups()
        options=[r for r in read_csv(data/'threads.csv') if r['size']==size.lstrip('#') and (r['tpi']==tpi if tpi else r['series']=='UNC')]
        if not options: raise CodeError('Thread designation is absent from catalogue Table I-1')
        t=options[0]
        code=f"CC-{family}-{size}-{t['tpi']}-{t['series']}-{length}-{'HEX' if drive.upper()=='HEX' else 'IP'}"
    m=re.fullmatch(r'CC-'+family+r'-(#[0-9]+|[0-9]+/[0-9]+)-([0-9]+)-(UNC|UNF)-([0-9]+(?:\.[0-9]+)?)-(HEX|IP)',code.strip(), re.I)
    if not m: raise CodeError('Expected CC-'+family+'-#6-32-UNC-0.75-HEX')
    size,tpi,series,length,drive=m.groups();series=series.upper();drive=drive.upper()
    heads={r['size']:r for r in read_csv(data/'heads.csv')}
    threads={r['key']:r for r in read_csv(data/'threads.csv')}
    key=f'{size}-{tpi} {series}'
    if key not in threads: raise CodeError('Thread designation is absent from catalogue Table I-1')
    if float(length) not in {float(r['length']) for r in read_csv(data/'lengths.csv')}: raise CodeError('Length is absent from catalogue standard length increments')
    h=heads.get(size.lstrip('#'))
    if not h: raise CodeError('Size is absent from the head table')
    if drive=='IP' and not h['torx']: raise CodeError('No TORX PLUS dimensions are published for this head')
    s=Screw(original,family,h,threads[key],float(length),drive)
    if family=='flat-head':
        candidates=[r for r in read_csv(data/'grip.csv') if r['size']==h['size'] and float(r['length'])<=s.length]
        if candidates: s.grip=float(max(candidates,key=lambda r:float(r['length']))['LG'])
        beyond=next(r for r in read_csv(data/'thread-length.csv') if r['size']==h['size'])
        last=max((float(r['length']) for r in read_csv(data/'grip.csv') if r['size']==h['size']),default=0)
        if s.length>last and last: s.grip=max(0,s.length-float(beyond['LT']))
        if not last: s.grip=max(0,s.length-float(beyond['LT']))
    elif family in ('button-head','flange-button-head'):
        limit=next(r for r in read_csv(data/'thread-length.csv') if r['size']==h['size'])
        if s.length>float(limit['full_length']): s.grip=max(0,s.length-(2*float(h['diameter'])+float(limit['allowance'])))
    if s.L <= (s.height if family=='flat-head' else 0): raise CodeError('Length does not leave a shank below the head')
    return s

def commands(s, parameter=False, prefix='', body=None, metadata=True):
    """The same features are used by both forms; only length expressions differ."""
    body = body or s.code
    c=[]
    def add(cmd,**kw): c.append({'command':cmd,'params':kw})
    H,D,A=s.height,s.D,s.A
    end='length' if parameter else s.L
    top=end if s.family=='flat-head' else (f'length + {H} mm' if parameter else s.L+H)
    shoulder=f'length - {H} mm' if parameter and s.family=='flat-head' else (s.L-H if s.family=='flat-head' else end)
    if metadata:add('component.create',name=s.code)
    # Rounded heads use an explicitly approximate faceted dome, preserving the envelope.
    points=[[0,0],[0,D/2],[shoulder,D/2]]
    if s.family=='flat-head': points += [[top,A/2],[top,0]]
    elif s.family=='low-head': points += [[end,A/2],[top,A/2],[top,0]]
    else:
        points += [[end,A/2]]
        for i in range(1,13):
            a=i*math.pi/24
            x=f'length + {H*math.sin(a)} mm' if parameter else s.L+H*math.sin(a)
            points.append([x,A/2*(.6+.4*math.cos(a))])
        points += [[top,0]]
    add('sketch.create',plane='XY',name=prefix+'Profile')
    add('sketch.line',points=points,closed=True);add('sketch.finish')
    add('solid.revolve',axis='x',name=prefix+'Body',body_name=body)
    tl='thread_length' if parameter else s.thread_length
    # S2024 p.28 Table I-20 and p.29 note 7: flat-head length includes H.
    # Pick inside the cylinder, before the cone starts, even at the shortest L.
    shank = s.L - H if s.family == 'flat-head' else s.L
    add('solid.thread',face=[min(shank/2,1),D/2,0],designation=solid_thread_designation(s.thread['key']),extent='length',length=tl,**{'from':[0,D/2,0]},name=prefix+'Thread')
    origin=[top,0,0]
    add('sketch.create',plane={'origin':origin,'x_dir':[0,1,0],'y_dir':[0,0,1]},name=prefix+'Socket')
    if s.drive=='HEX':
        r=s.width/math.sqrt(3)
        pts=[[r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3)] for i in range(6)]
        add('sketch.line',points=pts,closed=True)
    else: add('sketch.circle.center',center=[0,0],diameter=s.width)
    add('sketch.finish');add('solid.extrude',distance=-s.depth,operation='cut',targets=[body],name=prefix+'Drive')
    add('browser.visibility',items=[prefix+'Profile',prefix+'Socket'],visible=False)
    if metadata:
        add('component.metadata.set',component=s.code,part_number=s.code,description=s.description)
        add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return c

def check(s,sc,out,measure=None):
    from runtime.check import Rows,run_measure
    from runtime.sc import slug
    r=(measure or run_measure)(sc,[{'command':'inspect.measure','params':{}},{'command':'model.threads','params':{}},{'command':'model.faces','params':{'body':s.code}}],out,slug(s.code))
    R=Rows();m=r[0];b=m['bodies'][0];bb=b['bbox'];src=f"S2024 p.{s.head['page']} Table {s.head['table']}"
    R.eq('one closed body',1,m['body_count'] if b['closed'] else 0,src)
    R.num('overall axial extent',s.L+(0 if s.family=='flat-head' else s.height),bb['max'][0]-bb['min'][0],.01,src)
    for axis in [1,2]: R.num('head diameter '+str(axis),s.A,bb['max'][axis]-bb['min'][axis],.01,src)
    th=r[1]['threads'];R.true('published thread designation',any(t['designation']==solid_thread_designation(s.thread['key']) for t in th),'S2024 p.12 Table I-1')
    R.true('thread span',any(abs(abs(t['end']-t['start'])-s.thread_length)<.02 for t in th),'S2024 pp.24,26,30')
    faces=r[2]['faces'];R.true('body diameter',any(abs((f.get('cylinder') or {}).get('radius',-100)-s.D/2)<.01 for f in faces),src)
    # Engagement is measured from the top face to the recess floor.
    top=s.L+(0 if s.family=='flat-head' else s.height)
    R.true('socket engagement depth',any(abs(f.get('centroid',[0])[0]-(top-s.depth))<.01 and abs((f.get('plane_normal') or [0])[0])>.99 for f in faces),src)
    if s.drive=='HEX':
        flats=[]
        for f in faces:
            n=f.get('plane_normal');pt=f.get('centroid')
            if n and pt and abs(n[0])<.001:
                distance=abs(n[1]*pt[1]+n[2]*pt[2])
                if abs(distance-s.width/2)<.01: flats.append(f)
        R.eq('six socket flats at published across-flats width',6,len(flats),src)
    # The TORX PLUS profile is appearance only and is deliberately not dimension checked.
    return R

"""Inch set screw catalogue resolver; unresolved catalogue conflicts are refused."""
from dataclasses import dataclass
from pathlib import Path
from fractions import Fraction
import re
import math
from decimal import Decimal, ROUND_HALF_UP
from runtime.table import read_csv
from runtime.camcar_thread import solid_thread_designation
DATA=Path(__file__).resolve().parent.parent/'data'
def numbered_first(filename):
    # Table I-24 uses '1' for both #1 and one inch. Compact SS:1 codes
    # select numbered #1, matching the first Table I-1 thread row.
    rows={}
    for row in read_csv(DATA/filename):
        rows.setdefault(row['size'],row)
    return rows
SOCKET=numbered_first('socket.csv')
POINT=numbered_first('points.csv')
THREADS=read_csv(DATA/'threads.csv')
RULES={r['name']:float(r['value']) for r in read_csv(DATA/'rules.csv')}
def inch(s):
    s=s.strip().replace(chr(34),'')
    if '-' in s:
        a,b=s.split('-',1);return float(Fraction(a)+Fraction(b))
    return float(Fraction(s))
def nominal(n):
    return float(Decimal(str(n)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
# Rounded page 33 increments correspond to 1/32, 1/16 and 1/8 inch steps;
# all resulting nominal lengths are expressed to two places as note 4 requires.
LENGTHS=read_csv(DATA/'lengths.csv')
STANDARD=[float(r['nominal']) for r in LENGTHS]
class CodeError(ValueError): pass
@dataclass
class Screw:
    code:str
    size:str
    series:str
    point:str
    drive:str
    length:float
    row:dict
    thread:dict
    @property
    def diameter(self): return float(self.row['diameter'])*25.4
    @property
    def description(self): return f'Camcar {self.size} x {self.length:g} inch {self.series} {self.drive} socket set screw, {self.point} point, Alloy steel'
def parse(code):
    m=re.fullmatch(r'SS:([^:]+):(UNC|UNF):(cup|flat|cone|oval|half-dog|external-knurled-cup|internal-knurled-cup):(hex|TORX[ -]PLUS):([^:]+)',code.strip(),re.I)
    if m:
        size,series,point,drive,length=m.groups()
    else:
        # Catalogue noun/drive/point designation, with an explicit thread series or TPI.
        m=re.fullmatch(r'(#?[\d./]+)(?:-(\d+))? x ([\d./-]+) (UNC|UNF) (Hex|TORX PLUS) Socket Set Screw, (Cup|Flat|Cone|Oval|Half Dog|External Knurled Cup|Internal Knurled Cup) Point',code.strip(),re.I)
        if not m: raise CodeError('Expected SS:1/4:UNC:cup:hex:1 or 1/4 x 1 UNC Hex Socket Set Screw, Cup Point')
        size,tpi,length,series,drive,point=m.groups()
        point=point.replace(' ','-')
        if tpi and not any(r['size']==size.removeprefix('#') and r['series']==series.upper() and r['tpi']==tpi for r in THREADS):
            raise CodeError('Thread TPI conflicts with Table I-1')
    series=series.upper();point=point.lower();drive=drive.lower().replace('-', ' ')
    size=size.removeprefix('#')
    if size not in SOCKET: raise CodeError('No socket set screw dimensions in Table I-24 for this size')
    if size=='7/16': raise CodeError('Table I-24 prints conflicting 7/16 basic diameters (0.4370 and 0.4375); clarification required')
    thread=next((r for r in THREADS if r['size']==size and r['series']==series),None)
    if thread is None: raise CodeError('Thread designation not published in Table I-1')
    try:
        raw=inch(length); n=nominal(raw)
        exact={inch(r['fraction']) for r in LENGTHS}
        if raw!=n and raw not in exact: raise ValueError('nonstandard length')
    except (ValueError,ZeroDivisionError): raise CodeError('Length must be an inch decimal or fraction') from None
    if n not in STANDARD and not (n>6 and n.is_integer()):
        raise CodeError('Length is not a page 33 standard increment')
    row=SOCKET[size]
    if drive=='torx plus' and row['drive']=='–': raise CodeError('No TORX PLUS recess dimensions for this size in Table I-24')
    part=Screw(code.strip(),size,series,point,drive,n,row,thread)
    v=dimensions(part)
    required=0
    if point=='cone': required=v['radius']/math.tan(math.radians(v['angle']/2))
    elif point=='half-dog':required=v['dog_length']+min(v['radius']-v['dog'],(v['length']-v['dog_length'])/4)
    elif point=='oval':required=v['oval']-math.sqrt(v['oval']**2-v['radius']**2)
    # The socket-end chamfer shares the socket depth; it adds no axial length.
    if required+v['depth']>=v['length']:
        raise CodeError('Catalogue point and socket dimensions do not fit this length; dimensional tables do not imply availability')
    return part
def dimensions(p):
    row=p.row;pt=POINT[p.size];r=p.diameter/2;l=p.length*25.4
    pitch=25.4/float(p.thread['tpi'])
    threshold=float(pt['cone_threshold'])
    angle=RULES['cone_long_angle'] if p.length>=threshold else RULES['cone_short_angle']
    tip=float(row['cup_max'])*25.4/2
    optimum=float(pt['oval_optimum' if p.point=='oval' else 'cone_optimum' if p.point in ('cone','half-dog') else 'cup_optimum'])
    depth=float(row['hex_depth'] if p.drive=='hex' else row['engagement'])*25.4
    if p.length<optimum: depth=min(depth,l*RULES['short_socket_fraction'])
    socket=float(row['hex'] if p.drive=='hex' else row['recess'])*25.4
    return dict(radius=r,length=l,tip=tip,dog=float(pt['dog_max'])*25.4/2,
        dog_length=float(pt['dog_length_min'])*25.4,oval=float(row['oval_radius'])*25.4,
        angle=angle,depth=depth,socket=socket,chamfer=min(pitch*RULES['chamfer_pitch_fraction'],l/8),
        cup_depth=tip*RULES['cup_depth_fraction'],pitch=pitch)
def geometry(v,body,point,drive,designation):
    r,l,c=[v[k] for k in ('radius','length','chamfer')]
    # Socket end is x=0. Point is x=L, so nominal length is always overall.
    pts=[[0,0],[0,r-c],[c,r]]
    arc=None
    if point=='cone':
        h=r/math.tan(math.radians(v['angle']/2));pts += [[l-h,r],[l,0]]
    elif point=='half-dog':
        q=v['dog_length'];b=v['dog'];pts += [[l-q-min(r-b,(l-q)/4),r],[l-q,b],[l,b],[l,0]]
    elif point=='oval':
        rad=v['oval'];h=rad-math.sqrt(rad*rad-r*r)
        pts += [[l-h,r]]
        theta=math.asin(r/rad)/2
        arc=([l-h,r],[l-rad+rad*math.cos(theta),rad*math.sin(theta)],[l,0])
    else:
        b=v['tip'];pts += [[l-min(r-b,(l-c)/4),r],[l,b]]
        if point.endswith('cup') or point=='cup': pts += [[l-v['cup_depth'],0]]
        else: pts += [[l,0]]
    cmds=[]
    def add(c,**kw):cmds.append({'command':c,'params':kw})
    add('sketch.create',plane='XY',name='Screw profile')
    add('sketch.line',points=pts,closed=False)
    if arc: add('sketch.arc.three_point',start=arc[0],through=arc[1],end=arc[2])
    add('sketch.line',points=[[l,0] if arc else pts[-1],[0,0]],closed=False)
    add('sketch.finish');add('solid.revolve',axis='x',name='Set screw (undimensioned point transitions appearance, approximate)',body_name=body)
    add('sketch.create',plane='YZ',name='Socket profile')
    if drive=='hex':
        rr=v['socket']/math.sqrt(3)
        socket=[[rr*math.cos(i*math.pi/3),rr*math.sin(i*math.pi/3)] for i in range(6)]
        add('sketch.line',points=socket,closed=True)
    else:
        # Recess diameter is reference only; the unlabelled six-lobe flank is appearance.
        rr=v['socket']/2
        socket=[]
        for i in range(int(RULES['lobe_vertices'])):
            a=2*math.pi*i/RULES['lobe_vertices'];rad=rr*(RULES['lobe_outer_fraction']+RULES['lobe_variation_fraction']*math.cos(6*a));socket.append([rad*math.cos(a),rad*math.sin(a)])
        add('sketch.line',points=socket,closed=True)
    add('sketch.finish');add('solid.extrude',distance=v['depth'],operation='cut',targets=[body],name='Socket' if drive=='hex' else 'TORX PLUS flank (appearance, approximate)')
    if 'knurled' in point:
        count=int(RULES['knurl_count']);gr=r*RULES['knurl_depth_fraction']
        kr=v['tip'] if point.startswith('external') else v['tip']*RULES['internal_knurl_radius_fraction']
        for i in range(count):
            a=i*2*math.pi/count
            add('solid.cylinder',diameter=2*gr,height=v['cup_depth'],base=[l-v['cup_depth']/2,kr*math.cos(a),kr*math.sin(a)],axis='X',operation='cut',targets=[body],name=f'Knurl {i+1} (appearance, approximate)')
    # S1 p.32 Table I-24 profile; p.33 notes 2, 3 and 7 allow short
    # screws with reduced engagement. Pick the remaining cylindrical band,
    # between the socket chamfer and the start of the point, not L/2.
    cylinder_end=pts[3][0]
    add('solid.thread',face=[(c+cylinder_end)/2,r,0],designation=designation,extent='length',length=l,**{'from':[c,r,0]},name='External thread')
    add('browser.visibility',items=['Screw profile','Socket profile'],visible=False)
    return cmds
def thread_designation(p):
    catalogue=f"{('#' if '/' not in p.size and float(p.row['diameter'])<1 else '')}{p.size}-{p.thread['tpi']} {p.series}"
    return solid_thread_designation(catalogue)

def commands(p):
    designation=thread_designation(p)
    return [{'command':'component.create','params':{'name':p.code}}]+geometry(dimensions(p),p.code,p.point,p.drive,designation)+[
        {'command':'component.metadata.set','params':{'component':p.code,'part_number':p.code,'description':p.description,'material':'Alloy steel'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':p.code,'description':p.description}}}]
def parse_build(code):
    p=parse(code);return p,commands(p)

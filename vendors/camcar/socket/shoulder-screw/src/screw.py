"""Catalogue-only inch screw parser and native SolidCraft geometry (millimetres)."""
from dataclasses import dataclass
from pathlib import Path
from fractions import Fraction
import csv, math, re
from runtime.camcar_thread import solid_thread_designation

DATA = Path(__file__).resolve().parent.parent / 'data'
SHOULDER = DATA.parent.name == 'shoulder-screw'
PREFIX = 'CS' if SHOULDER else 'CC'
PRODUCT = 'Socket Head Shoulder Screw' if SHOULDER else 'Socket Head Cap Screw'
class CodeError(ValueError): pass

def read(name):
    with (DATA / (name + '.csv')).open() as f: return list(csv.DictReader(f))
def inch(s):
    try:
        parts = str(s).split('-')
        return sum(Fraction(x) for x in parts) if len(parts)==2 else Fraction(str(s))
    except (ValueError, ZeroDivisionError): raise CodeError('Expected a positive inch fraction or decimal')
HEAD = {r['size']: r for r in read('head')}
def thread_row(row):
    """Translate catalogue mixed inches to SolidCraft's decimal thread syntax."""
    size, tpi = row['designation'].split(' ', 1)[0].rsplit('-', 1)
    if '-' in size:
        # S1 p.12 Table I-1; p.13 Table I-2 gives the decimal equivalents.
        series = row['designation'].split(' ', 1)[1]
        row = {**row, 'designation': f'{float(inch(size)):g}-{tpi} {series}'}
    return row

THREADS = {(r['size'],r['series']):thread_row(r) for r in read('threads')}
MATERIALS = {(r['size'],r['code']):r for r in read('materials')}
NECK = {r['size']:r for r in read('thread-neck')} if SHOULDER else {}
GRIP = read('grip') if not SHOULDER else []
LONG = {r['size']:r for r in read('long-thread')} if not SHOULDER else {}

def expected(): return f'Expected {PREFIX}:size:UNC|UNF:length:HEX|IP:ALLOY|SS[:ZINC] or a catalogue designation'

def length_ok(size,L):
    if L <= 0: return False
    for r in read('length-increments'):
        if not SHOULDER and r['size_group'] != ('over_1' if inch(HEAD[size]['basic_d'])>1 else 'through_1'): continue
        lo,hi,step=inch(r['from_in']),inch(r['to_in']) if r['to_in'] else None,inch(r['increment_in'])
        if L>=lo and (hi is None or L<=hi) and (L-lo)%step==0: return True
    return False

@dataclass
class Screw:
    code: str
    size: str
    series: str
    length: Fraction
    drive: str
    mat: str
    zinc: bool=False
    @property
    def head(self): return HEAD[self.size]
    @property
    def neck(self): return NECK.get(self.size,{})
    @property
    def thread(self): return THREADS[(self.neck.get('thread_size',self.size),self.series)]
    @property
    def material(self): return MATERIALS[(self.size,self.mat)]['material']
    @property
    def surface(self): return 'Zinc plated' if self.zinc else 'Unspecified finish'
    @property
    def description(self):
        drive='Hex' if self.drive=='HEX' else 'TORX PLUS Drive'
        return f'{drive} {PRODUCT}; {self.size}; {self.thread["designation"]}; {self.length.numerator}/{self.length.denominator} in; {self.material}; {self.surface}'
    @property
    def configuration(self): return '|'.join([self.size,self.series,self.drive,self.mat,'ZINC' if self.zinc else 'PLAIN'])
    @property
    def grip(self):
        if SHOULDER:return 0.0,0.0,'21 Table I-13'
        rows=sorted([r for r in GRIP if r['size']==self.size],key=lambda r:inch(r['length']))
        eligible=[r for r in rows if inch(r['length'])<=self.length]
        if eligible and self.length<=inch(rows[-1]['length']):
            r=eligible[-1]; return float(r['grip_max']),float(r['body_min']) if r['body_min'] else None,r['page']
        if rows and self.length<inch(rows[0]['length']):
            # p.16 note 18c: below the table, full-form threads within two pitches.
            return min(float(self.length),2/float(THREADS[(self.size,'UNC')]['tpi'])),0.0,'16 note 18c'
        r=LONG[self.size]
        return max(0,float(self.length)-float(r['thread_length_min'])),max(0,float(self.length)-float(r['total_thread_length_max'])),'16 Table I-6 and note 18d'
    @property
    def dims(self):
        h=self.head; n=self.neck; g,lb,page=self.grip
        E=float(n.get('thread_length',0)); W=float(n.get('thread_neck_width_max',0))
        values=dict(d=float(h['shoulder_max' if SHOULDER else 'body_max']),hd=float(h['head_max']),hh=float(h['height_max']),
                    td=float(n.get('thread_d',h['body_max'] if not SHOULDER else 0)),length=float(self.length),e=E,w=W,
                    nd=float(n.get('thread_neck_max',0)),socket=float(inch(h['hex_nom'])) if self.drive=='HEX' else float(h['recess_ref']),
                    depth=float(h['hex_depth_min' if self.drive=='HEX' else 'drive_depth_min']),lt=E-W if SHOULDER else float(self.length)-g)
        return {k:v*25.4 for k,v in values.items()}

def parse(code):
    raw=code.strip(); c=raw.upper()
    if c.startswith(PREFIX+':'):
        t=c.split(':')
        if len(t) not in (6,7) or (len(t)==7 and t[6]!='ZINC'):raise CodeError(expected())
        _,size,series,l,drive,mat=t[:6]; zinc=len(t)==7
    else:
        m=re.fullmatch(r'(#[0-9]+|[0-9./-]+)(?:-([0-9]+))?\s+[xX]\s+([0-9./-]+)\s+(Hex|TORX PLUS Drive) '+PRODUCT+r',\s*(Alloy Steel|Stainless Steel|302 Stainless Steel)( Zinc Plated)?',raw,re.I)
        if not m: raise CodeError(expected())
        size,tpi,l,dr,ma,z=m.groups(); size=('N'+size[1:] if size.startswith('#') else size);drive='HEX' if dr.upper()=='HEX' else 'IP';mat='ALLOY' if ma.upper()=='ALLOY STEEL' else 'SS';zinc=bool(z)
        series='UNC'
        if tpi is None and size not in HEAD and '-' in size:
            sz,sep,tp=size.rpartition('-')
            if sz not in HEAD:
                try: sz=next((k for k,r in HEAD.items() if inch(r['basic_d'])==inch(sz)),sz)
                except CodeError: pass
            if sz in HEAD and tp.isdigit():size,tpi=sz,tp
        if tpi:
            candidates=[se for (sz,se),r in THREADS.items() if sz==NECK.get(size,{}).get('thread_size',size) and r['tpi']==tpi]
            if not candidates:raise CodeError('Thread designation is not published for this size')
            series=candidates[0]
    if size not in HEAD:
        # The catalogue also permits decimal equivalents of nominal size.
        try: size=next((k for k,r in HEAD.items() if inch(r['basic_d'])==inch(size)),size)
        except CodeError: pass
    if size not in HEAD:raise CodeError('Nominal size is not in the catalogue table')
    ts=NECK.get(size,{}).get('thread_size',size)
    if (ts,series) not in THREADS or (SHOULDER and series!='UNC'):raise CodeError('Thread designation is not published for this size')
    if drive not in ('HEX','IP') or (drive=='IP' and not HEAD[size]['drive']):raise CodeError('Drive dimensions are not published for this size')
    if (size,mat) not in MATERIALS:raise CodeError('Material is not published for this size')
    if zinc and (SHOULDER or mat!='ALLOY'):raise CodeError('Zinc plating option is supported only for alloy cap screws')
    L=inch(l)
    if not length_ok(size,L):raise CodeError('Length is not on the catalogue standard-length increments')
    return Screw(c,size,series,L,drive,mat,zinc)

def geometry(v,body,drive='HEX',symbolic=False):
    """One command topology for Python and the parametric form; thread added separately."""
    c=lambda cmd,**p:{'command':cmd,'params':p}
    # Symbolic expressions are evaluated only by the direct builder, over table-derived millimetres.
    def e(s): return s if symbolic else eval(s,{'__builtins__':{}},v)
    cmds=[c('solid.cylinder',diameter=e('td'),height=e('e-w' if SHOULDER else 'length'),base=[0,0,0],axis='Z',operation='new',body_name=body,name='Thread blank')]
    if SHOULDER:
        cmds += [c('solid.cylinder',diameter=e('nd'),height=e('w'),base=[0,0,e('e-w')],axis='Z',operation='join',targets=[body],name='Thread neck'),
                 c('solid.cylinder',diameter=e('d'),height=e('length'),base=[0,0,e('e')],axis='Z',operation='join',targets=[body],name='Shoulder')]
    base='e+length' if SHOULDER else 'length'; top=base+'+hh'
    cmds += [c('solid.cylinder',diameter=e('hd'),height=e('hh'),base=[0,0,e(base)],axis='Z',operation='join',targets=[body],name='Head')]
    # A small rim chamfer is appearance only; catalogue supplies no width.
    cmds += [c('solid.chamfer',edges=[[e('hd/2'),0,e(top)]],distance=e('hh*0.04'),name='Head chamfer (appearance, approximate)')]
    points=[]
    count=6 if drive=='HEX' else 72
    for i in range(count):
        a=2*math.pi*i/count
        if drive=='HEX': factor=1/math.sqrt(3)
        else:factor=(.86+.14*math.cos(6*a))/2
        points.append([e(f'socket*{factor*math.cos(a):.16g}'),e(f'socket*{factor*math.sin(a):.16g}')])
    name='Hex socket' if drive=='HEX' else 'TORX PLUS socket (appearance, approximate)'
    cmds += [c('sketch.create',plane={'origin':[0,0,e(top+'-depth')],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=name+' profile'),
             c('sketch.line',points=points,closed=True),c('sketch.finish'),c('solid.extrude',distance=e('depth'),operation='cut',name=name)]
    return cmds

def commands(s):
    c=lambda cmd,**p:{'command':cmd,'params':p}
    v=s.dims
    cmds=[c('component.create',name=s.code)]+geometry(v,s.code,s.drive)
    cmds.append(c('solid.thread',face=[v['td']/2,0,0.05],designation=solid_thread_designation(s.thread['designation']),extent='length',length=v['lt'],**{'from':[v['td']/2,0,0]},name='External thread'))
    cmds.append(c('solid.chamfer',edges=[[v['td']/2,0,0]],distance=v['td']*.03,name='Point chamfer (appearance, approximate)'))
    cmds += [c('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material=s.material+'; '+s.surface),c('document.metadata.set',values={'part_number':s.code,'description':s.description})]
    return cmds

def parse_build(code):
    s=parse(code); return s,commands(s)

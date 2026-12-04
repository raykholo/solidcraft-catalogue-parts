"""MISUMI rotary shafts, from catalogue tables only. X=0 is the main left shoulder."""
from dataclasses import dataclass, field, asdict
from pathlib import Path
import math
import re
from runtime.table import read_csv

class CodeError(ValueError):
    """Unsupported catalogue combination, with an actionable refusal."""
DATA=Path(__file__).resolve().parents[1]/'data'
FAMILIES={r['key']:r for r in read_csv(DATA/'families.csv')}
DIM={float(r['D']):r for r in read_csv(DATA/'dimensions.csv')}
ALTER={r['key']:r for r in read_csv(DATA/'alterations.csv')}
CHAMFERS={float(r['key']):r for r in read_csv(DATA/'chamfers.csv')}
TAP_WRENCH={float(r['D']):float(r['W']) for r in read_csv(DATA/'tap_wrench.csv')}
LIMIT={r['key']:r['value'] for r in read_csv(DATA/'limits.csv')}
def lim(k):return float(LIMIT[k])
def number(r,k):return float(r[k])
def key(typ,d):return f'{typ}:{d:g}'

@dataclass
class Shaft:
    code:str
    D:float
    L:float
    row:dict
    segments:list=field(default_factory=list)
    grooves:list=field(default_factory=list)
    slots:list=field(default_factory=list)
    taps:list=field(default_factory=list)
    chamfers:list=field(default_factory=list)
    options:dict=field(default_factory=dict)
    @property
    def description(self):
        r=self.row
        tolerance=''
        if 'LKC' in self.options:
            value=lim('lkc_short') if self.L<lim('lkc_break') else lim('lkc_long')
            tolerance=f'; LKC length tolerance +/-{value:g} mm'
        return f"MISUMI rotary shaft {self.code}; {r['material']}; {r['surface']}; D {r['tolerance']} {float(r['tol_upper']):+.3f}/{float(r['tol_lower']):+.3f} mm{tolerance}; unspecified edges (appearance, approximate) omitted"
    @property
    def xmin(self):return min(x for x,_,_ in self.segments)
    @property
    def xmax(self):return max(x+n for x,n,_ in self.segments)

def parse(code):
    code=code.strip().upper()
    m=re.fullmatch(r'(E-[A-Z]+)(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)(.*)',code)
    if not m:raise CodeError('expected E-<type><D>-<L>[-options]')
    typ,ds,ls,tail=m.groups();D=float(ds);L=float(ls)
    if key(typ,D) not in FAMILIES:raise CodeError('type and diameter not in catalogue table')
    r=FAMILIES[key(typ,D)]; d=DIM[D]; fam=r['family'];o={}
    for token in tail.split('-')[1:]:
        t=re.fullmatch(r'([A-Z]+)(\d+(?:\.\d+)?)?',token)
        if not t:raise CodeError('invalid option token')
        k,v=t.groups()
        # The ordering page reuses G: base step length and KFC flat length.
        if k=='G' and 'KFC' in o:k='KG'
        if k in o:raise CodeError('duplicate option '+k)
        o[k]=float(v) if v is not None else None
    required=set(filter(None,r['required'].split('|')))
    available={a['option']:a for a in ALTER.values() if a['family']==fam}
    allowed=set(required)
    for a in available.values():allowed.add(a['option']);allowed.update(filter(None,a['args'].split('|')))
    if fam=='tap' and 'MD' in o:required.discard('M');required.add('MD')
    if 'M' in o and 'MD' in o:raise CodeError('M and MD are mutually exclusive')
    if o.keys()-allowed:raise CodeError('unsupported options: '+', '.join(sorted(o.keys()-allowed)))
    if required-o.keys():raise CodeError('missing required options: '+', '.join(sorted(required-o.keys())))
    for k,v in o.items():
        if k=='LKC':
            if v is not None:raise CodeError('LKC takes no value')
        elif v is None:raise CodeError(k+' requires a value')
    if not number(r,'Lmin')<=L<=number(r,'Lmax'):raise CodeError('L outside catalogue row range')
    def increment(v,step):
        if abs(v/step-round(v/step))>1e-7:raise CodeError('catalogue increment violated')
    increment(L,number(r,'step'))
    for k in required:increment(o[k],lim('fractional_step') if k in ('F','T','H','Z','B','S','KA','A','P') and fam not in ('tap','taps','steps','double') or k in ('F','T','H','Z') and fam in ('steps','double') else lim('integer_step') if k not in ('M','N','MD') else lim('fractional_step'))
    for name,a in available.items():
        if name not in o:continue
        for k in [name]+list(filter(None,a['args'].split('|'))):
            if k not in o:raise CodeError(name+' requires '+k)
            if k!='LKC':increment(o[k],lim('angle_step') if k=='AG' else number(a,'step'))
    # Auxiliary arguments cannot exist without their parent alteration.
    auxiliaries={k for a in available.values() for k in a['args'].split('|') if k}
    for k in auxiliaries-required:
        if k in o and not any(a['option'] in o and k in a['args'].split('|') for a in available.values()):raise CodeError('orphan option '+k)
    s=Shaft(code,D,L,r,[[0,L,D]],options=o)
    def groove(x,diam,label):
        if diam not in DIM:raise CodeError('groove diameter has no published row')
        g=DIM[diam];w=number(g,'groove_m')
        s.grooves.append([x,w,number(g,'groove_d'),diam,label])
    def slot(x,n,b,t,diam,label,angle=0):
        if n<=0:raise CodeError('machining length must be positive')
        s.slots.append([x,n,b,t,diam,label,angle])
    def main_slot(x,n,b,t,label,angle=0):
        if x<0 or x+n>L:raise CodeError('machining does not fit main section')
        slot(x,n,b,t,D,label,angle)
    if fam in ('tap','taps'):
        for name,x in [('M',0)]+([('N',L)] if fam=='taps' else []):
            k='MD' if name=='M' and 'MD' in o else name;size=o[k]
            if size not in map(float,r['tap_choices'].split('|')):raise CodeError('thread not in catalogue selection')
            if size==2.6:raise CodeError('M2.6 pitch is not published; unsupported thread')
            deep=k=='MD'
            if deep and (size in map(float,LIMIT['deep_excluded'].split('|')) or size*lim('deep_clearance_factor')+lim('deep_clearance_add')>L):raise CodeError('MD not applicable to size or length')
            s.taps.append([x,size,size*lim('deep_factor' if deep else 'tap_factor'),name])
        if sum(t[2] for t in s.taps)>L:raise CodeError('tap depths exceed L')
    if fam in ('steps','double'):
        F,P,T,Q=[o[k] for k in ('F','P','T','Q')]
        for n,diam in [(F,P),(T,Q)]:
            if not number(r,'Pmin')<=diam<D or diam!=int(diam):raise CodeError('step diameter outside catalogue selection')
            if not lim('step_min')<=n<=lim('step_ratio')*diam:raise CodeError('step length outside catalogue limits')
        if fam=='steps':s.segments=[[-F,F,P],[0,L,D],[L,T,Q]]
        else:
            H,G,Z,V=[o[k] for k in ('H','G','Z','V')]
            if not (F>lim('step_min') and T>lim('step_min') and lim('double_Hmin')<=H<F and lim('double_Hmin')<=Z<T):raise CodeError('double-step lengths invalid')
            if not(P<G<D and Q<V<D and number(r,'Gmin')<=G<=number(r,'Gmax') and number(r,'Gmin')<=V<=number(r,'Gmax') and P<=number(r,'Pmax') and Q<=number(r,'Pmax')):raise CodeError('double-step diameters invalid')
            s.segments=[[-F,F-H,P],[-H,H,G],[0,L,D],[L,Z,V],[L+Z,T-Z,Q]]
        if F+L+T>number(r,'Ymax'):raise CodeError('overall Y exceeds catalogue maximum')
    if fam in ('rings','keys'):
        if 'P' in required:
            p=o['P']
            if not number(r,'Pspan')<=p<=L-number(r,'Pend'):raise CodeError('P outside catalogue groove span')
            x=(L-p)/2;groove(x,D,'Left base');groove(L-x-number(d,'groove_m'),D,'Right base')
        else:
            a,b=(o['B'],o['S']) if fam=='rings' else (o['F'],o['S'])
            if not(number(r,'end_min')<=a<L/2 and number(r,'end_min')<=b<L/2):raise CodeError('groove end distances outside catalogue range')
            groove(a-number(d,'groove_m'),D,'Left base');groove(L-b,D,'Right base')
    for k in ('TA','TB','TL','TR','TF','TT'):
        if k not in o:continue
        v=o[k]
        if not lim('groove_end_min')<=v<=lim('groove_position_max'):raise CodeError('groove position outside catalogue limits')
        diam=o['P' if k=='TF' else 'Q'] if k in ('TF','TT') else D
        w=number(DIM[diam],'groove_m') if diam in DIM else 0
        x=v-w if k in ('TA','TL') else L-v if k in ('TB','TR') else -o['F']+v-w if k=='TF' else L+o['T']-v
        if (k in ('TF','TT') and v>o['F' if k=='TF' else 'T']) or (k not in ('TF','TT') and v>L):raise CodeError('groove position outside section')
        groove(x,diam,k)
    def keyway(x,n,diam,label):
        if diam not in DIM or not number(DIM[diam],'key_b'):raise CodeError('keyway diameter has no published row')
        b,t=number(DIM[diam],'key_b'),number(DIM[diam],'key_t')
        if not b<=n<=lim('key_length_max'):raise CodeError('keyway length outside catalogue limits')
        slot(x,n,b,t,diam,label)
    if fam=='keys':
        prev=o['F']
        for a,b in [('KA','A'),('KB','B'),('KC','C')]:
            if a not in o:continue
            if o[a]<prev or o[a]+o[b]>L-o['S']:raise CodeError('keyways must be ordered between grooves')
            keyway(o[a],o[b],D,a);prev=o[a]+o[b]
    else:
        if 'KZ' in o and not ('KC' in o and 'WKC' in o):raise CodeError('KZ requires KC and WKC')
        if 'KC' in o:keyway(o['KC'],o['A'],D,'KC')
        if 'WKC' in o:
            keyway(o['WKC'],o['C'],D,'WKC');keyway(o['WKC']+o['C']+o['K'],o['E'],D,'K')
        if 'KZ' in o:keyway(o['KZ'],o['Z'],D,'KZ')
    for k,diam,x,n in [('PKC',o.get('P',0),-o.get('F',0),o.get('F',0)),('QKC',o.get('Q',0),L+o.get('T',0)-o.get('QKC',0),o.get('T',0))]:
        if k in o:
            if diam<=lim('end_key_min_d') or o[k]>min(n,lim('end_key_max_double') if fam=='double' else lim('end_key_max')):raise CodeError('shaft-end keyway outside catalogue limits')
            keyway(x,o[k],diam,k)
    if any(k in o for k in ('FC','WFC','SFC','KFC')) and D<lim('flat_min_d'):raise CodeError('set screw flats unavailable on this diameter')
    h=number(d,'flat_h')
    if fam=='double':h=lim('double_flat_small') if D<=lim('double_flat_break') else lim('double_flat_large')
    flatmax=lim('double_flat_max') if fam=='double' else lim('flat_length_max')
    if 'FC' in o:
        if o['G']>flatmax:raise CodeError('flat exceeds catalogue maximum')
        main_slot(o['FC'],o['G'],D,h,'FC')
    if 'WFC' in o:
        if max(o['J'],o['V'])>flatmax:raise CodeError('flat exceeds catalogue maximum')
        main_slot(o['WFC'],o['J'],D,h,'WFC');main_slot(o['WFC']+o['J']+o['W'],o['V'],D,h,'WFC second',90)
    if 'SFC' in o or 'KFC' in o:
        k='SFC' if 'SFC' in o else 'KFC';n=o['SG' if k=='SFC' else 'KG'];angle=o['AG']
        if n>lim('angle_flat_max') or not 0<angle<360:raise CodeError('angled flat outside catalogue limits')
        if k=='SFC':main_slot(o[k],n,D,h,'SFC reference')
        main_slot(o[k],n,D,h,k+' angled',angle)
    if 'SC' in o:
        w,n=number(d,'wrench_w'),number(d,'wrench_l')
        if typ.endswith('TS') and r['tolerance']=='g7':w=TAP_WRENCH.get(D,w)
        if w==0:raise CodeError('wrench flats unavailable on this diameter')
        x=o['SC']
        if x!=0 and x<lim('position_min'):raise CodeError('SC must be zero or at least one')
        if fam in ('tap','taps') and x<=o.get('M',o.get('MD',0))*lim('deep_factor') and w-o.get('M',o.get('MD',0))<lim('clearance'):raise CodeError('wrench flat leaves insufficient wall at tap')
        main_slot(x,n,D,(D-w)/2,'SC upper');main_slot(x,n,D,(D-w)/2,'SC lower',180)
    if 'KWC' in o:
        n=o['KWC'];w=number(d,'kwc_w')
        if w==0 or L>lim('kwc_length_max') or n>min(o['B'],o['S'])-number(d,'groove_m'):raise CodeError('KWC outside catalogue limits')
        for x in (0,L-n):
            for angle in (0,180):main_slot(x,n,D,(D-w)/2,'KWC',angle)
    if 'UC' in o:
        if not number(d,'uc_d'):raise CodeError('UC unavailable on this diameter')
        x=o['UC'];n=number(d,'uc_l')
        if x<lim('position_min') or x+n>L:raise CodeError('UC outside catalogue length')
        s.grooves.append([x,n,number(d,'uc_d'),D,'UC'])
    if 'CD' in o:
        c=o['CD']; selection=CHAMFERS.get(c)
        if selection is None or not number(selection,'Dmin')<=D<=number(selection,'Dmax'):raise CodeError('CD outside catalogue selection')
        s.chamfers.append([0,c,D,'Left CD'])
        if fam=='keys':s.chamfers.append([L,-c,D,'Right CD'])
    for k,x,diam in [('PM',s.xmin,o.get('P',0)),('QM',s.xmax,o.get('Q',0))]:
        if k in o:
            m=o[k]
            if m not in map(float,LIMIT['end_taps'].split('|')) or diam-m<lim('tap_wall_d') or not lim('tap_dmin')<=diam<=lim('tap_dmax'):raise CodeError('end tap outside catalogue selection')
            if m==2.6:raise CodeError('M2.6 pitch is not published; unsupported thread')
            depth=m*lim('tap_factor')
            if depth>o['F' if k=='PM' else 'T']:raise CodeError('end tap exceeds step length')
            s.taps.append([x,m,depth,k])
    if 'LKC' in o and L>=lim('lkc_max'):raise CodeError('LKC not applicable at this length')
    # Keep machined features separated unless the catalogue explicitly combines them.
    spans=[]
    for x,n,b,t,diam,label,angle in s.slots:
        if diam==D and label not in ('SC lower','SFC angled','KWC'):
            spans.append((x,x+n,label))
    for x,w,gd,diam,label in s.grooves:
        spans.append((x,x+w,label))
    spans.sort()
    for a,b in zip(spans,spans[1:]):
        if a[2].startswith('SC') and b[2].startswith('SC'):continue
        if b[0]-a[1]<lim('clearance') and not (fam=='keys' and (a[2].endswith('base') or b[2].endswith('base'))):raise CodeError('machining needs at least 2 mm clearance')
    return s

def commands(s):
    c=[]
    def add(cmd,**kw):c.append({'command':cmd,'params':kw})
    add('component.create',name=s.code)
    for i,(x,n,d) in enumerate(s.segments):
        add('solid.cylinder',diameter=d,height=n,base=[x,0,0],axis='X',operation='new' if i==0 else 'join',**({'body_name':s.code} if i==0 else {'targets':[s.code]}),name='Shaft section '+str(i))
    for i,(x,w,d,outer,label) in enumerate(s.grooves):
        name='Groove '+str(i)
        add('sketch.create',plane='XY',name=name)
        add('sketch.line',closed=True,points=[[x,d/2],[x+w,d/2],[x+w,outer],[x,outer]])
        add('sketch.finish')
        add('solid.revolve',axis='x',operation='cut',targets=[s.code],name=name)
    for i,(x,n,b,t,diam,label,angle) in enumerate(s.slots):
        a=math.radians(angle);co=math.cos(a);si=math.sin(a);z=diam/2-t
        add('sketch.create',plane={'origin':[x,0,0],'x_dir':[0,co,si],'y_dir':[0,-si,co]},name='Slot sketch '+str(i))
        add('sketch.line',closed=True,points=[[-b/2,z],[b/2,z],[b/2,diam],[-b/2,diam]])
        add('sketch.finish')
        add('solid.extrude',distance=n,operation='cut',targets=[s.code],name=label+' (appearance, approximate)' if label in ('KC','KA','KB','K','KZ','PKC','QKC','WKC') else label)
    for x,m,depth,label in s.taps:
        add('solid.hole',position=[x,0,0],thread=f'M{m:g}',depth=depth,targets=[s.code],name='Tapped end '+label)
    for x,c0,d,label in s.chamfers:
        # Extend the cutter beyond the end and OD to avoid coincident faces.
        cabs=abs(c0)
        add('sketch.create',plane='XY',name=label+' sketch')
        add('sketch.line',closed=True,points=[[x-c0,d/2-cabs],[x,d/2-cabs],[x+c0,d/2],[x+c0,d/2+cabs],[x-c0,d/2+cabs]])
        add('sketch.finish')
        add('solid.revolve',axis='x',operation='cut',targets=[s.code],name=label)
    add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material=s.row['material'])
    add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return c

def parse_build(code):
    s=parse(code)
    return s,commands(s)

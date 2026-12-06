"""Camcar metric catalogue screws; numeric dimensions come only from CSV rows."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import math,re
from runtime.table import read_csv

DATA = Path(__file__).resolve().parents[1] / 'data'
FAMILIES = ('socket-head','button-head','flat-head','set')
TITLE = {'socket-head':'Socket Head Cap Screw','button-head':'Socket Button Head Cap Screw',
         'flat-head':'Socket Flat Countersunk Head Cap Screw','set':'Socket Set Screw'}
TABLES = {f:{float(r['d']):r for r in read_csv(DATA/(f+'.csv'))} for f in FAMILIES}
THREADS = {float(r['d']):r for r in read_csv(DATA/'threads.csv')}
LENGTHS = {f:sorted(float(r['length']) for r in read_csv(DATA/'lengths.csv') if r['family']==f) for f in FAMILIES}
GRIPS = read_csv(DATA/'body-grip.csv')
APP = {r['name']:float(r['value']) for r in read_csv(DATA/'appearance.csv')}
FILLETS = {float(r['d']):r for r in read_csv(DATA/'fillets.csv')}
REFTHREAD = {float(r['d']):r for r in read_csv(DATA/'thread-lengths.csv')}
ERROR = 'No catalogue configuration: use CC-<socket-head|button-head|flat-head|set>-M<diameter>x<standard length>-<HEX|TORXPLUS>[-I|-III]'

class CodeError(ValueError):
    """Invalid or unresolved catalogue combination, with a refusal message."""

@dataclass
class Screw:
    code:str
    family:str
    d:float
    L:float
    drive:str
    point:str
    row:dict
    thread:dict
    grip:dict|None
    tl:float
    T:float
    @property
    def description(self):
        return (f'STANLEY Engineered Fastening (Camcar) {TITLE[self.family]}, M{self.d:g} x {self.L:g} mm, '
                f'{"Hex" if self.drive=="HEX" else "TORX PLUS"} drive'+(f', cup point Type {self.point}' if self.point else '')+
                '. Catalogue nominal envelope; cosmetic M-profile thread. Recess lobes, button crown, fillets, bevels and cup interior are appearance, approximate.')
    @property
    def designation(self): return f'M{self.d:g}'
    @property
    def H(self): return float(self.row.get('H_max',self.row.get('H_ref',0)))
    @property
    def A(self): return float(self.row.get('A1_max',self.row.get('A1_sharp',self.d)))
    @property
    def end(self): return self.L if self.family in ('flat-head','set') else self.L+self.H
    @property
    def canonical(self):
        return f'CC-{self.family}-M{self.d:g}x{self.L:g}-{self.drive}'+('-'+self.point if self.point else '')


def parse(code):
    c=code.strip().upper()
    m=re.fullmatch(r'CC-(SOCKET-HEAD|BUTTON-HEAD|FLAT-HEAD|SET)-M(\d+(?:\.\d+)?)X(\d+(?:\.\d+)?)-(HEX|TORXPLUS)(?:-(I|III))?',c)
    if m:
        f,d,l,drive,point=m.groups(); f=f.lower();point=point or ''
    else:
        m=re.fullmatch(r'M(\d+(?:\.\d+)?) X (\d+(?:\.\d+)?) (HEX|TORX PLUS DRIVE) (SOCKET HEAD CAP SCREW|SOCKET BUTTON HEAD CAP SCREW|SOCKET FLAT COUNTERSUNK HEAD CAP SCREW|SOCKET SET SCREW)(?:, CUP POINT TYPE (I|III))?',c)
        if not m:raise CodeError(ERROR)
        d,l,drive,title,point=m.groups();f=next(k for k,v in TITLE.items() if v.upper()==title)
        drive='HEX' if drive=='HEX' else 'TORXPLUS';point=point or ''
    d,l=float(d),float(l)
    if d not in TABLES[f] or l not in LENGTHS[f] or ((f=='set') != bool(point)):raise CodeError(ERROR)
    r=TABLES[f][d];th=THREADS[d];p=float(th['pitch'])
    if float(r['pitch'])!=p:raise CodeError(ERROR)
    if drive=='TORXPLUS' and not all(r.get(k) for k in ('R','A','I')):raise CodeError(ERROR)
    if f=='button-head' and l>float(r['L_max']):raise CodeError(ERROR)
    T=float(r['I'] if drive=='TORXPLUS' else r.get('T_min',0))
    if f=='set':
        e=[tuple(map(float,pair.split(':'))) for pair in r['engagement'].split('|')]
        if l<e[0][0]:raise CodeError(ERROR)
        if drive=='HEX':
            exact=next((t for ll,t in e if ll==l),None)
            if exact is None and l<=e[-1][0]:raise CodeError(ERROR)
            T=exact if exact is not None else e[-1][1]
        else:
            # Short-drive depths are illustrative where note 2 says only 'as deep as practicable'.
            T=min(T,l*APP['short_drive_depth_ratio'])
    g=None;tl=l-p if f=='button-head' else l
    if f in ('socket-head','flat-head'):
        gs=[g for g in GRIPS if g['family']==f and float(g['d'])==d and float(g['length'])<=l]
        if gs:
            g=max(gs,key=lambda g:float(g['length']))
            last=max(float(q['length']) for q in GRIPS if q['family']==f and float(q['d'])==d)
            if l>last:
                ref=REFTHREAD[d]
                g=dict(g,LG_max=str(max(0,l-float(ref['LT_min']))),LB_min=str(max(0,l-float(ref['LTT_max']))),page=ref['page'])
            if float(g['LB_min'])>float(g['LG_max']):raise CodeError(ERROR)
            tl=l-float(g['LG_max'])
        else:tl=l-(float(r.get('H_ref',0)) if f=='flat-head' else 0)-p
    if T<=0 or tl<=0:raise CodeError(ERROR)
    b=Screw(c,f,d,l,drive,point,r,th,g,tl,T)
    expected=b.canonical.upper() if c.startswith('CC-') else (f'M{d:g} x {l:g} '+('Hex' if drive=='HEX' else 'TORX PLUS Drive')+' '+TITLE[f]+(f', Cup Point Type {point}' if point else '')).upper()
    if c!=expected:raise CodeError(ERROR)
    return b


def all_parts():
    for f in FAMILIES:
        for d in TABLES[f]:
            for l in LENGTHS[f]:
                for drive in ('HEX','TORXPLUS'):
                    for point in (('I','III') if f=='set' else ('',)):
                        c=f'CC-{f}-M{d:g}x{l:g}-{drive}'+('-'+point if point else '')
                        try:yield parse(c)
                        except CodeError:pass


def parameters(b):
    """Geometry input columns, including explicitly isolated appearance choices."""
    p=float(b.thread['pitch']);dt=float(b.thread['D_max']);D=b.d
    cup=float(b.row.get('C_max',D))
    # Flat-head length includes the theoretical head height. Socket shank is underhead.
    shoulder=b.L-b.H if b.family=='flat-head' else b.L
    bevel=min(p*APP['chamfer_pitch_ratio'],dt/4,b.tl/4)
    return dict(D=D,Dt=dt,L=b.L,H=b.H,A=b.A,tl=min(b.tl,shoulder),T=b.T,
                socket=float(b.row['A'] if b.drive=='TORXPLUS' else b.row['J']),
                cup=cup,bevel=bevel,end=b.end,side=float(b.row.get('S_ref',0)),
                crown_margin=APP['button_top_margin'],cup_bevel=D*APP['cup_rim_axial_ratio'],
                cup_floor=APP['cup_III_floor_ratio']*cup/2 if b.point=='III' else 0,
                valley=APP['lobe_valley_ratio'],
                fillet=float(FILLETS[b.d]['F_min']) if b.family=='socket-head' else float(b.row.get('F_min',0)))


def geometry(style,drive,v,body='Screw',fully_threaded=None):
    """One expression-driven shape definition, shared by Python and parametric.

    v maps geometry names to either numbers or SolidCraft expressions. No
    expression evaluation or substituted commands are used in the spec check.
    """
    symbolic=isinstance(v['D'],str)
    if fully_threaded is None:
        fully_threaded=not symbolic and v['tl']==(v['L']-v['H'] if style=='flat-head' else v['L'])
    def e(expr):
        if symbolic:
            return re.sub(r'\b[A-Za-z_]+\b',lambda m:v.get(m[0],m[0]),expr)
        return eval(expr,{'__builtins__':{},'sqrt':math.sqrt},v)
    cmds=[]
    def add(c,**p):cmds.append({'command':c,'params':p})
    # x=0 at the extreme point, x=L at the underside (or top of flat head).
    # Keep the cosmetic-thread support cylindrical over its complete extent.
    # An exterior point bevel clips the face and thus clips model.threads.
    # Point bevels are omitted appearance details, not catalogue dimensions.
    pts=[[0,0],[0,e('Dt/2')],[e('tl'),e('Dt/2')]]
    if style.startswith('set'):
        pts=[[0,0],[0,e('Dt/2')],[e('L'),e('Dt/2')],[e('L'),0]]
    else:
        sh='L-H' if style=='flat-head' else 'L'
        pts += [[e('tl'),e('D/2')]]
        if not fully_threaded:pts += [[e(sh),e('D/2')]]
        if style=='socket-head':
            pts += [[e('L'),e('A/2')],[e('L+H'),e('A/2')],[e('L+H'),0]]
        elif style=='flat-head':pts += [[e('L'),e('A/2')],[e('L'),0]]
        else:
            pts += [[e('L'),e('A/2')],[e('L+side'),e('A/2')]]
            # A flat at the crown keeps a measurable top surface after the socket cut.
            for i in range(1,9):
                t=i/8; angle=t*math.pi/2
                # topology constants sample an approximate crown, not catalogue dimensions.
                top='socket/2+crown_margin' if drive=='TORXPLUS' else 'socket/sqrt(3)+crown_margin'
                pts.append([e(f'L+side+(H-side)*{math.sin(angle):.16g}'),
                            e(f'({top})+(A/2-({top}))*{math.cos(angle):.16g}')])
            pts += [[e('end'),0]]
    add('sketch.create',plane='XY',name='Outline')
    add('sketch.line',points=pts,closed=True)
    if style in ('socket-head','button-head'):
        add('sketch.fillet',points=['l3.end' if fully_threaded else 'l4.end'],radius=e('fillet'))
    add('sketch.finish')
    add('solid.revolve',axis='x',name='Envelope',body_name=body)
    depth='T'
    socketpts=[]
    n=6 if drive=='HEX' else 12
    for i in range(n):
        angle=2*math.pi*i/n
        scale='socket/sqrt(3)' if drive=='HEX' else ('socket/2' if i%2==0 else 'socket/2*valley')
        socketpts.append([e(f'({scale})*{math.cos(angle):.16g}'),e(f'({scale})*{math.sin(angle):.16g}')])
    add('sketch.create',plane='YZ',offset=e('L-T' if style.startswith('set') or style=='flat-head' else 'L+H-T'),name='Drive sketch')
    add('sketch.line',points=socketpts,closed=True)
    add('sketch.finish')
    add('solid.extrude',distance=e(depth),operation='cut',targets=[body],name='Hex socket' if drive=='HEX' else 'Drive lobes (appearance, approximate)')
    if style.startswith('set'):
        # Cup is on the point end x=0. Point diameter C is at x=0, with an
        # approximate lip bevel into the thread envelope.
        # This cut is intentionally separate from the drive, at the opposite end.
        add('sketch.create',plane='XY',name='Cup sketch')
        cuppts=[[0,0],[0,e('cup/2')],[e('cup/2-cup_floor'),e('cup_floor')]] if style=='set-III' else [[0,0],[0,e('cup/2')],[e('cup/2'),0]]
        if style=='set-III':cuppts.append([e('cup/2-cup_floor'),0])
        add('sketch.line',points=cuppts,closed=True)
        add('sketch.finish')
        add('solid.revolve',axis='x',operation='cut',targets=[body],name='Cup interior (appearance, approximate)')
    return cmds


def commands(b):
    v=parameters(b)
    style='set-'+b.point if b.family=='set' else b.family
    cmds=[{'command':'component.create','params':{'name':b.code}}]
    cmds+=geometry(style,b.drive,v,b.code)
    # Select the original external flank away from either socket or bevel.
    x=max(v['cup_bevel'],v['cup']/2)+(v['L']-b.T-max(v['cup_bevel'],v['cup']/2))/2 if b.family=='set' else v['tl']/2
    cmds.append({'command':'solid.thread','params':{'face':[x,v['Dt']/2,0],
        'designation':b.designation,'extent':'length','length':v['tl'],
        'from':[max(v['cup_bevel'],v['cup']/2) if b.family=='set' else 0,v['Dt']/2,0],'name':'M-profile cosmetic thread'}})
    cmds += [{'command':'component.metadata.set','params':{'component':b.code,'part_number':b.code,'description':b.description,'material':'Alloy steel'}},
             {'command':'document.metadata.set','params':{'values':{'part_number':b.code,'description':b.description}}}]
    return cmds


def parse_build(code):
    b=parse(code);return b,commands(b)

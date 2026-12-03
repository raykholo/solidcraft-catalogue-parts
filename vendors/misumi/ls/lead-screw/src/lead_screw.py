"""MISUMI catalogue lead screws and flanged nuts; axis X, overall left end at zero."""
from dataclasses import dataclass, field
from pathlib import Path
import re
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parent.parent / 'data'
def rows(name):
    return [{k:num(v) for k,v in r.items()} for r in read_csv(DATA / (name+'.csv'))]
SHAFTS = {r['D']:r for r in rows('shafts')}
NUTS = {(r['family'],r['d']):r for r in rows('nuts')}
SHAPES = {r['key']:r for r in rows('nut_shapes')}
SUPPORT = {r['D']:r for r in rows('support')}
KEYS = {r['diameter']:r for r in rows('keyways')}
RULE = rows('rules')[0]
APP = {r['key']:r['value'] for r in rows('appearance')}
MESSAGE = 'Expected a catalogue lead screw or flanged nut; unsupported options or dimensions'

class CodeError(ValueError):
    """Invalid or unsupported ordering code, always with a message."""

def refuse(): raise CodeError(MESSAGE)

@dataclass
class Part:
    code: str
    d: dict
    segments: list
    shape: str = ''
    keyway: dict = field(default_factory=dict)
    support: dict = field(default_factory=dict)
    bearing: float = 0
    @property
    def L(self): return sum(length for _,length in self.segments)
    @property
    def description(self):
        return ('MISUMI Economy lead screw ' + self.code + '; pitch ' + f"{self.d['pitch']:g}" +
                ' mm. Thread form (appearance, approximate); nominal cylindrical envelope. '
                'End chamfers and reliefs (appearance, approximate) omitted.')
    @property
    def material(self):
        if self.shape: return 'Copper alloy'
        stainless = 'MTST' in self.code or self.code.startswith(('C-MTSWK','C-MTSWLK'))
        return 'SUS303 equivalent' if stainless else 'S45C equivalent'

def parse(code):
    code = code.strip().upper()
    m = re.fullmatch(r'C-MTS(P?[FNGC])([RL])C(\d+)', code)
    if m:
        key,hand,ds = m.groups()
        if key not in SHAPES: refuse()
        spec = SHAPES[key]
        if int(ds) < spec['min_d'] or (spec['family'],int(ds)) not in NUTS: refuse()
        d = dict(NUTS[spec['family'],int(ds)])
        d['angles'] = spec['angles']
        return Part(code,d,[(d['D1'],d['T']),(d['D'],d['L']-d['T'])],spec['shape'])
    m = re.fullmatch(r'(C-MTS?WL?K)(\d+)-(\d+)-S(\d+)',code)
    if m:
        typ,ds,ls,ss = m.groups()
        D,L,S = int(ds),int(ls),int(ss)
        if D not in SUPPORT: refuse()
        d,r = dict(SHAFTS[D]),dict(SUPPORT[D])
        if not d['step_min_L'] <= L <= d['step_max_L'] or not RULE['min_length'] <= S <= r['S_max']: refuse()
        main = L-r['F']-r['T']-S
        if main < r['min_thread']: refuse()
        return Part(code,d,[(r['R'],r['F']),(D,main),(r['Q'],r['T']),(r['E'],S)],support=r)
    m = re.fullmatch(r'(C-MTST?[RL])([AWKCXVBD]?)(\d+)-(\d+)((?:-[A-Z]+\d+)*)',code)
    if not m: refuse()
    typ,kind,ds,ls,tail = m.groups()
    D,L = int(ds),int(ls)
    if D not in SHAFTS: refuse()
    d = dict(SHAFTS[D])
    if not d['step_min_L' if kind else 'min_L'] <= L <= d['step_max_L' if kind else 'max_L']: refuse()
    pairs = re.findall(r'-([A-Z]+)(\d+)',tail)
    opts = {k:int(v) for k,v in pairs}
    if len(opts) != len(pairs): refuse()
    keykind = kind in ('V','B','D')
    base = {'V':'W','B':'A','D':'C'}.get(kind,kind)
    required = {'':'','A':'SQ','W':'FVSQ','K':'FRTQSE','C':'TQSE','X':'FVTGQSE'}[base]
    required += 'CJ' if keykind else ''
    required += 'B' if kind == 'D' else ''
    if set(opts) != set(required): refuse()
    if base in ('K','C','X') and not d['double_ends']: refuse()
    if keykind and D not in [v for v,r in SHAFTS.items() if r['double_ends']]: refuse()
    allowed = str(d['double_ends'] if keykind or base in ('K','C','X') else d['ends']).split('|')
    for k in ('Q','R','V'):
        if k not in opts: continue
        if k == 'V' and base == 'X':
            if not opts['Q']*RULE['end_min_fraction'] <= opts[k] <= opts['Q']-RULE['end_max_offset']: refuse()
        elif str(opts[k]) not in allowed: refuse()
    if keykind and D == 12 and opts['Q'] == 6: refuse()
    if 'E' in opts:
        offset = RULE['key_E_offset'] if kind == 'D' else RULE['end_max_offset']
        if not opts['Q']*RULE['end_min_fraction'] <= opts['E'] <= opts['Q']-offset: refuse()
        if kind == 'D' and opts['E'] < RULE['key_E_min']: refuse()
    if 'G' in opts and opts['G'] < RULE['min_length']: refuse()
    for length,diameter in [('F','R' if base == 'K' else 'V'),('T','Q'),('S','E' if 'E' in opts else 'Q')]:
        if length in opts:
            size = opts[diameter]
            factor = RULE['small_factor'] if size <= RULE['small_limit'] else RULE['large_factor']
            if not RULE['min_length'] <= opts[length] <= size*factor: refuse()
    left,right = [],[]
    if base == 'W': left=[(opts['V'],opts['F'])]; right=[(opts['Q'],opts['S'])]
    if base == 'A': right=[(opts['Q'],opts['S'])]
    if base == 'K': left=[(opts['R'],opts['F'])]; right=[(opts['Q'],opts['T']),(opts['E'],opts['S'])]
    if base == 'C': right=[(opts['Q'],opts['T']),(opts['E'],opts['S'])]
    if base == 'X': left=[(opts['V'],opts['F']),(opts['Q'],opts['G'])]; right=[(opts['Q'],opts['T']),(opts['E'],opts['S'])]
    main = L-sum(v[1] for v in left+right)
    if main <= 0: refuse()
    keyway = {}
    if keykind:
        dia = opts['E'] if kind == 'D' else opts['Q']
        C,J = opts['C'],opts['J']
        if dia not in KEYS or not KEYS[dia]['width'] < C <= RULE['key_max']: refuse()
        if J != 0 and J < RULE['key_end_gap']: refuse()
        if opts['S']-C-J < RULE['key_gap']: refuse()
        keyway = dict(KEYS[dia],C=C,J=J)
    B = opts.get('B',0)
    if B:
        if opts['Q'] not in (8,10,12,14,15,17): refuse()
        if not RULE['bearing_min'] <= B <= opts['Q']*RULE['bearing_factor'] or B > opts['T']-RULE['bearing_gap']: refuse()
    return Part(code,d,left+[(D,main)]+right,keyway=keyway,bearing=B)

def parameters(s):
    """Numeric model inputs. Unused lengths stay positive; switches suppress their features."""
    fallback=NUTS['standard',14]
    p = dict(L=s.L,main_d=1,main_l=1,main_x=0,flange=0,square=0,flat=0,
             flange_d=fallback['D1'],flange_t=1,square_side=fallback['W1'],flat_w=1,bore=0,bore_d=1,hole_d=1,
             key=0,key_x=0,key_j=0,key_c=1,key_w=1,key_z=0,key_round=0,
             groove=0,groove_x=0,groove_w=1,groove_d=1,
             collar=0,collar_d=1,collar_l=1,bearing_length=s.bearing,clearance=APP['cut_clearance'])
    for n in ('left_outer','left_inner','right_inner','right_outer'):
        p.update({n:0,n+'_d':1,n+'_l':1,n+'_x':0})
    for i in range(4): p.update({f'h{i}':0,f'h{i}_y':0,f'h{i}_z':0})
    if s.shape:
        d=s.d
        p.update(main_d=d['D'],main_l=d['L']-d['T'],main_x=d['T'],
                 flange=int(s.shape!='C'),square=int(s.shape=='C'),flat=int(s.shape in ('N','G')),
                 flange_d=d['D1'],flange_t=d['T'],square_side=d['W1'] if s.shape=='C' else d['D1']*fallback['W1']/fallback['D1'],flat_w=d['D'] if s.shape=='N' else d['W'],
                 bore=1,bore_d=d['d'],hole_d=d['K'])
        import math
        for i,a in enumerate(str(d['angles']).split('|')):
            p.update({f'h{i}':1,f'h{i}_y':d['PCD']/2*math.cos(math.radians(float(a))),f'h{i}_z':d['PCD']/2*math.sin(math.radians(float(a)))})
        return p
    # The largest catalogue diameter is the main screw; all journals are smaller.
    idx = next(i for i,v in enumerate(s.segments) if v[0] == s.d['D'])
    p.update(main_d=s.segments[idx][0],main_l=s.segments[idx][1],main_x=sum(v[1] for v in s.segments[:idx]))
    offsets=[]; x=0
    for dia,length in s.segments:
        offsets.append(x); x+=length
    for i,n in ((idx-1,'left_inner'),(idx-2,'left_outer'),(idx+1,'right_inner'),(idx+2,'right_outer')):
        if 0<=i<len(s.segments): p.update({n:1,n+'_d':s.segments[i][0],n+'_l':s.segments[i][1],n+'_x':offsets[i]})
    if s.keyway:
        k=s.keyway
        p.update(key=1,key_x=s.L-k['J']-k['C'],key_j=k['J'],key_c=k['C'],key_w=k['width'],
                 key_z=k['diameter']/2-k['depth'],key_round=int(k['J']>0))
    if s.support:
        r=s.support
        p.update(groove=1,groove_x=r['F']-r['B']-r['groove_w'],groove_w=r['groove_w'],groove_d=r['groove_d'])
        if r.get('collar_d',0): p.update(collar=1,collar_d=r['collar_d'],collar_l=r['collar_l'])
    return p

def commands(s):
    from .geometry import numeric
    return numeric(parameters(s),s.code,s.description,s.material)

def holes(s):
    p=parameters(s)
    return [(p[f'h{i}_y'],p[f'h{i}_z']) for i in range(4) if p[f'h{i}']]

def parse_build(code):
    s=parse(code)
    return s,commands(s)

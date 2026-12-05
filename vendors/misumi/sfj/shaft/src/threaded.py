"""Threaded-end catalogue families, pages 449-458; no CAD inputs."""
from dataclasses import replace
import re
from . import shaft as sh
from runtime.table import read_csv, num

ROWS = {r['key']: r for r in read_csv(sh.DATA / 'threaded.csv')}
PITCH = {num(r['M']): r for r in read_csv(sh.DATA / 'thread_pitch.csv')}
RULES = {r['name']: num(r['value']) for r in read_csv(sh.DATA / 'thread_rules.csv')}
FAMILIES = {r['family'] for r in ROWS.values()}

def numbers(row, key):
    return tuple(float(x) for x in row[key].split('|') if x)

def parse(code):
    match = sh.CODE.fullmatch(code.strip().upper())
    if not match:
        raise sh.CodeError('expected <type><D>-<L>-F<f>-B<b>-P<p> or the catalogue M/B variant')
    typ, ds, ls, tail = match.groups()
    tr = sh.TYPES[typ]; fam = tr['family']; D = int(ds); L = float(ls)
    row = ROWS.get(f'{fam}_{D}')
    if row is None or (tr['tolerance_class'] == 'f8' and D < 6):
        raise sh.CodeError(f'{typ}{D}: diameter not offered in the threaded-family table')
    if fam == 'TN' and D == 6 and typ not in ('E-SSFTN', 'E-PSSFTN'):
        raise sh.CodeError('D6 tapered threaded shafts are only E-SSFTN and E-PSSFTN (p.457)')
    toks = tail.lstrip('-').split('-') if tail else []
    if any(t.startswith(('PMC','PMS','MMC','MMS','NSC')) for t in toks):
        raise sh.NotModelled('fine-thread alteration requires the pitch selection table referenced at printed page 04-046, absent from the supplied pages')
    def take(prefix):
        if not toks or not re.fullmatch(prefix + r'\d+', toks[0]):
            raise sh.CodeError(f'{typ}: expected {prefix}<integer> in catalogue ordering sequence')
        return int(toks.pop(0)[len(prefix):])
    F = B = P = J = 0
    under = bool(int(row['undercut']))
    if fam == 'AQ':
        B = take('B'); P = D
    else:
        F = take('F')
        if under: P = take('M')
        else: B = take('B'); P = take('P')
    if P not in numbers(row, 'p_options'):
        raise sh.CodeError(f'{typ}{D}: P/M{P} not offered; choices {row["p_options"]}')
    pitch = PITCH[P]; g = num(pitch['g']) if under else 0; MC = num(pitch['MC']) if under else P
    if under:
        B = F - g
        if not RULES['under_fmin'] <= F <= RULES['under_fmax_factor'] * P or (fam != 'AFD' and B < RULES['pitch_min_factor'] * num(pitch['pitch'])):
            raise sh.CodeError('undercut requires 5 <= F <= M x 3 and F - g >= pitch x 3')
    elif fam == 'AQ':
        if not num(row['bmin']) <= B <= num(row['bmax']):
            raise sh.CodeError('B outside equal-diameter thread length range')
        F = B
        B -= 2 * num(pitch['pitch'])
    else:
        if not RULES['fmin'] <= F <= RULES['fmax_factor'] * P:
            raise sh.CodeError('F outside 2 <= F <= P x 5')
        gap = RULES['b_gap_small'] if P <= 6 else RULES['b_gap_medium'] if P <= 10 else RULES['b_gap_large']
        if B != 0 and not RULES['pitch_min_factor'] * num(pitch['pitch']) <= B <= F - gap:
            if not (fam == 'TN' and D == P and B == F):
                raise sh.CodeError('B requires pitch x 3 <= B <= F minus the catalogue thread relief allowance, or B0')
        if fam == 'TN' and D == P and B == F: B = F - 2 * num(pitch['pitch'])
    N = 0
    if int(row['tapped']):
        # M2.6 has no published pitch in these pages; refuse explicitly rather than inventing one.
        if toks and toks[0] == 'N2.6':
            raise sh.NotModelled('N2.6: pitch not printed in the supplied catalogue pages')
        N = take('N')
        if N not in numbers(row, 'n_options'):
            raise sh.CodeError(f'N{N} not offered for D{D}')
        if RULES['tap_l_factor'] * N > L:
            raise sh.CodeError('tapped threaded shaft requires N x 3 <= L')
    if fam == 'TN':
        J = take('J')
        if not num(row['jmin']) <= J <= num(row['jmax']) or L - J < RULES['taper_remaining']:
            raise sh.CodeError('J outside catalogue range or L - J < 20')
    if not num(row['lmin']) <= L <= num(row['lmax']):
        raise sh.CodeError(f'L outside {row["lmin"]}..{row["lmax"]} for {typ}{D}')
    if num(row['ymax']) and L + F > num(row['ymax']):
        raise sh.CodeError('overall length F + L exceeds (Y) maximum')
    for token in toks:
        if token.startswith(('PMC','PMS','MMC','MMS','NSC')):
            raise sh.NotModelled('fine-thread alteration requires the pitch selection table referenced at printed page 04-046, absent from the supplied pages')
        if token.startswith('KC'):
            raise sh.NotModelled('KC keyway section dimensions are not printed on these pages; no inferred keyway geometry')
    # RC/WRC remove two perpendicular flats, with the table b1 and h.
    rc = []; rest = []; i = 0
    while i < len(toks):
        t = toks[i]; i += 1
        if re.fullmatch(r'(?:WRC|RC)\d+', t):
            if not 10 <= D <= 30: raise sh.CodeError('RC/WRC applies only to D10-30')
            both = t.startswith('WRC'); pos = int(t[3:] if both else t[2:]); positions = [pos]
            if both:
                if i >= len(toks) or not re.fullmatch(r'Y\d+', toks[i]): raise sh.CodeError('WRC needs Y<position>')
                positions.append(L-int(toks[i][1:])); i += 1
            b1 = RULES['rc_b1_small'] if D <= 20 else RULES['rc_b1_25'] if D == 25 else RULES['rc_b1_30']
            h = RULES['rc_h_small'] if D == 10 else RULES['rc_h_large']
            for k,p in enumerate(positions):
                x = p if not both or k == 0 else p-b1
                if x < 0 or x+b1 > L or ((int(row['flat']) or both) and min(pos,L-p if k else pos) < 2):
                    raise sh.CodeError('RC/WRC position does not fit in L or violates minimum position 2')
                for axis in ('Y','Z'):
                    rc.append(dict(kind='rc',x0=x,x1=x+b1,axis=axis,depth=h,r=D/2))
            if any(x.startswith(('RC','WRC')) for x in rest): raise sh.CodeError('RC and WRC cannot be combined or repeated')
            rest.append('WRC' if both else 'RC')
        else: rest.append(t)
    if sum(t in ('RC','WRC') for t in rest)>1: raise sh.CodeError('RC and WRC cannot be combined or repeated')
    plain = [t for t in rest if t not in ('RC','WRC')]
    if fam == 'TN' and any(t != 'LKC' for t in plain): raise sh.CodeError('tapered threaded type offers only LKC')
    if fam == 'AQ':
        for token in plain:
            if re.fullmatch(r'(?:SC|WSC|X)1', token):
                raise sh.CodeError('SC/WSC/X positions are zero or at least 2 on equal-diameter threaded shafts')
    if fam == 'AQ' and 'LKC' in plain: raise sh.CodeError('LKC is not offered for equal-diameter threaded shafts')
    if int(row['flat']) and not any(re.fullmatch(r'SC\d+',t) for t in plain): raise sh.CodeError('this threaded family requires SC<position>')
    if fam in ('AN','AD','AZ','AFD','AFZ','AQ'):
        for t in plain:
            if fam != 'AQ' and re.fullmatch(r'(?:WFC|FC)\d+',t) and int(re.sub(r'\D','',t)) > 3*D: raise sh.CodeError('FC/WFC must not exceed 3 x D for this family')
        if any(re.fullmatch(r'A\d+',t) for t in plain) and not any(t.startswith('WFC') for t in plain): raise sh.CodeError('FC is positioned from the right end with E')
    if fam in ('AS','AFS','AZ','AFZ','AD') and any(t.startswith('WSC') for t in plain): raise sh.CodeError('WSC is not offered for this threaded family')
    if fam in ('AN','AQ','AFD') and any(t.startswith('SX') for t in plain): raise sh.CodeError('SX is not offered for this threaded family')
    if 'LKC' in plain and fam in ('AN','AD','AZ','AFD','AFZ'):
        if D-P <= RULES['lkc_gap']: raise sh.CodeError('LKC is not applicable when D - P/M <= 2')
        if int(row['tapped']) and L > RULES['lkc_max']: raise sh.CodeError('LKC maximum L is 200 for threaded and tapped shafts')
    if fam == 'TN' and 'LKC' in plain and D == P: raise sh.CodeError('LKC is not applicable when D = P')
    # Reuse the existing flat construction; catalogue range checks above own this family's L.
    proxy = 'E-PSFJ' + str(D) + '-' + ls + ''.join('-'+t for t in plain)
    s = sh.parse(proxy, _thread_family=fam,
                 _thread_range=(num(row["lmin"]), num(row["lmax"])))
    s.code=code.strip().upper();s.type=typ;s.family=fam;s.F=F;s.P=P;s.ymax=num(row['ymax']) or None
    s.tolerance_class=tr['tolerance_class'];s.tol=sh.D_TABLE[D][1 if s.tolerance_class=='f8' else 0]
    s.material=tr['material'];s.hardness=tr['hardness'];s.surface=tr['surface']
    s.flats += rc
    if N:
        s.taps=[dict(M=N,face=L,dir=-1,depth=RULES['tap_factor']*N,label='right')];s.tapped=True;s.M=N
    spans = sorted({(f['x0'], f['x1']) for f in s.flats})
    if N: spans.append((L - RULES['tap_factor']*N, L)); spans.sort()
    if any(b[0]-a[1] <= 2 for a,b in zip(spans, spans[1:])):
        raise sh.CodeError('machined parts require more than 2 mm spacing')
    s.external=dict(M=P,B=B,g=g,MC=MC,J=J,pitch=num(pitch['pitch']))
    return s

def commands(s):
    # The normal builder handles the cylinder, tapped opposite end and all flats.
    base=replace(s,F=0,T=0,external={})
    cmds=sh.commands(base)
    x=s.external; added=[]
    def add(command,**params): added.append(dict(command=command,params=params))
    if x['g']:
        add('solid.cylinder',diameter=x['MC'],height=x['g'],base=[-x['g'],0,0],axis='X',operation='join',targets=[s.code],name='Thread undercut')
    if s.F > x['g']:
        add('solid.cylinder',diameter=s.P,height=s.F-x['g'],base=[-s.F,0,0],axis='X',operation='join',targets=[s.code],name='Threaded end')
    if x['B']:
        add('solid.thread',face=[-s.F+(s.F-x['g'])/2,s.P/2,0],designation=f'M{s.P:g}',extent='length',length=x['B'],**{'from':[-s.F,s.P/2,0]},name='External thread')
    if x['J']:
        import math
        # Cut the annular wedge at the right end; J is part of L.
        tip = s.D/2 - x['J'] * math.tan(math.radians(RULES['taper_angle']))
        add('sketch.create',plane='XY',name='Taper profile')
        add('sketch.line',points=[[s.L-x['J'],s.D/2],[s.L,s.D/2],[s.L,tip]],closed=True)
        add('sketch.finish')
        add('solid.revolve',axis='x',operation='cut',targets=[s.code],name='End taper')
        add('browser.visibility',items=['Taper profile'],visible=False)
    cmds[2:2]=added
    # Metadata must describe the external end as well.
    for c in cmds:
        if c['command']=='component.metadata.set':c['params']['description']=s.description
        if c['command']=='document.metadata.set':c['params']['values']['description']=s.description
    return cmds

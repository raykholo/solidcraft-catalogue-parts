"""Configuration rows read exclusively from the catalogue CSV."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.table import read_csv, num
REVOLVES=['Plain','Grooved','Round0']
FLANGES=['Square','Compact']
HOLEVARS=[('Round0',1),('Square',3),('Compact',4)]
def feature_names():
    return [f'{p}{v}' for v in REVOLVES for p in ('Profile','Revolve')] + [v+s for v in FLANGES for s in ('Sketch','Flange')] + [f'Hole{v}{side}{i}' for v,k in HOLEVARS for side in ('Near','Far') for i in (1,2,3,4)]
def g(x): return f'{x:g}'
def make_rows():
    out=[]
    raw_rows = read_csv(HERE.parent/'data/dimensions.csv')
    refs = {r['shape']: {k: num(v) if k not in ('shape','source','page','status') else v for k,v in r.items()} for r in raw_rows if r['dr'] == '6'}
    flange, square, compact, groove = (refs[k] for k in ('round','square','compact','straight'))
    for n,raw in enumerate(raw_rows,1):
        r={k:num(v) if k not in ('shape','source','page','status') else v for k,v in raw.items()}
        shape=r['shape']; dr=int(r['dr'])
        p=dict(double=0,rowno=n,kind={'straight':0,'round':1,'square':3,'compact':4}[shape],od=r['D'],blen=r['L'],bore=dr,opp=1,plated=1,
               fl_h=r['H'] or flange['H'],fl_t=r['T'] or flange['T'],hole_d=r['d'] or flange['d'],cb_d=r['d1'] or flange['d1'],cb_t=r['t'] or flange['t'],
               pcd=r['pcd'] or flange['pcd'],sq_w=r['sq_w'] or square['sq_w'],cp_a=r['A'] or compact['A'],cp_f=r['F'] or 0,cp_w=r['width'] or compact['width'],
               x0=0,g_b=r['B'] or groove['B'],g_w=r['W'] or groove['W'],g_d1=r['D1'] or groove['D1'])
        rev='Grooved' if shape=='straight' else 'Round0' if shape=='round' else 'Plain'
        feats={f'Profile{rev}',f'Revolve{rev}'}
        if shape in ('square','compact'): feats |= {shape.title()+'Sketch',shape.title()+'Flange'}
        if shape!='straight':
            hv='Round0' if shape=='round' else shape.title()
            feats |= {f'Hole{hv}Far{i}' for i in ((1,4) if shape=='compact' and not p['cp_f'] else (1,2,3,4))}
        out.append(dict(name=f'dimensions-{shape}-{dr}',params=p,features=feats,lengths=[r['L']],opp=[1],plated=[1],source=r['source'],page=r['page'],status=r['status']))
    return out

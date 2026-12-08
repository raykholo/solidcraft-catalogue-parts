import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG = HERE / "roller"
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
from roller import ROWS,geometry
from runtime.parametric.kit import build_model
def build():
    keys=['D', 'd', 'T', 'L', 'ell', 'e1', 'D1', 'M', 'H', 'F', 'lip', 'b', 't']; first=next(iter(ROWS.values()))
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(first[k]),unit='mm')) for k in keys]
    cmds += [dict(command='component.create',params=dict(name='Roller'))]+geometry({**{k:k for k in keys},'M':3})[:16]
    features=['Flange left','Flange right','Keyway']
    for m in sorted({r['M'] for r in ROWS.values()}):
        holes=geometry({**{k:k for k in keys},'M':m})[16:]
        features += [c['params']['name'] for c in holes];cmds+=holes
    rows=[]
    for code,r in ROWS.items():
        values={'param:'+k:str(r[k])+' mm' for k in keys}
        for n in features:
            values['suppress:'+n]= bool(r['crown']) if n.startswith('Flange') else (not r['keyed'] if n=='Keyway' else not n.endswith('M'+str(r['M'])))
        rows.append((code,values))
    build_model(HERE/'roller','roller.sc',cmds,keys,features,rows,lambda ids:[],rows[0][0])
if __name__=='__main__': build()

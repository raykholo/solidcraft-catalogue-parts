import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG = HERE / "roller"
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
from roller import ROWS,geometry
from runtime.parametric.kit import build_model
def build():
    keys=['D','d','L','H','K','M','ell','b','t']; first=next(iter(ROWS.values()))
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(first[k]),unit='mm')) for k in keys]
    cmds += [dict(command='component.create',params=dict(name='Roller'))]+geometry({k:k for k in keys}, threads=False)
    features=[]
    for m in [3,5]:
        holes=geometry({**{k:k for k in keys},'M':m})[-4:]
        for c in holes:
            c['params']['name']+=' M'+str(m)
            features.append(c['params']['name'])
        cmds+=holes
    rows=[ (code,{'param:'+k:str(r[k])+' mm' for k in keys} | {'suppress:'+n: not n.endswith('M'+str(r['M'])) for n in features}) for code,r in ROWS.items()]
    build_model(HERE/'roller','roller.sc',cmds,keys,features,rows,lambda ids:[],rows[0][0])
if __name__=='__main__': build()

import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG = HERE / "roller"
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
from roller import ROWS,geometry
from runtime.parametric.kit import build_model
def build():
    keys=['D', 'T', 'L', 'd', 'P', 'dh', 'B', 'offset', 'H', 'F', 'lip']; first=next(iter(ROWS.values()))
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(first[k]),unit='mm')) for k in keys]
    cmds += [dict(command='component.create',params=dict(name='Roller'))]+geometry({k:k for k in keys})
    features=['Seat right','Flange left','Flange right','Bearing right (appearance, approximate internals)','Bearing right bore']
    rows=[(code,{'param:'+k:str(r[k])+' mm' for k in keys}|{'suppress:'+n: (not r['F'] if n.startswith('Flange') else r['count']==1) for n in features}) for code,r in ROWS.items()]
    build_model(HERE/'roller','roller.sc',cmds,keys,features,rows,lambda ids:[],rows[0][0])
if __name__=='__main__': build()

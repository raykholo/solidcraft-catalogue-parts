import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG = HERE / "roller"
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
from roller import ROWS,geometry
from runtime.parametric.kit import build_model
def build():
    keys=['D','d','L','d1','D1','B','H','F','lip','X','Y','Z']
    def values(r):return dict(r,L=r['Lmin'],H=0,F=r['F'] or r['D']+1,lip=r['lip'] or 2,X=7,Y=5,Z=2)
    first=values(next(iter(ROWS.values())))
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(first[k]),unit='mm')) for k in keys]
    cmds += [dict(command='component.create',params=dict(name='Roller'))]+geometry({k:k for k in keys})
    features=['Groove','Flange left','Flange right']
    rows=[(code,{'param:'+k:str(values(r)[k])+' mm' for k in keys}|{'suppress:'+n:r['mode']!=('groove' if n=='Groove' else 'flange') for n in features}) for code,r in ROWS.items()]
    build_model(PKG,'roller.sc',cmds,keys,features,rows,lambda ids:[],rows[0][0])
if __name__=='__main__':build()

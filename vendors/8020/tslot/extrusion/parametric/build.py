"""Build one configured model with nine section topologies and free cut length."""
import importlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.kit import build_model
ext=importlib.import_module('vendors.8020.tslot.extrusion.src.ext')
PKG=HERE/'extrusion'

def build():
    cmds=[{'command':'parameters.add','params':{'name':'length','expression':'1219.2','unit':'mm'}}, {'command':'component.create','params':{'name':'Extrusion'}}]
    keys=list(ext.pr.ROWS);features=[]
    for key in keys:
        for f in features: cmds.append({'command':'timeline.suppress','params':{'feature':f,'suppressed':True}})
        cmds+=ext.sketch(key)
        cmds.append({'command':'solid.extrude','params':{'distance':'length','name':'Extrusion'+key,'body_name':'Extrusion'+key}})
        features+=['Profile'+key,'Extrusion'+key]
    rows=[(key,{'param:length':'1219.2',**{'suppress:'+f:not f.endswith(key) for f in features}}) for key in keys]
    build_model(PKG,'extrusion.sc',cmds,['length'],features,rows,lambda ids: [],'1010')

if __name__=='__main__': build()

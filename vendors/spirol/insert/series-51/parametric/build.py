"""Build configuration-driven insert geometry; one thread alternative per designation."""
import sys,importlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric.kit import build_model

PKG = HERE / HERE.parent.name

def build():
    mod=importlib.import_module("vendors.spirol.insert."+HERE.parent.name+".src.insert")
    rows=list(mod.ROWS.values()); seed=mod.Part(rows[0]['code'],rows[0])
    cmds=mod.commands(seed)
    # Metadata belongs to the inserted occurrence, supplied by the resolver.
    cmds=[c for c in cmds if c['command'] not in ['solid.thread','component.metadata.set','document.metadata.set']]
    columns=[c['params']['name'] for c in cmds if c['command']=='parameters.add']
    features=[]; thread_names={}
    for r in rows:
     designation=r['designation']
     if designation in thread_names:continue
     name='Thread '+designation; thread_names[designation]=name; features.append(name)
     cmds.append({'command':'parameters.change','params':{'changes':{n:str(r[n]) for n in columns}}})
     t=next(c for c in mod.commands(mod.Part(r['code'],r)) if c['command']=='solid.thread')
     t['params']['name']=name;cmds.append(t)
     cmds.append({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}})
    configs=[]
    for r in rows:
     vals={'param:'+n:str(r[n]) for n in columns}
     vals.update({'suppress:'+f:f!=thread_names[r['designation']] for f in features})
     configs.append((r['code'],vals))
    from runtime.parametric.capabilities import supports_thread_parameter
    from runtime.parametric.thread_table import adopt, write_plan
    adopted = supports_thread_parameter()
    if adopted:
     cmds,columns,features,configs=adopt(cmds,columns,features,configs,[("metric_thread",[v for k,v in thread_names.items() if k.startswith('M')]), ("unified_thread",[v for k,v in thread_names.items() if not k.startswith('M')])])
    build_model(HERE/HERE.parent.name,HERE.parent.name+'.sc',cmds,columns,features,configs,lambda ids:[],rows[0]['code'])
    if adopted:
     write_plan(HERE/HERE.parent.name,cmds,configs)

if __name__ == "__main__":
    build()

"""Build one parameter-driven design with catalogue configurations and feature suppression."""
import os,sys,csv,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
(ROOT/'.lane').mkdir(exist_ok=True)
os.environ['TMPDIR']=str(ROOT/'.lane')
from runtime import registry
from runtime.parametric.kit import build_model
G=registry.find('C-SPA25B17-S-9');sp=G.module('sprocket')
PKG=HERE/'sprocket'

def build():
    parts=[sp.parse(c) for c in sp.SIZES];seed=next(p for p in parts if p.values['teeth']==35);v=seed.values
    cmds=[{'command':'parameters.add','params':dict(name=k,expression=str(x),unit='' if k in ('teeth','keyed','msize','tap_angle_deg') else 'mm')} for k,x in v.items()]
    cmds+=sp.commands(seed,True)
    features=[f'{kind}{i} {sp.APPX}' for i in range(35) for kind in ('Seat','Flank')]+['Keyway']+[f'Tap{m}_{j} {sp.APPX}' for m in (4,5,6,8,10) for j in range(2)]
    def on(p,f):
        n=p.values
        if f.startswith(('Seat','Flank')):return int(f.split()[0].removeprefix('Seat').removeprefix('Flank'))<n['teeth']
        if f=='Keyway':return bool(n['keyed'])
        return n['keyed'] and int(f.split('_')[0][3:])==n['msize']
    rows=[]
    for p in parts:
        vals={f'param:{k}':str(x) for k,x in p.values.items()}
        vals.update({f'suppress:{f}':not on(p,f) for f in features});rows.append((p.code,vals))
    def rules(ids):
        result=[]
        for f in features:
            if f.startswith(('Seat','Flank')):cond=dict(type='parameter',parameter='teeth',operator='gt',expression=f.split()[0].removeprefix('Seat').removeprefix('Flank'))
            elif f=='Keyway':cond=dict(type='parameter',parameter='keyed',operator='eq',expression='1')
            else:cond=dict(type='all',conditions=[dict(type='parameter',parameter='keyed',operator='eq',expression='1'),dict(type='parameter',parameter='msize',operator='eq',expression=f.split('_')[0][3:])])
            for off in (False,True):result.append(dict(id=f.replace(' ','_')+str(off),name=f+str(off),condition=dict(type='not',condition=cond) if off else cond,effect=dict(type='drive_suppression',feature=ids[f],value=off)))
        return result
    build_model(PKG,'sprocket.sc',cmds,list(v),features,rows,rules,parts[0].code)

    from pkgfiles import write
    write(PKG,HERE.parent/'data')

if __name__=='__main__':build()

"""Build a single expression-driven catalogue model; run on a worker."""
import importlib,sys,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric.process import run_build
B=importlib.import_module('vendors.misumi.bearing.angular-contact.src.bearing')
NAME='angular-contact'
def build():
    pkg=HERE/NAME
    work=ROOT/'.lane'/('build-'+NAME); work.mkdir(parents=True,exist_ok=True)
    rs=B.rows(); first=B.support(rs[0]); numeric=[k for k,v in rs[0].items() if isinstance(v,(float,int))]
    cmds=[]
    def add(c,**p): cmds.append(dict(command=c,params=p))
    for k in numeric: add('parameters.add',name=k,expression=str(rs[0][k]),unit='' if k in ('count','angle') else 'mm')
    kinds=list(dict.fromkeys(r['kind'] for r in rs)); features=[]
    for kind in kinds:
        if features:
            for f in features: add('timeline.suppress',feature=f,suppressed=True)
        b=B.support(dict(rs[0],kind=kind))
        geom=B.geometry(b,True)
        suffix=' '+kind
        names={c['params']['name']:c['params']['name']+suffix for c in geom if 'name' in c['params']}
        for c in geom:
            for key in ('name','body_name'):
                if key in c['params']: c['params'][key]=names[c['params'][key]]
            cmds.append(c)
            if c['command'].startswith('solid.'): features.append(c['params']['name'])
    run_build(cmds,save=work/'stage.sc',workdir=work)
    cfg=[dict(command='config.configure',params=dict(params=numeric,features=features))]
    for r in rs:
        vals={'param:'+k:str(r[k]) for k in numeric}
        vals.update({'suppress:'+f:not f.endswith(' '+r['kind']) for f in features})
        cfg.append(dict(command='config.row',params=dict(name=r['code'],values=vals)))
    cfg.append(dict(command='config.activate',params=dict(row=rs[0]['code'])))
    run_build(cfg,src=work/'stage.sc',save=pkg/(NAME+'.sc'),workdir=work)
if __name__=='__main__': build()

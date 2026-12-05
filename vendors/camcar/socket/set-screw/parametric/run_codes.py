#!/usr/bin/env python3
"""Compare independent Python builds with saved parameter-driven configurations."""
import argparse,json,sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE))
from build import modules,topology
from runtime.parametric import cli,measure,spec_check
from runtime.parametric.package import Package
from runtime.sc import slug

def run(packages,out):
    mod,check=modules();out.mkdir(parents=True,exist_ok=True)
    result={'generator':'camcar.'+('pin.dowel-pin' if HERE.parent.name=='dowel-pin' else 'socket.set-screw'),'valid':[],'rejects':[],'rebuild':[],'blocked':[]}
    built=[]
    for line in (HERE.parent/'codes.txt').read_text().splitlines():
        line=line.split(' #',1)[0].strip()
        if not line or line.startswith('#'):continue
        invalid=line.startswith('!');code=line[1:] if invalid else line
        try:p=mod.parse(code);message=None
        except ValueError as e:message=str(e)
        if invalid:
            pkg=next(packages.iterdir())
            response=Package(pkg,typed_code_field='raw').parse(code)
            result['rejects'].append({'code':code,'python':message,'parametric':None if response['ok'] else response['message']});continue
        if message:raise ValueError(code+': '+message)
        pkg=packages/topology(p);response=Package(pkg,typed_code_field='raw').parse(code)
        if not response['ok']:raise ValueError(response)
        work=out/slug(code);work.mkdir(parents=True,exist_ok=True)
        py=work/'python.sc';pa=work/'parametric.sc'
        _,error=cli(mod.commands(p),save=py,workdir=work)
        if error:raise RuntimeError(error)
        commands=[{'command':'config.activate','params':{'row':response['configuration']}},{'command':'parameters.change','params':{'changes':response['parameters']}}]
        _,error=cli(commands,src=pkg/'model.sc',save=pa,workdir=work)
        if error:raise RuntimeError(error)
        rp=check.check(p,py,str(work));rq=spec_check(check,p,pa,work,'Body',p.code)
        ps=f'{sum(x[0] for x in rp.rows)}/{len(rp.rows)}';qs=f"{rq['rows']-len(rq['failed'])}/{rq['rows']}"
        result['valid'].append({'code':code,'python':measure(py,work,'python',threads=False),'parametric':measure(pa,work,'parametric',threads=False),'spec_python':ps,'spec_parametric':qs})
        built.append((p,pa,pkg,response,work))
    # Rebuild a saved part to another catalogue configuration, including coordinate and thread values atomically.
    for first,second in zip(built,built[1:]):
        p,pa,pkg,response,work=first;q,qa,qpk,qresponse,qwork=second
        if pkg!=qpk:continue
        changed=work/'changed.sc'
        commands=[{'command':'config.activate','params':{'row':qresponse['configuration']}},{'command':'parameters.change','params':{'changes':qresponse['parameters']}}]
        _,error=cli(commands,src=pa,save=changed,workdir=work)
        if error:raise RuntimeError(error)
        result['rebuild'].append({'label':p.code+' -> '+q.code,'direct':measure(qa,qwork,'direct',threads=False),'changed':measure(changed,work,'changed',threads=False)})
    (out/'faithfulness.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--packages',type=Path,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args();run(args.packages,args.out)

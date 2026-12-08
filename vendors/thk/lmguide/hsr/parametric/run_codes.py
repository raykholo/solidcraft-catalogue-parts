"""Release-only parity harness. Differences remain failures in faithfulness.json."""
import importlib
import json
import sys
from pathlib import Path
import build
from runtime import registry, sc
from runtime.parametric import kit
from runtime.parametric.results import convert
from runtime.parametric.package import Package

def main():
    build.PKG=Path(sys.argv[2]);out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    gen=registry.Generator(build.HERE.parent)
    result={'codes':[],'refusals':[],'rebuilds':[],'descriptions':[],'roundtrip':[]}
    checker=importlib.import_module('vendors.thk.lmguide.hsr.src.check')
    for line in gen.codes():
        code=line.code
        try:
            part,_=gen.build(code)
        except ValueError as e:
            # An unlisted topology has no package. Keep that mismatch visible.
            matches=[p for p in build.PKG.iterdir() if code.lower().startswith(p.name)]
            reply=Package(max(matches,key=lambda p:len(p.name)) if matches else next(build.PKG.iterdir())).parse(code)
            result['refusals'].append({'code':code,'python':str(e),'parametric':reply.get('message','ACCEPTED')})
            continue
        row={'code':code}
        try:
            model=part.block['model']
            pkg=build.PKG/model.lower();reply=Package(pkg).parse(code)
            if not reply.get('ok'):raise ValueError(reply)
            tag=sc.slug(code);py,cmds=gen.build(code)
            direct,_=sc.run_script(cmds,out,tag+'.python')
            row['python']=kit.call_measure(str(direct),out,tag+'.python')
            rows=checker.check(py,direct,str(out));row['python_spec']={'rows':len(rows.rows),'failed':[r[1] for r in rows.rows if not r[0]]}
            commands=[{'command':'config.activate','params':{'row':reply['configuration']}}, {'command':'parameters.change','params':{'changes':{k:str(v) for k,v in reply['parameters'].items()}}}]
            param=out/(tag+'.parametric.sc')
            kit.cli_or_exit(commands,src=pkg/'hsr.sc',save=param,workdir=out)
            row['parametric']=kit.call_measure(str(param),out,tag+'.parametric')
            rows=checker.check(py,param,str(out));row['parametric_spec']={'rows':len(rows.rows),'failed':[r[1] for r in rows.rows if not r[0]]}
        except Exception as e:row['parametric']={'error':str(e)}
        result['codes'].append(row)
    (out/'results.json').write_text(json.dumps(result,indent=2))
    (out/'faithfulness.json').write_text(json.dumps(convert(result,gen.id,[]),indent=2))
if __name__=='__main__':main()

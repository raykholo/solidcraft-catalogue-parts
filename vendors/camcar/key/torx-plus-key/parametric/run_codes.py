"""Run all catalogue configurations through Python and native parametric models."""
from pathlib import Path
import sys,importlib.util,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from runtime.parametric import cli, measure, spec_check, rhai
from runtime.parametric.results import measurement, spec

def load(name,file):
    s=importlib.util.spec_from_file_location(name,file);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
# Load the generator as a package so the spec check's relative import works.
package=load('keysrc',HERE.parent/'src/__init__.py')
k=load('keysrc.key',HERE.parent/'src/key.py')
check=load('keysrc.check',HERE.parent/'src/check.py')
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
r={'generator':'camcar.key.'+HERE.parent.name,'valid':[],'rejects':[],'rebuild':[], 'blocked':[{'what':'generator.parse native registration','needs':'native package registration and parse capability verification'}]}
def run(cmds,path,src=None):
    _,error=cli(cmds,src=src,save=path,workdir=out/'work')
    if error:raise RuntimeError(error)
for line in (HERE.parent/'codes.txt').read_text().splitlines():
    code=line.split('#')[0].strip()
    if not code:continue
    if code.startswith('!'):
        code=code[1:]
        try:k.parse(code);message=None
        except ValueError as e:message=str(e)
        response=rhai(HERE/HERE.parent.name,'resolve',{'code':code})
        r['rejects'].append({'code':code,'python':message,'parametric':response.get('message')})
        continue
    s=k.parse(code);pkg=HERE/HERE.parent.name
    response=rhai(pkg,'resolve',{'code':code})
    if not response.get('ok'):raise RuntimeError(response)
    configuration=response['value']['configuration']
    py=out/'python.sc';pa=out/'parametric.sc'
    run(k.commands(s),py)
    run([{'command':'config.activate','params':{'row':configuration}}],pa,src=pkg/'model.sc')
    ps=spec_check(check,s,py,out,s.code,s.code);qs=spec_check(check,s,pa,out,'Key',s.code)
    if ps['failed'] or qs['failed']:raise RuntimeError({'code':code,'python':ps,'parametric':qs})
    r['valid'].append({'code':code,'python':measurement(measure(py,out,'python',threads=False)), 'parametric':measurement(measure(pa,out,'parametric',threads=False)), 'spec_python':spec(ps),'spec_parametric':spec(qs)})
(out/'faithfulness.json').write_text(json.dumps(r,indent=2)+'\n')

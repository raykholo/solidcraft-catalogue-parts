"""Compare every catalogue row and free-length saved-model rebuild, without relaxing checks."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.registry import Generator
from runtime.sc import run_script,slug
from runtime.parametric import cli,measure,spec_check
from runtime.parametric.package import Package
G=Generator(Path(__file__).resolve().parents[1]);S=G.module("section");C=G.module("check")
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
base,_=run_script(S.commands(S.parse(next(iter(S.ROWS))),True),str(out),"hss")
pkg=Package(Path(__file__).resolve().parent/"hss",no_match=lambda c:S.MESSAGE)
report=dict(generator=G.id,valid=[],rejects=[],rebuild=[],blocked=[])
def spec(part,path,tag):
    r=C.check(part,path,str(out));return f"{sum(bool(x[0]) for x in r.rows)}/{len(r.rows)}"
def pm_spec(s,path):
    r=spec_check(C,s,path,out,next(iter(S.ROWS)),s.code)
    return f"{r['rows']-len(r['failed'])}/{r['rows']}"
for line in G.codes():
    if not line.valid:
        try:S.parse(line.code);msg=None
        except ValueError as e:msg=str(e)
        resolved=pkg.parse(line.code)
        report["rejects"].append(dict(code=line.code,python=msg,parametric=resolved.get("message")))
        continue
    s=S.parse(line.code);tag=slug(line.code)
    py,_=run_script(S.commands(s),str(out),tag+"-python")
    resolved=pkg.parse(line.code)
    if not resolved["ok"]:raise RuntimeError(resolved)
    params=resolved["parameters"]
    changes=[{"command":"parameters.change","params":{"changes":{k:str(v) for k,v in params.items()}}}]
    target=out/(tag+"-parametric.sc")
    _,err=cli(changes,src=base,save=target,workdir=out)
    if err:raise RuntimeError(err)
    report["valid"].append(dict(code=line.code,python=measure(py,out,tag+"-py"),parametric=measure(target,out,tag+"-pm"),spec_python=spec(s,py,tag),spec_parametric=pm_spec(s,target)))
    if not report["rebuild"]:
        s.length=1234
        direct,_=run_script(S.commands(s),str(out),"length-direct")
        edited=out/"length-edited.sc"
        _,err=cli([{"command":"parameters.change","params":{"changes":{"length":"1234"}}}],src=target,save=edited,workdir=out)
        if err:raise RuntimeError(err)
        report["rebuild"].append(dict(label="free length 1000 to 1234 mm",direct=measure(direct,out,"direct"),changed=measure(edited,out,"edited")))
    (out/"faithfulness.json").write_text(json.dumps(report,indent=2)+"\n")
# The refusals listed after the last valid code belong in the report too.
(out/"faithfulness.json").write_text(json.dumps(report,indent=2)+"\n")

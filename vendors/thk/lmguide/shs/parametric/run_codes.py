"""Compare independent resolver geometry with Python; retain every failure for review."""
import sys, importlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric import kit as pk
cat=importlib.import_module('vendors.thk.lmguide.shs.src.catalogue')

def main(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 g=pk.Gen('thk.lmguide.shs','SHS25LC2SS+1240LP',HERE/'shs-guideway','shs-guideway.sc',lambda runner,res,code:cat.parse(code))
 runner=pk.Runner(g); rows=[]
 for line in runner.gen.codes():
  code=line.code; row={'code':code,'invalid':not line.valid,'passed':False}
  try:
   result=runner.resolve(code)
   if not line.valid:
    try:cat.parse(code);py='accepted'
    except ValueError as e:py=str(e)
    row.update(python=py,parametric=result,passed=result[0]=='refused' and result[2]==py)
   elif result[0]!='ok':row['error']=result
   else:
    res=result[1];res['properties']={'part_number':code,'description':'THK SHS catalogue envelope','material':'steel'}
    part,path=runner.python_part(code,out)
    row['python']=runner.measure(path,out,pk.scrun.slug(code)+'.python')
    row['python_spec']=runner.spec_check(part,path,out,code)
    host,wc,err=runner.insert_code(res,out,pk.scrun.slug(code))
    if err:row['error']=err
    else:
     row['parametric']=runner.measure(host,out,pk.scrun.slug(code)+'.parametric')
     row['parametric_spec']=runner.spec_check(part,host,out,code)
     a,b=row['python'],row['parametric']
     # Keep complete measured replies; never turn missing values or check errors into passes.
     row['passed']=a==b and not row['python_spec']['failed'] and not row['parametric_spec']['failed']
  except Exception as e:row['error']=str(e)
  rows.append(row)
 (out/'comparison.json').write_text(json.dumps(rows,indent=2))
 from runtime.parametric.results import convert
 codes=[];refusals=[]
 for row in rows:
  if row['invalid']:
   state=row.get('parametric')
   refusals.append(dict(code=row['code'],python=row.get('python','ERROR'),parametric=state[2] if isinstance(state,tuple) and state[0]=='refused' else 'ERROR'))
  else:
   item=dict(row)
   if 'error' in item:item['parametric']={'error':str(item['error'])}
   codes.append(item)
 verdict=convert(dict(codes=codes,refusals=refusals),'thk.lmguide.shs',[])
 (out/'faithfulness.json').write_text(json.dumps(verdict,indent=2))
 if not all(r['passed'] for r in rows):raise SystemExit('SHS comparison has failures; see comparison.json')
if __name__=='__main__':main(sys.argv[1])

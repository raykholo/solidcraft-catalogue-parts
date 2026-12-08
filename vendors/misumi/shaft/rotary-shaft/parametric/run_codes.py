"""Independent Rhai resolution, configuration insertion and shared verdict output."""
from pathlib import Path
import argparse
import importlib
import json
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime import fieldtemplate, registry, sc
from runtime.parametric import cli, rhai, measure, spec_check
from runtime.parametric.results import write_faithfulness
from runtime.table import read_csv
sh=importlib.import_module('vendors.misumi.shaft.rotary-shaft.src.shaft')
check=importlib.import_module('vendors.misumi.shaft.rotary-shaft.src.check')
PKG=HERE/'rotary-shaft'

def from_result(res):
    return sh.Shaft(**res['properties']['shape'])

def parameters(s):
    """Expected bindings used only by offline parity checks, never by resolution."""
    import math
    out={'raw':"'"+s.code+"'"}
    for row in read_csv(HERE.parent/'data/model.csv'):
        tag=row['key'];items=getattr(s,tag)
        if len(items)>int(row['count']):raise ValueError('model feature capacity exceeded: '+tag)
        for i in range(int(row['count'])):
            p=f'{tag}{i}_';out[p+'on']='1' if i<len(items) else '0'
            if i<len(items):
                for j,k in enumerate(row['columns'].split('|')):out[p+k]=f'{items[i][j]:g} mm'
    for i,a in enumerate(s.slots):
        out[f'slots{i}_co']=str(math.cos(math.radians(a[6])))
        out[f'slots{i}_si']=str(math.sin(math.radians(a[6])))
    lo=min(seg[0] for seg in s.segments)
    for i,t in enumerate(s.taps):out[f'taps{i}_dir']='1' if t[0]<=lo else '-1'
    return out

def bindings_equal(a,b):
    if a.keys()!=b.keys():return False
    for k in a:
        if k=='raw':
            if a[k]!=b[k]:return False
        else:
            if abs(float(a[k].split()[0])-float(b[k].split()[0]))>1e-9:return False
    return True

def resolve(code):
    fields=fieldtemplate.load(PKG).match(code.upper())
    return rhai(PKG,'resolve',fields[1] if fields else {'raw':code})

def summary(rows):return {'rows':len(rows.rows),'failed':[r[1] for r in rows.rows if not r[0]]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--rhai-only',action='store_true');ap.add_argument('--only');a=ap.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    gen=registry.Generator(HERE.parent);results={'codes':[],'refusals':[],'parametric':[]};failures=[];saved={}
    for i,line in enumerate(gen.codes()):
        code=line.code
        if a.only and code!=a.only:continue
        try:s,cmds=sh.parse_build(code);message='accepted'
        except ValueError as e:s=None;message=str(e)
        rr=resolve(code)
        if not line.valid:
            got='accepted' if rr.get('ok') else rr.get('message',str(rr))
            results['refusals'].append({'code':code,'python':message,'parametric':got})
            if s is not None or got!=message:failures.append(code+': refusal differs: '+got+' / '+message)
            continue
        if s is None:failures.append(code+': fixture rejected: '+message);continue
        if not rr.get('ok'):failures.append(code+': Rhai refused: '+str(rr));continue
        res=rr['value'];ps=from_result(res)
        if res['properties']['description'] != s.description:
            failures.append(code+': description differs')
        if not bindings_equal(parameters(s),res['parameters']):failures.append(code+': parameter bindings differ')
        if any(getattr(ps,k)!=getattr(s,k) for k in ('code','D','L','segments','grooves','slots','taps','chamfers','options')):failures.append(code+': resolved geometry differs')
        inverse=rhai(PKG,'fields','base',res['parameters'])
        if not inverse.get('ok') or inverse['value'].get('raw')!=code:failures.append(code+': inverse mapping differs')
        if a.rhai_only:continue
        work=out/f'code-{i}';work.mkdir(exist_ok=True)
        py,_=sc.run_script(cmds,str(work),'python')
        row={'code':code,'python':measure(py,work,'python'),'python_spec':summary(check.check(s,py,str(work)))}
        vals={'param:'+k:v for k,v in res['parameters'].items()}
        wc=work/'model.sc';host=work/'host.sc'
        _,err=cli([{'command':'config.row','params':{'name':code,'from':'base','values':vals}}],src=PKG/'rotary-shaft.sc',save=wc,workdir=work/'row')
        if not err:
            _,err=cli([{'command':'component.insert_design','params':{'path':str(wc),'configuration':code,'name':code}},
                {'command':'component.metadata.set','params':{'component':code,'part_number':code,'description':ps.description,'material':ps.row['material']}},
                {'command':'document.metadata.set','params':{'values':{'part_number':code,'description':ps.description}}}],save=host,workdir=work/'insert')
        if err:row['parametric']={'error':str(err)}
        else:
            row['parametric']=measure(host,work,'parametric')
            row['parametric_spec']=spec_check(check,ps,host,work,'Shaft',code)
        results['codes'].append(row)
        if not err:saved[code]=wc
    if not a.rhai_only and 'E-SFHR6-100' in saved:
        # Edit a saved model, rather than resolving a new code for the changed part.
        base='E-SFHR6-100';direct='E-SFHR6-120';work=out/'rebuild';work.mkdir(exist_ok=True)
        changed=work/'changed.sc'
        _,err=cli([{'command':'config.activate','params':{'row':base}},
                   {'command':'parameters.change','params':{'name':'segments0_n','expression':'120 mm'}}],
                  src=saved[base],save=changed,workdir=work/'edit')
        part,cmds=sh.parse_build(direct);fresh,_=sc.run_script(cmds,str(work),'fresh')
        row={'base':base,'param':'segments0_n','value':'120 mm','direct':direct,
             'direct_inserted':measure(fresh,work,'fresh')}
        row['changed']={'error':str(err)} if err else measure(changed,work,'changed')
        results['parametric'].append(row)
    (out/'parity.json').write_text(json.dumps({'failures':failures},indent=2)+'\n')
    if not a.rhai_only:
        (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
        write_faithfulness(out/'results.json',out/'faithfulness.json',gen.id,[], 'standard')
    if failures:raise SystemExit('\n'.join(failures))

if __name__=='__main__':main()

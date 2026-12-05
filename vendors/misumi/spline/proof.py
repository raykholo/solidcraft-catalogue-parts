"""Faithfulness harness for multi-body ball spline envelopes."""
import argparse
import json
import tempfile
from pathlib import Path
from runtime.parametric import harness, kit
from runtime.parametric.results import convert
from runtime import registry
from vendors.misumi.spline import common


def support(h, res, code):
    row=harness.table_row(h.pkg,'sizes',res['configuration'])
    rules={r['name']:r['value'] for r in kit.tables_of(h.pkg)['rules'].values()}
    f=res['properties']['facts']
    return harness.with_description(common.Spline,res['properties']['description'],
                                    code=code,row=row,rules=rules,plated=res['properties']['plated'],**dict(f))

class Proof(harness.Harness):
    def insert(self, code, res, out, tag):
        # Work-copy configuration rows work on release hosts that do not yet
        # accept free parameter maps on linked components.
        wc=Path(out)/(tag+'.model.sc');host=Path(out)/(tag+'.host.sc')
        cmds=[{'command':'config.row','params':{'name':code,'from':res['configuration'],'values':{'param:'+k:v for k,v in res['parameters'].items()}}}]
        _,err=kit.cli(cmds,src=self.model,save=wc)
        if err:return None,str(err)
        _,err=kit.cli([{'command':'component.insert_design','params':{'path':str(wc),'configuration':code,'name':code}}],save=host)
        return (None,str(err)) if err else (host,None)

    def spec_check(self, part, sc, out, body, tag):
        return self.pycheck.check(part,str(sc),str(out))


def make(folder):
    return Proof(folder,Path(folder)/'parametric/ball-spline','ball-spline.sc',support,[],[],[])


def main(folder):
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--only');ap.add_argument('--rhai-only',action='store_true');a=ap.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True);h=make(folder)
    if a.rhai_only:
        errors=[]
        for line in h.gen.codes():
            st,_=h.resolve(line.code)
            if line.valid:
                if st[0]!='ok':errors.append([line.code,st])
                else:
                    part,_=h.gen.build(line.code)
                    if st[1]['properties']['description']!=part.description:errors.append([line.code,'description differs'])
                    inverse=h.rhai('fields',st[1]['configuration'],st[1]['parameters'])
                    printed=h.templates.print(inverse['value']) if inverse.get('ok') else None
                    again=h.resolve(printed)[0] if printed else None
                    if not again or again[0]!='ok' or again[1]['parameters']!=st[1]['parameters']:errors.append([line.code,'round trip differs'])
            elif st[0]!='refused' or st[2]!=h.python_message(line.code):errors.append([line.code,st,h.python_message(line.code)])
        (out/'rhai.json').write_text(json.dumps(errors,indent=2))
        if errors:raise SystemExit(f'{len(errors)} Rhai differences')
        return
    result=h.run(out,a.only)
    if not a.only:
        first=next(l.code for l in h.gen.codes() if l.valid)
        target=first.replace('-300','-250',1)
        with tempfile.TemporaryDirectory() as scratch:
            work=Path(scratch);res=h.resolve(first)[0][1]
            row={'from':first,'to':target}
            wc=work/'changed.sc'
            values={'param:'+k:v for k,v in res['parameters'].items()}
            _,err=kit.cli([{'command':'config.row','params':{'name':'rebuild','from':res['configuration'],'values':values}},
                           {'command':'config.activate','params':{'row':'rebuild'}},
                           {'command':'parameters.change','params':{'name':'L','expression':'250 mm'}}],src=h.model,save=wc)
            if err:row['error']=str(err)
            else:
                row['changed']=harness.measure(wc,work,'changed')
                direct,err=h.insert(target,h.resolve(target)[0][1],work,'direct')
                if err:row['error']=str(err)
                else:row['direct']=harness.measure(direct,work,'direct')
            result['rebuild'].append(row)
        (out/'results.json').write_text(json.dumps(result,indent=1,default=str))
        (out/'faithfulness.json').write_text(json.dumps(convert(result,h.gen.id,[],layout='rows'),indent=1))

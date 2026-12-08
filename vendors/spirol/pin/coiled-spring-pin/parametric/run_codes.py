#!/usr/bin/env python3
"""Measure both forms, check all cited rows, rejection parity and saved edits."""
import argparse,importlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime import registry,fieldtemplate,sc
from runtime.parametric import cli,rhai,measure,spec_check
from runtime.parametric.native_parse import supports_parse,parse_row,BLOCKED
from runtime.parametric.results import measurement,spec
pin=importlib.import_module('vendors.spirol.pin.coiled-spring-pin.src.pin')
checks=importlib.import_module('vendors.spirol.pin.coiled-spring-pin.src.check')
GEN=registry.Generator(HERE.parent)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--package',type=Path,required=True)
    args=ap.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    work=out/'proof';work.mkdir(exist_ok=True);pkg=args.package.resolve()
    templates=fieldtemplate.load(pkg);model=pkg/'coiled-spring-pin.sc'
    result={'generator':GEN.id,'valid':[],'rejects':[],'rebuild':[],'parse':[],'blocked':[]}
    refusals={};native=supports_parse()
    if not native:result['blocked'].append(dict(BLOCKED))
    def resolve(code):
        match=templates.match(code.strip().upper())
        return rhai(pkg,'resolve',match[1] if match else {'raw':code})
    def build_python(b,tag):
        path,_=sc.run_script(pin.commands(b),str(work),tag+'.python')
        return path
    def configured(code,res,tag,src=None):
        path=work/(tag+'.sc')
        cmds=[{'command':'config.activate','params':{'row':res['configuration']}},
              {'command':'parameters.change','params':{'changes':res['parameters']}},
              {'command':'component.metadata.set','params':{'component':next(pin.all_parts()).code,
                  'part_number':res['properties']['part_number'],'description':res['properties']['description'],
                  'material':res['properties']['material']}},
              {'command':'document.metadata.set','params':{'values':pin.metadata(res['properties']['outputs'])}}]
        replies,error=cli(cmds,src=src or model,save=path,workdir=work/'cli')
        if error:raise RuntimeError(str(error))
        return path
    def insert(part,res,tag):
        # A saved working row carries the resolver's free overrides even on
        # hosts without insert_design(parameters). This is the repository's
        # existing configured-working-copy insertion protocol.
        working=work/(tag+'.working.sc');host=work/(tag+'.host.sc')
        values={'param:'+k:v for k,v in res['parameters'].items()}
        _,error=cli([{'command':'config.row','params':{'name':part.code,'from':res['configuration'],'values':values}}],
                    src=model,save=working,workdir=work/'working-cli')
        if error:raise RuntimeError(str(error))
        pr=res['properties']
        _,error=cli([{'command':'component.insert_design','params':{'path':str(working),'configuration':part.code,'name':part.code}},
                    {'command':'component.metadata.set','params':{'component':part.code,'part_number':pr['part_number'],
                        'description':pr['description'],'material':pr['material']}},
                    {'command':'document.metadata.set','params':{'values':pin.metadata(pr['outputs'])}}],
                   save=host,workdir=work/'insert-cli')
        if error:raise RuntimeError(str(error))
        working.unlink(missing_ok=True)
        return host
    def m(path,tag):return measure(path,str(work),tag,threads=False,include_threads=False)
    def check_part(b,path,tag):
        measured=m(path,tag)
        return measured,spec_check(checks,b,path,work,measured['names'][0],b.code)
    def support(res):
        # Dimensions and identity are reconstructed from the Rhai-selected
        # tables and properties, never by parsing the Python ordering code.
        f=res['properties']['facts'];table=pkg/'tables'
        from runtime.table import read_csv
        sizes={r['key']:r for r in read_csv(table/'sizes.csv')}
        lengths={r['key']:r for r in read_csv(table/'lengths.csv')}
        return pin.Part(res['properties']['part_number'],sizes[f['size_key']],
            lengths[f['size_key']+'-'+f['length']],f['material'],f['finish'])
    first_per_family={};last_per_family={}
    for index,line in enumerate(GEN.codes()):
        code=line.code;reply=resolve(code)
        if not line.valid:
            try:pin.parse(code);message='ACCEPTED'
            except ValueError as error:message=str(error)
            refusals[code]=message
            result['rejects'].append({'code':code,'python':message,'parametric':None if reply.get('ok') else reply.get('message')})
            if native:result['parse'].append(parse_row(pkg,line,refusals))
            continue
        b=pin.parse(code);tag=str(index)
        py=build_python(b,tag);pym,pys=check_part(b,py,tag+'.py')
        row={'code':code,'python':measurement(pym),'spec_python':spec(pys)}
        if not reply.get('ok'):
            row.update(parametric={'error':reply},spec_parametric=None)
        else:
            res=reply['value'];pa=insert(b,res,tag+'.parametric')
            pam,pas=check_part(support(res),pa,tag+'.pa')
            # Identity, description and every data output must match independently.
            if res['properties']['outputs']!=b.outputs:
                pas['rows']+=1;pas['failed'].append('Rhai metadata differs from Python')
            printed=rhai(pkg,'fields',res['configuration'],res['parameters'])
            if not printed.get('ok') or printed['value'].get('raw')!=b.code:
                pas['rows']+=1;pas['failed'].append('ordering-code round trip differs')
            row.update(parametric=measurement(pam),spec_parametric=spec(pas))
            family=b.row['duty']+'-'+b.row['units']
            first_per_family.setdefault(family,(code,res));last_per_family[family]=(code,res)
            for path in [pa,py]:Path(path).unlink(missing_ok=True)
        result['valid'].append(row)
        if native:result['parse'].append(parse_row(pkg,line,refusals))
    # Every family switches diameter and length on an existing saved design,
    # then switches back; compare to independently built Python parts.
    for family,(base,res) in first_per_family.items():
        direct,dres=last_per_family[family]
        path=configured(base,res,'saved-'+family)
        for label,target,tres in [('larger',direct,dres),('back',base,res)]:
            path=configured(target,tres,'changed-'+family+'-'+label,src=path)
            b=pin.parse(target);py=build_python(b,'direct-'+family+'-'+label)
            result['rebuild'].append({'label':family+' '+label,'changed':measurement(m(path,'changed')),
                                      'direct':measurement(m(py,'direct'))})
    # A non-catalogue length must be refused when editing the saved design.
    base,res=first_per_family['M-mm'];path=configured(base,res,'invalid-base')
    _,error=cli([{'command':'parameters.change','params':{'name':'length','expression':'0.123 mm'}}],
                src=path,workdir=work/'invalid')
    result['rebuild'].append({'label':'unlisted saved-part length','direct':{'refused':True},
                              'changed':{'refused':bool(error),'message':str(error)}})
    (out/'faithfulness.json').write_text(json.dumps(result,indent=1))

if __name__=='__main__':main()

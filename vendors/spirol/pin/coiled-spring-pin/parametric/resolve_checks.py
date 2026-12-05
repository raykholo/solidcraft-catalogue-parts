#!/usr/bin/env python3
"""Offline Python/Rhai parity over every offered combination and every refusal."""
import argparse,csv,importlib,json,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import fieldtemplate,registry
from runtime.parametric import rhai
pin=importlib.import_module('vendors.spirol.pin.coiled-spring-pin.src.pin')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    out=a.out.resolve();pkg=out/'resolver';pkg.mkdir(parents=True,exist_ok=True)
    for name in ['generator.toml','generator.rhai']:shutil.copy(HERE/'coiled-spring-pin'/name,pkg/name)
    shutil.copytree(HERE.parent/'data',pkg/'tables',dirs_exist_ok=True)
    configs=[]
    for key,r in pin.SIZES.items():
        ls=[v for v in pin.LENGTHS.values() if v['size_key']==key]
        materials=['316'] if r['duty']=='316' else sorted(set(''.join(v['materials'] for v in ls)))
        for m in materials:configs.append(dict(key=key+'-'+m,size_key=key,material=m))
    with (pkg/'tables/configurations.csv').open('w') as f:
        w=csv.DictWriter(f,list(configs[0]));w.writeheader();w.writerows(configs)
    parts=list(pin.all_parts());valid=0;rejects=0
    for start in range(0,len(parts),16):
        batch=parts[start:start+16]
        result=rhai(pkg,'resolve_many',[b.code for b in batch])
        assert result.get('ok'),result
        assert len(result['value'])==len(batch)
        for b,actual in zip(batch,result['value']):
            res=actual['resolved']
            assert res['configuration']==b.row['key']+'-'+b.material_code,(b.code,res)
            assert res['properties']['outputs']==b.outputs,(b.code,res['properties']['outputs'],b.outputs)
            assert actual['printed']==b.code,(b.code,actual['printed'])
            valid+=1
    templates=fieldtemplate.load(pkg)
    for line in registry.Generator(HERE.parent).codes():
        if line.valid:continue
        try:pin.parse(line.code);raise AssertionError('invalid code was accepted: '+line.code)
        except pin.CodeError as error:message=str(error)
        match=templates.match(line.code)
        assert match is not None,('refusal bypasses resolver',line.code)
        actual=rhai(pkg,'resolve',match[1])
        assert not actual.get('ok') and actual.get('message')==message,(line.code,message,actual)
        rejects+=1
    (out/'resolver-parity.json').write_text(json.dumps({'valid':valid,'rejected':rejects,'differences':0},indent=1))
    print('PASS',valid,'valid selections and',rejects,'refusals, Python/Rhai parity')

if __name__=='__main__':main()

"""Offline contracts: catalogue table joins, fixtures and native-model inputs.

This does not substitute for the SolidCraft spec checks or parametric verdict.
Run through the repository's prescribed worker workflow.
"""
from pathlib import Path
import sys
import tomllib
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from runtime import registry
from runtime.schema import validate
from vendors.misumi.robot import belt
import json


def main():
    schema=json.loads((ROOT/'schema/generator.schema.json').read_text())
    checked=0
    for folder in sorted(Path(__file__).resolve().parent.iterdir()):
        if not (folder/'generator.toml').exists():continue
        # Screw robots share this series folder and have their own data layout.
        if not folder.name.startswith(('mtb','mcb','mutb')):continue
        gen=registry.Generator(folder)
        assert not validate(gen.manifest,schema), (gen.id,validate(gen.manifest,schema))
        rows,d,a,o=belt.load(folder)
        seen=set()
        for fixture in gen.codes():
            try: s,commands=gen.build(fixture.code)
            except belt.CodeError as e:
                assert not fixture.valid,(gen.id,fixture.code,str(e))
                assert fixture.note and str(e),fixture.code
                continue
            assert fixture.valid,(gen.id,fixture.code,'invalid fixture accepted')
            seen.add(s.stroke)
            assert len(s.base_points())==s.row['N'],(s.code,'N')
            for x,y in s.base_points():
                assert 0<x<s.row['length'],(s.code,'base hole outside length',x)
                assert abs(y)<s.d['width']/2,(s.code,'base hole outside width',y)
            full=dict(s.a,**s.d)
            for x,y in s.top_points():
                assert abs(x-s.d['origin'])<full['table_l']/2,(s.code,'table hole outside length')
                assert abs(y)<full['table_w']/2,(s.code,'table hole outside width')
            assert s.d['top_depth']<=s.d['top_h']-s.a['base_h'],s.code
            assert all('command' in c and 'params' in c for c in commands),s.code
            checked+=1
        assert seen==set(rows),(gen.id,'stroke fixture coverage')
        package=folder/'parametric'/folder.name
        assert (package/'generator.rhai').is_file(),gen.id
        m=tomllib.loads((package/'generator.toml').read_text())
        assert m['model']==folder.name+'.sc',gen.id
        # Stage-one native geometry is seeded at the longest stroke so all cuts
        # intersect. Configuration rules subsequently suppress unused stations.
        high=max(rows); sample=gen.manifest['preview_code'].split('-')
        sample[3]=str(high)
        s=belt.parse(folder,'-'.join(sample))
        cmds,features=belt.geometry(s,True,int(rows[high]['columns']))
        assert len({name for i,name in features})==len(features),gen.id
    print(f'{checked} valid fixture builds; every refusal and stroke table contract passed')

if __name__=='__main__': main()

"""Catalogue configurations, with explicit suppression for every optional feature."""
from pathlib import Path
import sys,argparse,itertools
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from economy_options import factor_options
sys.path.insert(0,str(HERE.parent/'src'))
from cylinder import D,L,MOTOR,parse,commands as source_commands

def commands(part):
    # Distinguish the two channel walls when selecting numeric leaves and rules.
    result = source_commands(part)
    from collections import Counter
    counts = Counter(c['params'].get('name') for c in result)
    for command in result:
        params = command['params']
        if params.get('name') and counts[params['name']] > 1:
            params['name'] += ' ' + params['body_name']
    return result

from runtime.parametric import kit as pk
PKG=HERE/'package'
def build(package_only=False):
    radial='ECRL' in D['model']
    directions=('BC','BL','BR','BM') if radial else ('BC','RC')
    rows=[]; codes=[]; parts={}
    for stroke,lead,motor,sensors,direction in itertools.product(L,D['leads'].split('|'),MOTOR,range(4),directions):
        code=f"{D['model']}-{lead}-S{stroke}-{direction}-"+('' if radial else 'RA0-')+motor+('' if radial else '-FA')+f'-C{sensors}'
        s=parse(code); parts[code]=s
        codes.append([code,code,s.description,stroke,int(lead),motor,sensors,direction,'S2',f"p.{int(D['page'].split()[0][2:])+1}",'needs_review'])
    PKG.mkdir(exist_ok=True)
    pk.write_csv(PKG/'tables/orders.csv',['key','configuration','description','stroke','lead','motor','sensors','direction','source','page','status'],codes)
    seed=next(s for s in parts.values() if s.stroke==max(L) and s.sensors==3 and s.direction==directions[1])
    template=[c for c in commands(seed) if c['command'] not in ('component.metadata.set','document.metadata.set')]
    existing={c['params'].get('name') for c in template}
    for motor in MOTOR:
        from dataclasses import replace
        for command in commands(replace(seed,motor=motor)):
            label=command['params'].get('name','')
            if label.startswith('Motor interface') and label not in existing:
                template.append(command); existing.add(label)
    # Numeric leaves become named parameters. Configurations drive the full geometry,
    # including fold position, bolt circle, shortened body and mounting-hole count.
    import copy
    parameters=[]; leaves=[]; features=[]
    def visit(value,path,index):
        if isinstance(value,(float,int)):
            key='dim_'+str(len(leaves)); leaves.append((index,path,key))
            parameters.append(dict(command='parameters.add',params=dict(name=key,expression=str(value),unit='mm')))
            # Direction vectors are unit-less; configuration leaves use mm.
            # Divide out that unit without changing the numeric component.
            return key+' / (1 mm)' if path[0]=='direction' else key
        if isinstance(value,list): return [visit(v,path+(i,),index) for i,v in enumerate(value)]
        if isinstance(value,dict): return {k:visit(v,path+(k,),index) for k,v in value.items()}
        return value
    model=copy.deepcopy(template)
    for i,command in enumerate(model):
        if command['command']!='component.create':
            command['params']=visit(command['params'],(),i)
            features.append(command['params']['name'])
    for code,s in parts.items():
        current={c['params'].get('name'):c for c in commands(s)}
        values={}
        for feature in features: values['suppress:'+feature]=feature not in current
        for index,path,key in leaves:
            original=template[index]; selected=current.get(original['params'].get('name'),original)
            value=selected['params']
            for element in path: value=value[element]
            values['param:'+key]=str(value)+' mm'
        rows.append((code,values))
    parameters, rows, rules = factor_options(PKG, parts, rows, parameters, features, D)
    lines=['format = "solidcraft-generator/2"','id = "'+HERE.parent.name+'"','name = "'+D['model']+'"','license = "CC0-1.0"','model = "cylinder.sc"','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }']
    lines.append('order_code = { type = "int", min = 0, max = 10000 }')
    lines.extend(p['params']['name']+' = { type = "decimal", '+('unit = "'+p['params']['unit']+'", ' if p['params']['unit'] else '')+'min = -3000, max = 3000 }' for p in parameters if p['params']['name'] != 'order_code')
    lines.extend(['[[template]]',"pattern = '{raw}'"])
    (PKG/'generator.toml').write_text('\n'.join(lines)+'\n')
    if not package_only:
        pk.build_model(PKG,'cylinder.sc',parameters+model,[p['params']['name'] for p in parameters],features,rows,rules,rows[0][0])
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--package-only',action='store_true'); args=ap.parse_args(); build(args.package_only)

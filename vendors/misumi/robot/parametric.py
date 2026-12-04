"""Configured native model builder and unchanged-runtime comparison adapter."""
import json
from pathlib import Path
from runtime.parametric import kit
from vendors.misumi.robot import belt


def manifest(folder):
    o=belt.load(folder)[3]; slug=folder.name
    return f'''format = "solidcraft-generator/2"
id = "{slug}"
name = "MISUMI Economy {o['type']} belt-driven single axis robot"
license = "CC0-1.0"
model = "{slug}.sc"
[parameters]
raw = {{ type = "text", min = 1, max = 128, escape = "[ -~]" }}
stroke = {{ type = "int", min = 0, max = 9999, unit = "mm" }}
ordering_code = {{ type = "text", min = 1, max = 128 }}
[[template]]
pattern = "{{raw}}"
'''


def build(folder, package_only=False):
    folder=Path(folder); rows,d,a,o=belt.load(folder); slug=folder.name
    pkg=folder/'parametric'/slug; pkg.mkdir(parents=True,exist_ok=True)
    (pkg/'generator.toml').write_text(manifest(folder))
    for name in ('strokes','dimensions','appearance','ordering'):
        raw=list(__import__('csv').DictReader((folder/f'data/{name}.csv').open()))
        first='stroke' if name=='strokes' else 'name' if name in ('dimensions','appearance') else 'type'
        header=['key']+list(raw[0])
        kit.write_csv(pkg/f'tables/{name}.csv',header,[[r[first]]+list(r.values()) for r in raw])
    if package_only:return
    high=max(rows); sample=f"{o['type']}-L{d['lead']}-{high}-{o['positions'].split('|')[0]}-P{o['power']}-C"
    s=belt.parse(folder,sample)
    numeric={k:v for k,v in dict(a,**d,**rows[high]).items() if isinstance(v,(int,float))}
    unitless={'columns','M','N'}
    columns=list(numeric)+['ordering_code']
    cmds=[{'command':'parameters.add','params':{'name':k,'expression':str(v),'unit':'' if k in unitless else 'mm'}} for k,v in numeric.items()]
    cmds.append({'command':'parameters.add','params':{'name':'ordering_code','expression':sample,'unit':'text'}})
    maximum=max(int(r['columns']) for r in rows.values())
    geometry,features=belt.geometry(s,True,maximum)
    cmds+=geometry
    configurations=[]
    for st,r in rows.items():
        vals={k:v for k,v in dict(a,**d,**r).items() if isinstance(v,(int,float))}
        vals={f'param:{k}':str(v)+('' if k in unitless else ' mm') for k,v in vals.items()}
        vals['param:ordering_code']=f"{o['type']}-L{d['lead']}-{st}-{o['positions'].split('|')[0]}-P{o['power']}-C"
        configurations.append((str(st),vals))
    def rules(ids):
        out=[{'id':'catalogue-strokes','name':'Only cited catalogue strokes','condition':{'type':'always'},'effect':{'type':'allow_parameter_values','parameter':'stroke','expressions':[f'{st} mm' for st in rows]}}]
        for st,r in rows.items():
            cond={'type':'parameter','parameter':'stroke','operator':'eq','expression':f'{st} mm'}
            for k in ('length','columns','M','A','N'):
                out.append({'id':f'stroke-{st}-{k}','name':f'Catalogue {st}: {k}','condition':cond,'effect':{'type':'drive_parameter','parameter':k,'expression':str(r[k])+('' if k in unitless else ' mm')}})
        for i,name in features:
            if i=='end':continue
            for op,value in [('le',True),('gt',False)]:
                out.append({'id':f'{name}-{op}','name':name+op,'condition':{'type':'parameter','parameter':'columns','operator':op,'expression':str(i)},'effect':{'type':'drive_suppression','feature':ids[name],'value':value}})
        return out
    kit.build_model(pkg,slug+'.sc',cmds,columns,[],configurations,rules,str(high))


def proof(folder):
    rows,d,a,o=belt.load(folder); lo=min(rows);hi=max(rows)
    def code(st):return f"{o['type']}-L{d['lead']}-{st}-{o['positions'].split('|')[0]}-P{o['power']}-C"
    def part(R,res,code):
        # Reconstruct check inputs from the package's resolved configuration and
        # its copied tables, independently of the Python ordering-code parser.
        pr=res['properties']; st=int(res['configuration'])
        dimensions={k:v['value'] for k,v in R.tables['dimensions'].items()}
        appearance={k:v['value'] for k,v in R.tables['appearance'].items()}
        ordering=R.tables['ordering'][o['type']]
        return belt.Robot(folder,pr['part_number'],st,pr['position'],pr['brand'],pr['sensor'],R.tables['strokes'][str(st)],dimensions,appearance,ordering)
    return kit.Gen(gid='misumi.robot.'+folder.name,sample=code(lo),pkg=folder/'parametric'/folder.name,model=folder.name+'.sc',part_from_result=part,
        rebuilds=[(code(lo),'stroke',f'{hi} mm',code(hi)),(code(hi),'stroke',f'{lo} mm',code(lo))],
        free_param='stroke',free_value=f'{hi} mm',
        probes={'uncited stroke':lambda res:[{'command':'parameters.change','params':{'name':'stroke','expression':f'{lo+1} mm'}}]},
        blocked=[{'what':'free parameter values on an inserted link','needs':'needs #23175 (our draft, being finished)'}])

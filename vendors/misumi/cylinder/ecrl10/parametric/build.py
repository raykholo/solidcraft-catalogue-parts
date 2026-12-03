"""Build a parameter-driven body, with a configuration for each published stroke."""
from pathlib import Path
import sys,argparse,csv
from dataclasses import replace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
from cylinder import D,E,B,T,L,parse,commands,base_holes
from runtime.parametric import kit as pk
PKG=HERE/'package'
def build(package_only=False):
    PKG.mkdir(exist_ok=True)
    for name in ('dimensions', 'strokes'):
        with (HERE.parent / 'data' / (name + '.csv')).open() as source:
            records = list(csv.DictReader(source))
        pk.write_csv(PKG / 'tables' / (name + '.csv'), ['key'] + list(records[0]),
                     [[str(i) if name == 'dimensions' else row['stroke']] + list(row.values())
                      for i, row in enumerate(records)])
    sample=(HERE.parent/'codes.txt').read_text().splitlines()[0]
    seed=parse(sample)
    rows=[]; codes=[]
    for stroke,length in L.items():
        for lead in D['leads'].split('|'):
            for power in D['powers'].split('|'):
                for brand in ('P','M'):
                    if brand=='M' and power=='2000': continue
                    for sensors in range(4):
                        code=D['model']+'-'+lead+'-S'+str(stroke)+'-BC-'+('RA0-' if 'ECTLT' in D['model'] else '')+brand+power+'W-C0'
                        code=code[:-1]+str(sensors)
                        s=parse(code)
                        rows.append((code,{'param:body_length':f"{length-float(D['nose'])} mm"}))
                        codes.append([code,code,s.description,stroke,int(lead),brand+power+'W',sensors,'S2',f"p.{int(D['page'].split()[0][2:])+1}",'published'])
    pk.write_csv(PKG/'tables/codes.csv',['key','configuration','description','stroke','lead','motor','sensors','source','page','status'],codes)
    lines=['format = "solidcraft-generator/2"','id = "'+HERE.parent.name+'"','name = "'+D['model']+'"','license = "CC0-1.0"','model = "cylinder.sc"','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','body_length = { type = "float", unit = "mm", min = 1, max = 2000 }','[[template]]',"pattern = '{raw}'"]
    for stroke,values in rows:
        lines.extend(['[rows."'+str(stroke)+'"]','source = "S2"','page = "'+D['page']+'"','status = "verified"'])
    for i in range(len(base_holes(parse(sample.replace('-S'+str(seed.stroke)+'-', '-S'+str(max(L))+'-'))))):
        lines.insert(lines.index('[[template]]'), 'hole_z_'+str(i)+' = { type = "float", unit = "mm", min = -2000, max = 0 }')
    (PKG/'generator.toml').write_text('\n'.join(lines)+'\n')
    if package_only: return
    # Build all mounting alternatives once; configurations select the exact count.
    seed=parse(sample.replace('-S'+str(seed.stroke)+'-', '-S'+str(max(L))+'-'))
    c=commands(replace(seed,sensors=3))
    c=[x for x in c if x['command'] not in ('component.metadata.set','document.metadata.set')]
    columns=['body_length']
    features=[]
    params=[{'command':'parameters.add','params':{'name':'body_length','expression':str(seed.length-float(D['nose'])),'unit':'mm'}}]
    maxholes=len(base_holes(seed))
    for i,(_,z) in enumerate(base_holes(seed)):
        key='hole_z_'+str(i)
        columns.append(key)
        params.append({'command':'parameters.add','params':{'name':key,'expression':str(z),'unit':'mm'}})
    for x in c:
        p=x['params']
        if x['command']=='solid.box' and p.get('body_name') in ('Base','Channel wall -1','Channel wall 1'):
            p['height']='body_length - '+str(float(D['mount_depth'])+float(D['pilot_length']))+' mm'
            p['corner'][2]='-body_length'
        if x['command']=='solid.box' and p.get('body_name')=='Rear bracket':
            p['corner'][2]='-body_length'
        if x['command']=='solid.box' and p.get('body_name')=='Slide block':
            p['corner'][2]='-body_length + '+str(T['slide_length'])+' mm'
        if x['command']=='solid.hole' and p.get('name','').startswith('Base through hole '):
            i=int(p['name'].split()[-1])-1
            p['position'][2]='hole_z_'+str(i)
            features.append(p['name'])
    features.extend(f'Sensor {i} (appearance, approximate)' for i in range(1,4))
    for code,values in rows:
        for i in range(1,4):
            values[f'suppress:Sensor {i} (appearance, approximate)']=i>parse(code).sensors
        holes=base_holes(parse(code))
        for i in range(maxholes):
            values['param:hole_z_'+str(i)]=str(holes[min(i,len(holes)-1)][1])+' mm'
            values['suppress:Base through hole '+str(i+1)]=i>=len(holes)
    for command in c:
        p=command['params']
        if command['command']=='solid.box' and p.get('body_name','').startswith('Sensor '):
            i=int(p['body_name'].split()[-1])
            p['corner'][2]=f'-body_length + {i} * body_length / 4'
    pk.build_model(PKG,'cylinder.sc',params+c,columns,features,rows,lambda ids:[],sample)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--package-only',action='store_true'); args=ap.parse_args(); build(args.package_only)

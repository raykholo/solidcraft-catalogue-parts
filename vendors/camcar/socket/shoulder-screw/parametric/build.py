"""Build one parameter-driven model and catalogue configurations; no host version guesses."""
import sys,os,csv,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from runtime import registry
from runtime.camcar_thread import solid_thread_designation
from runtime.parametric.build import Spec,Unit,Row,run
from runtime.parametric import build as shared
from runtime.parametric.kit import package_files_json
GEN=registry.Generator(HERE.parent); sh=GEN.module('screw')
PKG=HERE/'socket-screw'

def write_table(source, target):
    """Copy a data table into the package. Package tables need unique first-column keys: where the first column repeats,
    prepend a `key` column joining as many leading columns as make each row unique."""
    with source.open(newline='') as f:header,*rows=list(csv.reader(f))
    for width in range(1,len(header)+1):
        keys=['|'.join(r[:width]) for r in rows]
        if all(keys) and len({k.strip().lower() for k in keys})==len(keys):break
    else:raise ValueError(f'{source}: rows are not unique')
    if width==1:shutil.copyfile(source,target);return
    with target.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['key']+header);w.writerows([k]+r for k,r in zip(keys,rows))

def spec():
    sizes=list(sh.HEAD); first=sh.parse(GEN.manifest['preview_code']); seed=first.dims
    params=[(k,str(v),'mm',k+' from cited inch tables, converted to mm') for k,v in seed.items()]
    # The same topology is used directly and in the model. Socket alternatives are temporary units.
    geom=sh.geometry(seed,'Body','HEX',True)
    split=next(i for i,c in enumerate(geom) if c['command']=='sketch.create')
    units=[Unit(geom[:split],[c['params']['name'] for c in geom[:split]])]
    for drive in ['HEX','IP']:
        cmds=sh.geometry(seed,'Body',drive,True)[split:]
        units.append(Unit(cmds,[c['params']['name'] for c in cmds if c['params'].get('name')],True))
    thread_names=[]
    for (size,series),t in sh.THREADS.items():
        if sh.SHOULDER and not any(n['thread_size']==size and series=='UNC' for n in sh.NECK.values()):continue
        name='Thread '+size+' '+series; thread_names.append(name)
        units.append(Unit([{'command':'solid.thread','params':{'face':[seed['td']/2,0,.05], 'designation':solid_thread_designation(t['designation']),'extent':'length','length':'lt','from':[seed['td']/2,0,0],'name':name}}],[name],True))
    units.append(Unit([{'command':'solid.chamfer','params':{'edges':[['td/2',0,0]],'distance':'td*0.03','name':'Point chamfer (appearance, approximate)'}}],['Point chamfer (appearance, approximate)']))
    rows={}; catalog=[]
    for size in sizes:
        for series in ['UNC','UNF']:
            ts=sh.NECK.get(size,{}).get('thread_size',size)
            if (ts,series) not in sh.THREADS or (sh.SHOULDER and series!='UNC'):continue
            for drive in ['HEX','IP']:
                if drive=='IP' and not sh.HEAD[size]['drive']:continue
                ticks=[12] if sh.SHOULDER else [n for n in range(2,161) if sh.length_ok(size,sh.Fraction(n,16))]
                for tick in ticks:
                    s=sh.parse(f'{sh.PREFIX}:{size}:{series}:{tick/16:g}:{drive}:ALLOY')
                    key=f'{size}|{series}|{drive}'+('' if sh.SHOULDER else f'|{tick}')
                    suppress=set(thread_names)-{'Thread '+ts+' '+series}
                    other='TORX PLUS socket (appearance, approximate)' if drive=='HEX' else 'Hex socket'
                    suppress|={other,other+' profile'}
                    rows[key]=Row(s.dims,suppress)
                    catalog.append([key,key,'S1',sh.HEAD[size]['page'],'needs_review'])
    from runtime.parametric.capabilities import supports_thread_parameter
    from runtime.parametric.thread_table import adopt
    if supports_thread_parameter():
        thread_units=[u for u in units if any(n in thread_names for n in u.names)]
        commands=[c for u in thread_units for c in u.cmds]
        converted=[(key,{**{'param:'+k:v for k,v in r.cells.items()},**{'suppress:'+n:n in r.suppress for n in thread_names}}) for key,r in rows.items()]
        commands,columns,features,converted=adopt(commands,[],thread_names,converted,[('thread_designation',thread_names)])
        for command in commands:
            if command['command']=='parameters.add':
                p=command['params'];params.append((p['name'],p['expression'],p['unit'],'catalogue thread designation'))
        by_key=dict(converted)
        for key,row in rows.items():
            row.cells['thread_designation']=by_key[key]['param:thread_designation']
            row.suppress.difference_update(thread_names)
        position=next(i for i,u in enumerate(units) if u in thread_units)
        units=[u for u in units if u not in thread_units]
        units[position:position]=[Unit([c for c in commands if c['command']!='parameters.add'],features,True)]
    return Spec('socket-screw',params,[],units,rows,component='Socket screw',first_values=False),catalog,list(seed)

def build(out=None, package_only=False):
    """Write the package (into out/<package> when out is given); build the model too unless package_only."""
    pkg=PKG if out is None else Path(out)/PKG.name
    pkg.mkdir(parents=True,exist_ok=True);(pkg/'tables').mkdir(exist_ok=True)
    sp,catalog,cols=spec()
    for p in (HERE.parent/'data').glob('*.csv'):write_table(p,pkg/'tables'/p.name.replace('-', '_'))
    with (pkg/'tables/catalog.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['key','configuration','source','page','status']);w.writerows(catalog)
    def indexed(name, rows):
        if not rows: return
        with (pkg/'tables'/name).open('w') as f:
            w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    indexed('thread_index.csv',[{'key':r['size']+'|'+r['series'],**r} for r in sh.read('threads')])
    indexed('tpi_index.csv',[{'key':r['size']+'|'+r['tpi'],**r} for r in sh.read('threads')])
    indexed('material_index.csv',[{'key':r['size']+'|'+r['code'],**r} for r in sh.read('materials')])
    indexed('neck_index.csv',list(sh.NECK.values()))
    indexed('nominals.csv',[{'key':f"{float(r['basic_d']):g}",**r} for r in sh.HEAD.values()])
    indexed('finish.csv',[{'key':key,'surface':surface,'source':'S1','page':page,'status':'needs_review'} for key,surface,page in [('PLAIN','Unspecified finish','22 note 10' if sh.SHOULDER else '16 note 15'),('ZINC','Zinc plated','16 note 15')]])
    indexed('meta.csv',[{'key':k,'value':v} for k,v in [('prefix',sh.PREFIX),('product',sh.PRODUCT),('expected',sh.expected())]])
    text='format = "solidcraft-generator/2"\nid = "shoulder-screw"\nname = "Camcar inch socket screw"\nlicense = "CC0-1.0"\nmodel = "socket-screw.sc"\n\n[parameters]\nraw = { type = "text", min = 1, max = 128, escape = "[ -~]" }\n\n[[template]]\npattern = "{raw}"\n'
    for key in sp.rows:
        text+='\n[rows.'+json.dumps(key)+']\nsource = "S1 Camcar Socket Screws Technical Manual Rev 2024"\npage = '+json.dumps('21-22 Table I-13' if sh.SHOULDER else '12-16 Tables I-1 to I-6')+'\nstatus = "needs_review"\n'
    (pkg/'generator.toml').write_text(text)
    if package_only: return
    # run through this module's name, so a command capture can stub it
    shared.build_model(sp,pkg,os.environ.get('SC_CLI','solidcraft-cli'),lambda *a,**k: run(*a,**k))
    if out is None: package_files_json(pkg,HERE/'package-files.json')
if __name__=='__main__':build()

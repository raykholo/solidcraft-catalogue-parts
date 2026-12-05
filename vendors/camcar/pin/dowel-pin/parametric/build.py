#!/usr/bin/env python3
"""Compile catalogue configurations into parameter-driven models, one per topology.

Every numeric geometric argument becomes a named parameter. Configuration rows retain
all coordinate values, so no approximation is introduced by the parametric conversion.
External thread picking points stay literal, as required by the SolidCraft API.
"""
import argparse,csv,importlib.util,json,os,sys,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
PKG=HERE
sys.path.insert(0,str(ROOT))
from runtime.parametric import cli
from runtime.parametric.package import Package


def run_build(commands, **kw):
    """One SolidCraft run; raises on its error. A command capture stubs this."""
    res,err=cli(commands,**kw)
    if err:raise RuntimeError(err)
    return res

def modules():
    from runtime import registry
    folder=HERE.parent
    name='pin' if folder.name=='dowel-pin' else 'screw'
    # Relative imports in checks require a package, not a standalone module.
    package='vendors.camcar.'+('pin.dowel-pin' if name=='pin' else 'socket.set-screw')+'.src'
    return __import__(package+'.'+name,fromlist=[name]),__import__(package+'.check',fromlist=['check'])

def topology(p):
    return p.point+'-'+p.drive.replace(' ','-') if hasattr(p,'point') else 'pin'

def normalized(s):return s.lower().replace(' ','').replace('"','').replace('#','').replace('–','-')

def code_list(mod):
    if hasattr(mod,'THREADS'):
        for t in mod.THREADS:
            if t['size']=='7/16':continue
            for point in ['cup','flat','cone','oval','half-dog','external-knurled-cup','internal-knurled-cup']:
                for drive in ['hex','TORX PLUS']:
                    if drive!='hex' and mod.SOCKET[t['size']]['drive']=='–':continue
                    for length in mod.STANDARD+[7.,8.,12.]:
                        yield f"SS:{t['size']}:{t['series']}:{point}:{drive}:{length:g}"
    else:
        for row in mod.L:
            if row['size'] not in mod.D or row['size'] in ('3/32','5/32'):continue
            for series in ['standard','oversize']:yield f"DP:{series}:{row['size']}:{row['length']}"

def flatten(cmds,seed=None):
    params={};model=copy.deepcopy(cmds);counter=0
    def visit(obj,path=()):
        nonlocal counter
        if isinstance(obj,dict):return {k:(v if k=='face' else visit(v,path+(k,))) for k,v in obj.items()}
        if isinstance(obj,list):return [visit(v,path+(str(i),)) for i,v in enumerate(obj)]
        if isinstance(obj,bool):return obj
        if isinstance(obj,(int,float)):
            key=f'v{counter:03}';counter+=1;params[key]=obj;return key
        return obj
    for c in model:
        c['params']=visit(c['params'])
    return model,params

def geometry(mod,p):
    commands=mod.commands(p)
    return [c for c in commands if not c['command'].startswith(('component.metadata','document.metadata'))]

def build(out=None, tables_only=False):
    """Write every topology package into out (default: --out from the command line); tables_only skips SolidCraft."""
    if out is None:
        a=argparse.ArgumentParser();a.add_argument('--out',type=Path,default=ROOT/'.lane'/('camcar-'+HERE.parent.name)/'packages')
        a.add_argument('--tables-only',action='store_true');args,_=a.parse_known_args();out=args.out;tables_only=tables_only or args.tables_only
    mod,_=modules();groups={}
    for code in code_list(mod):
        try:p=mod.parse(code)
        except ValueError:continue
        groups.setdefault(topology(p),[]).append(p)
    out.mkdir(parents=True,exist_ok=True)
    os.environ['TMPDIR']=str(out.resolve())
    for top,parts in groups.items():
        pkg=out/top;pkg.mkdir(parents=True,exist_ok=True);(pkg/'tables').mkdir(exist_ok=True)
        seed=parts[0];cmds=geometry(mod,seed)
        for c in cmds:
            for k in ('name','body_name'):
                if c['params'].get(k)==seed.code:c['params'][k]='Body'
            if c['params'].get('targets')==[seed.code]:c['params']['targets']=['Body']
        model,default=flatten(cmds)
        rows=[];aliases=[]
        for p in parts:
            _,values=flatten(geometry(mod,p))
            if set(values)!=set(default):raise ValueError('Topology changed inside '+top)
            designation=next((c['params']['designation'] for c in mod.commands(p) if c['command']=='solid.thread'),'')
            if designation:values['thread']=designation
            rows.append((p.code,values))
            aliases.append((normalized(p.code),p.code))
            aliases.append((normalized(p.code.rsplit(':',1)[0]+':'+str(p.length)),p.code))
            if hasattr(p,'point'):
                from fractions import Fraction
                from decimal import Decimal,ROUND_HALF_UP
                for denom in (8,16,32):
                    exact=round(p.length*denom)/denom
                    if float(Decimal(str(exact)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))==p.length:
                        aliases.append((normalized(p.code.rsplit(':',1)[0]+':'+str(Fraction(exact))),p.code))
            if hasattr(p,'point'):
                for size in [p.size,('#'+p.size if '/' not in p.size and p.size!='1' else p.size)]:
                    alias=f'{size} x {p.length:g} {p.series} {p.drive} Socket Set Screw, {p.point.replace("-"," ")} Point'
                    aliases.append((normalized(alias),p.code))
                    aliases.append((normalized(alias.replace(size+' x ',size+'-'+p.thread['tpi']+' x ')),p.code))
            else:
                for size in [p.size,str(mod.inch(p.size))]:
                    for length in [str(p.length),next(r['length'] for r in mod.L if r['size']==p.size and mod.inch(r['length'])==p.length)]:
                        alias=f'Pin, Hardened Ground Machine Dowel - {p.series.title()} Series, {size} x {length}, Steel'
                        aliases.append((normalized(alias),p.code));aliases.append((normalized(alias+', Phosphate-Coated'),p.code))
                        aliases.append((normalized(f'DP:{p.series}:{size}:{length}'),p.code))
        parameters=[{'command':'parameters.add','params':{'name':k,'expression':str(v),'unit':'mm'}} for k,v in default.items()]
        complete=parameters+model
        work=pkg/'work';work.mkdir(exist_ok=True)
        if not tables_only:run_build(complete,save=pkg/'model.sc',workdir=work)
        config=[{'command':'config.configure','params':{'params':list(default)+(['thread'] if hasattr(seed,'point') else []),'features':[]}}]
        config += [{'command':'config.row','params':{'name':key,'values':{'param:'+k:str(v) for k,v in vals.items() if k!='thread' or v}}} for key,vals in rows]
        if not tables_only:run_build(config,src=pkg/'model.sc',save=pkg/'model.sc',workdir=work)
        with (pkg/'tables/configs.csv').open('w') as f:
            cols=['key','configuration','status']+list(default)+(['thread'] if hasattr(seed,'point') else [])
            w=csv.writer(f);w.writerow(cols)
            lookup=dict(rows)
            for alias,key in dict(aliases).items():w.writerow([alias,key]+['needs_review']+[lookup[key][k] for k in cols[3:]])
        # Parameters vary linearly with length beyond 6; use the 7 and 8 inch rows to derive slopes.
        if hasattr(seed,'point'):
            bycode=dict(rows)
            with (pkg/'tables/long.csv').open('w') as f:
                cols=['key','configuration','status']+list(default)+['thread'];w=csv.writer(f);w.writerow(cols)
                for p in parts:
                    if p.length!=7:continue
                    other=p.code.rsplit(':',1)[0]+':8';v=bycode[p.code];v8=bycode[other]
                    key=normalized(p.code.rsplit(':',1)[0]);w.writerow([key,p.code,'needs_review']+[v8[k]-v[k] for k in default]+[v['thread']])
        with (pkg/'tables/sizes.csv').open('w') as f:
            w=csv.writer(f);w.writerow(['key','size'])
            from fractions import Fraction
            sizes=mod.SOCKET if hasattr(mod,'SOCKET') else mod.D
            for size in sizes:w.writerow([f'{float(Fraction(size)):g}',size])
        # Preserve rejection messages for the explicit invalid-code battery.
        with (pkg/'tables/rejects.csv').open('w') as f:
            w=csv.writer(f);w.writerow(['key','message'])
            for line in (HERE.parent/'codes.txt').read_text().splitlines():
                if line.startswith('!'):
                    code=line[1:].split(' #',1)[0].strip()
                    try:mod.parse(code)
                    except ValueError as e:w.writerow([normalized(code),str(e)])
        manifest=f'''format = "solidcraft-generator/2"
id = "camcar-{top}"
name = "Camcar {top}"
license = "CC0-1.0"
model = "model.sc"
[parameters]
raw = {{ type = "text", min = 1, max = 128, escape = "[ -~–]" }}
[[template]]
pattern = '{{raw}}'
'''
        (pkg/'generator.toml').write_text(manifest)
        (pkg/'generator.rhai').write_text((HERE/'generator.rhai').read_text())
    return groups
if __name__=='__main__':
    build()

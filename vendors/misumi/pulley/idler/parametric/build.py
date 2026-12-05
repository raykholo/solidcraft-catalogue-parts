"""Write the runtime package offline, then build its native configuration model."""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from vendors.misumi.pulley.idler.src import idler
from runtime.parametric.kit import build_model

PKG = HERE / 'idler'
SOURCE = HERE / 'idler'  # the committed package: its hand-written generator.rhai is copied into other package folders
MODEL = 'idler.sc'
COLS = list(idler.parameters(idler.Idler(next(iter(idler.SIZES.values())))))
GROOVES = [f'Groove {i+1} (appearance, approximate)' for i in range(60)]
BEARING2 = ['Bearing seat 2', 'Bearing 2', 'Bearing bore 2']
FLANGES = ['Tooth land','Near flange (appearance, approximate)','Far flange (appearance, approximate)']
FEATS = GROOVES + BEARING2 + FLANGES

def write_package(pkg=PKG):
    pkg=Path(pkg)
    (pkg/'tables').mkdir(parents=True,exist_ok=True)
    rows=list(idler.SIZES.values())
    (pkg/'tables/sizes.csv').write_bytes((idler.DATA/'sizes.csv').read_bytes())
    text='''format = "solidcraft-generator/2"
id = "idler"
name = "MISUMI Economy toothed and backside idlers"
license = "CC0-1.0"
model = "idler.sc"
[parameters]
raw = { type = "text", min = 1, max = 80, escape = "[A-Za-z0-9.-]" }
[[template]]
pattern = '{raw}'
'''
    for r in rows:
        text+='\n[rows.'+json.dumps(r['code'])+']\nsource = '+json.dumps(r['source'])+'\npage = '+json.dumps(r['page'])+'\nstatus = "needs_review"\n'
    (pkg/'generator.toml').write_text(text)
    for name in ('generator.rhai',):
        if pkg.resolve() != SOURCE.resolve(): (pkg/name).write_bytes((SOURCE/name).read_bytes())
    return rows

def build(out=HERE):
    pkg=Path(out)/'idler'
    rows=write_package(pkg)
    first=idler.Idler(rows[0]);initial=idler.parameters(first)
    # Every cut is created in the 60-tooth seed state, before row suppression.
    initial['teeth']=60
    initial.update(bearing_z1=0,bearing_z2=first.W-first.B,pair=1)
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(initial[k]),unit='' if k in ('teeth','groove_ratio','pair') else 'mm')) for k in COLS]
    cmds += [dict(command='component.create',params=dict(name='Idler'))]
    cmds += idler.geometry({k:k for k in COLS},60)
    configs=[]
    for r in rows:
        s=idler.Idler(r);v=idler.parameters(s)
        values={'param:'+k:str(v[k]) for k in COLS}
        values.update({'suppress:'+f:i >= (s.teeth or 0) for i,f in enumerate(GROOVES)})
        values.update({'suppress:'+f:not v['pair'] for f in BEARING2})
        values['suppress:Tooth land']=not bool(s.teeth)
        for f in FLANGES[1:]: values['suppress:'+f]=s.F==s.OD
        configs.append((s.code,values))
    def rules(ids):
        out=[]
        for i,f in enumerate(GROOVES):
            for op,on in [('gt',True),('le',False)]:
                out.append(dict(id=f'groove-{i}-{op}',name=f'Groove {i+1} {op}',
                  condition=dict(type='parameter',parameter='teeth',operator=op,expression=str(i)),
                  effect=dict(type='drive_suppression',feature=ids[f],value=not on)))
        for f in BEARING2:
            for op,on in [('gt',True),('le',False)]:
                out.append(dict(id=f.replace(' ','-')+'-'+op,name=f+' '+op,
                  condition=dict(type='parameter',parameter='pair',operator=op,expression='0'),
                  effect=dict(type='drive_suppression',feature=ids[f],value=not on)))
        for f in FLANGES:
            param,expression=('teeth','0') if f=='Tooth land' else ('F','OD')
            for op,on in [('gt',True),('le',False)]:
                out.append(dict(id='flange-'+str(FLANGES.index(f))+'-'+op,name=f+' '+op,
                  condition=dict(type='parameter',parameter=param,operator=op,expression=expression),
                  effect=dict(type='drive_suppression',feature=ids[f],value=not on)))
        return out
    build_model(pkg,MODEL,cmds,COLS,FEATS,configs,rules,first.code)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--tables-only',action='store_true');a=ap.parse_args()
    write_package() if a.tables_only else build()

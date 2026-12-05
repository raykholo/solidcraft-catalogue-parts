"""Build one configuration-driven model; each catalogue section is a suppressed branch.

Literal thread designations and two/four-hole sketches work on release hosts.
All branches share the free rail length; dimensions come exclusively from CSV.
"""
from pathlib import Path
import argparse
import importlib.util
import shutil
import sys
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.table import read_csv,num
spec=importlib.util.spec_from_file_location('miniature_build',HERE.parent/'src/build.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
PKG=HERE/'miniature-guide'
MODEL='guide.sc'

class Expr(str):
    def __add__(self,x):return Expr(f'({self}) + ({x})')
    def __radd__(self,x):return Expr(f'({x}) + ({self})')
    def __sub__(self,x):return Expr(f'({self}) - ({x})')
    def __rsub__(self,x):return Expr(f'({x}) - ({self})')
    def __truediv__(self,x):return Expr(f'({self}) / ({x})')
    def __neg__(self):return Expr(f'-({self})')

def rows():return [{k:num(v) for k,v in r.items()} for r in read_csv(HERE.parent/'data/dimensions.csv')]

def write_package():
    PKG.mkdir(parents=True,exist_ok=True)
    (PKG/'tables').mkdir(exist_ok=True)
    shutil.copyfile(HERE.parent/'data/dimensions.csv',PKG/'tables/dimensions.csv')
    text=(HERE/'package.toml.head').read_text()
    for row in rows():
        text+=f'\n[rows."{row["key"]}"]\nsource = "{row["source"]}"\npage = "{row["page"]}"\nstatus = "needs_review"\n'
    (PKG/'generator.toml').write_text(text)


def branch(row):
    # Explicit lengths make the ratio unit-less on unit-checking hosts.
    holes=Expr(f'max(2, ceil((length - {row["E_threshold"]} mm) / ({row["P"]} mm)) + 2)')
    end=Expr(f'(length - (({holes}) - 1) * {row["P"]}) / 2')
    s=SimpleNamespace(code='Miniature guide',d=row,length=Expr('length'),holes=holes,end=end)
    cs=b.commands(s)
    # Distinct feature/body names let configurations suppress a complete section.
    names={c['params'][field] for c in cs for field in ('name','body_name') if field in c['params'] and c['command'] not in ('component.create',)}
    def rename(x):
        if isinstance(x,list):return [rename(v) for v in x]
        if isinstance(x,dict):return {k:rename(v) for k,v in x.items()}
        return str(row['key'])+' '+x if isinstance(x,str) and x in names else x
    cs=[rename(c) for c in cs if c['command'] not in ('component.create','component.metadata.set','document.metadata.set')]
    features=[c['params']['name'] for c in cs if c['command'].startswith('solid.') or c['command']=='sketch.create']
    return cs,features


def model_plan():
    data=rows();features=[];branches={};cmds=[{'command':'parameters.add','params':{'name':'length','expression':'100','unit':'mm'}},
        {'command':'parameters.add','params':{'name':'rowno','expression':'0','unit':''}},
        {'command':'component.create','params':{'name':'Miniature guide'}}]
    for row in data:
        cs,fs=branch(row);branches[str(row['key'])]=fs
        cmds+=cs
        cmds.append({'command':'timeline.suppress','params':{'features':fs,'suppressed':True}})
        features+=fs
    configs=[]
    for i,row in enumerate(data):
        key=str(row['key']);values={'param:length':'100 mm','param:rowno':str(i),'param:material_code':'0','param:preload_code':'0'}
        values.update({'suppress:'+f:f not in branches[key] for f in features})
        configs.append((key,values))
    def rules(ids):
        return [{'id':'length-'+str(row['key']),'name':'Catalogue length '+str(row['key']),
            'condition':{'type':'parameter','parameter':'rowno','operator':'eq','expression':str(i)},
            'effect':{'type':'parameter_range','parameter':'length','minimum':str(row['min_length'])+' mm','maximum':str(row['max_length'])+' mm'}} for i,row in enumerate(data)]
    return cmds,features,configs,rules


def build():
    cmds,features,configs,rules=model_plan()
    cmds[0:0]=[{'command':'parameters.add','params':{'name':n,'expression':'0','unit':''}} for n in ('material_code','preload_code')]
    pk.build_model(PKG,MODEL,cmds,['length','rowno','material_code','preload_code'],features,configs,rules,configs[0][0])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');a=ap.parse_args()
    write_package()
    if not a.package_only:build()

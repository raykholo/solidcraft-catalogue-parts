"""Build catalogue configurations with a freely editable, bounded shaft length."""
import argparse, importlib.util, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.table import read_csv
from runtime.parametric.manifest import write_manifest
MODULE=importlib.import_module('.'.join(HERE.parent.relative_to(HERE.parents[4]).parts)+'.src.screw')
PKG=HERE/'screw'

class E(float):
    def __new__(cls,value,expr):
        obj=super().__new__(cls,value);obj.expr=expr;return obj
    def op(self,other,symbol,fn,reverse=False):
        a,b=(other,self) if reverse else (self,other)
        return E(fn(float(a),float(b)),f"({expression(a)} {symbol} {expression(b)})")
    def __add__(self,x):return self.op(x,'+',lambda a,b:a+b)
    def __radd__(self,x):return self.__add__(x)
    def __sub__(self,x):return self.op(x,'-',lambda a,b:a-b)
    def __rsub__(self,x):return self.op(x,'-',lambda a,b:a-b,True)
    def __mul__(self,x):return self.op(x,'*',lambda a,b:a*b)
    def __rmul__(self,x):return self.__mul__(x)
    def __truediv__(self,x):return self.op(x,'/',lambda a,b:a/b)
    def __neg__(self):return E(-float(self),f'(-{self.expr})')

def expression(x):return x.expr if isinstance(x,E) else str(x)
def symbolic(x):
    if isinstance(x,E):return x.expr
    if isinstance(x,list):return [symbolic(v) for v in x]
    if isinstance(x,dict):return {k:symbolic(v) for k,v in x.items()}
    return x

def key(r,rev=False):return f"{r['type']}{r['size']:02}{r['lead']:02}"+('-RLC' if rev else '')
def branches():
    return [(key(r,rev),r,rev) for r in MODULE.TABLE for rev in ([False] if r['type'].startswith('C-TBS') else [False,True])]
def write_package():
    PKG.mkdir(parents=True,exist_ok=True)
    rows=read_csv(HERE.parent/'data/sizes.csv')
    pk.write_csv(PKG/'tables/sizes.csv',['key']+list(rows[0]),[[f"{r['type']}{int(r['size']):02}{int(r['lead']):02}"]+list(r.values()) for r in rows])
    lines=['format = "solidcraft-generator/2"','id = "screw"','name = "MISUMI Economy ball screw"','license = "CC0-1.0"','model = "screw.sc"','','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','','[[template]]',"pattern = '{raw}'",'']
    for name,r,rev in branches():
        lines += [f'[rows."{name}"]',f'source = "{r["source"]}"',f'page = "{r["page"]}"','status = "needs_review"','']
    write_manifest(PKG/'generator.toml','\n'.join(lines),{})

def build():
    cmds=[dict(command='parameters.add',params=dict(name='L',expression='300',unit='mm')),
          dict(command='parameters.add',params=dict(name='branch',expression='0',unit=''))]
    features=[]; configs=[]
    bs=branches()
    for index,(name,r,rev) in enumerate(bs):
        s=MODULE.Screw(name,E(300,'L'),r,rev)
        stream=MODULE.commands(s)
        own=[]
        for j,c in enumerate(stream):
            if c['command'].endswith('metadata.set'):continue
            if c['command'].startswith(('solid.','sketch.create')):
                old=c['params'].get('name','Feature');new=f'{name} {j} {old}'
                c['params']['name']=new;own.append(new);features.append(new)
            # Cosmetic thread selector is literal; the saved face reference follows rebuilds.
            if c['command']=='solid.thread':
                c['params']['face']=[float(v) for v in c['params']['face']]
            cmds.append(symbolic(c))
        configs.append((name,r,index,own))
    rows=[]
    for name,r,index,own in configs:
        values={'param:L':f"{r['lmin']} mm",'param:branch':str(index)}
        values.update({f'suppress:{f}':f not in own for f in features})
        rows.append((name,values))
    def rules(ids):
        return [dict(id=f'length-{index}',name='Catalogue length range',condition=dict(type='parameter',parameter='branch',operator='eq',expression=str(index)),effect=dict(type='parameter_range',parameter='L',minimum=f"{r['lmin']} mm",maximum=f"{r['lmax']} mm")) for name,r,index,own in configs]
    pk.build_model(PKG,'screw.sc',cmds,['L','branch'],features,rows,rules,rows[0][0])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');a=ap.parse_args()
    write_package()
    if not a.package_only:build()

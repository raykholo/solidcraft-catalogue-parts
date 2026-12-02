"""Build one parameter-driven family model and its catalogue configurations."""
from pathlib import Path
import sys,importlib.util
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import build as model
from runtime.sc import CLI
specification=importlib.util.spec_from_file_location('coupling_'+HERE.parent.name,HERE.parent/'src/coupling.py')
co=importlib.util.module_from_spec(specification);sys.modules[specification.name]=co;specification.loader.exec_module(co)

def parts():
    return [co.parse(s) for s in (HERE.parent/'codes.txt').read_text().splitlines() if s and not s.startswith(('!','#'))]

def spec():
    ps=parts();seed=max(ps,key=lambda p:float(p.row['D'])-p.d2)
    defaults=co.values(seed)
    if co.FAMILY=='disc':
        seed=max((p for p in ps if p.row.get('LP')),key=lambda p:float(p.row['D'])-p.d2);defaults=co.values(seed)
    if co.FAMILY=='keyless-bushing':defaults=co.values(next(p for p in ps if p.row['type']=='E-MLM' and p.row['d']=='50'))
    params=[(n,str(x),'' if n in ('clamp','extra','count','flexure_count') or n.endswith('_ratio') else 'mm',n) for n,x in defaults.items()]
    rows={p.code:model.Row(co.values(p),co.suppressed(co.values(p))) for p in ps}
    return model.Spec(name='model',params=params,derived=[],units=co.plan(),rows=rows,component='Coupling',first_values=False,rules=rules)

def build(out=None):
    return model.build_model(spec(),Path(out or HERE)/'model',CLI)

def rules(ids):
    """Keep topology selection live during atomic parameter edits."""
    import re
    pc=lambda n,op,e:dict(type='parameter',parameter=n,operator=op,expression=str(e))
    out=[]
    for u in co.plan():
        if not u.names:continue
        n=u.names[0]
        if n=='Neck':condition=pc('flange_length','lt','body_length - sleeve_length')
        elif n.startswith('Clamp screw '):condition=pc('count','ge',re.search(r'\d+',n)[0])
        elif n.endswith('disc pack (appearance, approximate)'):condition=pc('midlen','lt','length - 2 * hub')
        elif 'clamp slit' in n:condition=pc('clamp','eq',1)
        else:
            side,kind,m=re.fullmatch(r'(left|right) (clamp|set X|set Y|extra) M([\d.]+)',n).groups()
            extra=pc('clamp','eq',1 if kind=='clamp' else 0) if kind!='extra' else pc('extra','eq',1)
            condition=dict(type='all',conditions=[pc('m_'+side,'eq',m),extra])
        for name in u.names:
            for suppressed,cond in [(False,condition),(True,dict(type='not',condition=condition))]:
                out.append(dict(id='feature-'+str(ids[name])+'-'+str(suppressed).lower(),name=name+(' off' if suppressed else ' on'),condition=cond,effect=dict(type='drive_suppression',feature=ids[name],value=suppressed)))
    return out

if __name__=='__main__':build()

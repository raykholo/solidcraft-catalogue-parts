"""Build the same command stream with native numeric parameters."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.registry import Generator
from runtime.parametric.kit import build_model
G=Generator(HERE.parent)
F=G.module('frame')
PKG=HERE/'stepper-frame'
KEYS=['square','spacing','pilot','pilot_h','shaft','shaft_l','flat_l','flat_height','rear_l','hole','hole_depth']
def build():
    seed=F.parse('NEMA17-40')
    vals={k:seed.dims[k] for k in KEYS}; vals.update(length=40,flat=0,rear=0)
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(v),unit='' if k in ('flat','rear') else 'mm')) for k,v in vals.items()]
    cmds += [dict(command='component.create',params=dict(name='Motor envelope'))]
    cmds += F.geometry({k:k for k in KEYS},'length',True,True)
    configs=[]
    for fr in (17,23):
        s=F.parse(f'NEMA{fr}-40')
        v={k:s.dims[k] for k in KEYS}; v.update(length=40,flat=0,rear=0)
        configs.append((str(fr),{**{'param:'+k:str(x) for k,x in v.items()},'suppress:Shaft flat':True,'suppress:Rear shaft':True}))
    def rules(ids):
        return [dict(id=f'{p}-{n}',name=f'{p} {n}',condition=dict(type='parameter',parameter=p,operator='eq',expression=str(n)),effect=dict(type='drive_suppression',feature=ids[f],value=n==0)) for p,f in [('flat','Shaft flat'),('rear','Rear shaft')] for n in (0,1)]
    build_model(PKG,'stepper-frame.sc',cmds,list(vals),['Shaft flat','Rear shaft'],configs,rules,'17')
if __name__=='__main__': build()

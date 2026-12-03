"""Sweep every catalogue row through the independent Rhai resolver and both models."""
import sys,importlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric.harness import Harness,main
NAME='angular-contact'
B=importlib.import_module('vendors.misumi.bearing.'+NAME+'.src.bearing')
def support_from(h,res,code):
    r=dict(res['properties']['facts'])
    for k,v in list(r.items()):
        try: r[k]=float(v)
        except (ValueError,TypeError): pass
    return B.support(r)
if __name__=='__main__':
    rs=B.rows()
    h=Harness(HERE.parent,HERE/NAME,NAME+'.sc',support_from,[],[(rs[0]['code'],rs[-1]['code'])],[])
    main(h,'misumi.bearing.'+NAME,[])

"""Use independently loaded package rows for the parametric spec object."""
import csv, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import num
from vendors.misumi.pulley.idler.src.idler import Idler
PKG=HERE/'idler'

def support(harness,res,code):
    with (PKG/'tables/sizes.csv').open() as f:
        rows={r['code']:r for r in csv.DictReader(f)}
    r=rows[res['configuration']]
    return Idler({k:num(v) for k,v in r.items() if k not in ('description','material','surface')})

REBUILD=[('E-AHTF18T5100','E-AHTF30T5150'),
         ('E-AHTFW20-S3M060-3','E-AHTFW60-S3M150-12'),
         ('E-AFBD9-20W','E-AFDF59-70'),
         ('E-AFDF59-70','E-AHTF18T5100')]
if __name__=='__main__':
    h=Harness(HERE.parent,PKG,'idler.sc',support,[],REBUILD,[])
    main(h,'misumi.pulley.idler',[])

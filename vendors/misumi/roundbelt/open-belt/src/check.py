"""Check diameter, supplied length and solid volume for every catalogue row."""
import math
from runtime.check import Rows, run_measure
from runtime.sc import slug
from .belt import CLOSED

def check(b,sc,out):
    m=run_measure(sc,[{'command':'inspect.measure','params':{}}],out,slug(b.code))[0]
    r=Rows(); src=f'{b.source} {b.page}'
    r.eq('one belt body',1,m['body_count'],src)
    if not m['bodies']: return r
    body=m['bodies'][0]; bb=body['bbox']
    r.true('closed solid',body['closed'],src)
    ext=[bb['max'][i]-bb['min'][i] for i in range(3)]
    r.num('catalogue section diameter',b.diameter,ext[0],.005,src)
    length=(ext[1]-b.diameter)*math.pi if CLOSED else ext[2]
    r.num('catalogue supplied length',b.length,length,.01,src,'derived from circular centreline' if CLOSED else 'metres converted to mm')
    r.num('catalogue section times length volume',math.pi*b.diameter**2/4*b.length,body['volume'],max(.01,b.length*.001),src)
    return r

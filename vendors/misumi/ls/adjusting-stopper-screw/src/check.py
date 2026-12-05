"""Published envelope and socket/nut flats; no appearance dimension checks."""
from runtime.check import Rows, run_measure
from runtime.sc import slug

def check(s,sc,out):
    m,faces,threads=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}}],out,slug(s.code))
    R=Rows(); src='S1 12-066'
    R.eq('body count',2,m['body_count'],src)
    for b in m['bodies']:
        bb=b['bbox']; ext=[bb['max'][i]-bb['min'][i] for i in range(3)]
        if abs(ext[2]-s.d['L'])<.005:
            for i in (0,1): R.num('nominal M',s.d['M'],ext[i],.005,src)
            R.num('length L',s.d['L'],ext[2],.005,src)
        else:
            R.num('nut T',s.d['T'],ext[2],.005,src)
            R.num('nut B',s.d['B'],ext[1],.005,src)
    planes=[f for f in faces['faces'] if f.get('plane_normal') and abs(f['plane_normal'][2])<1e-6]
    R.true('socket flats B1',any(abs(abs(sum(f['centroid'][i]*f['plane_normal'][i] for i in range(3)))-s.d['socket']/2)<.005 for f in planes),src)
    R.eq('thread count',2,len(threads['threads']),src)
    return R

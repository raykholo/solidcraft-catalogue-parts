"""Measure catalogue interfaces independently of the construction commands."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug

def check(p,sc,out):
    r=run_measure(sc,[dict(command='inspect.measure',params={})],out,slug(p.code)+'.bounds')[0]
    bs=r['bodies']; R=Rows(); v=p.row; src=v['source']+' '+v['page']
    R.eq('Closed body count',3 if v['kind']=='needle' else 1,sum(b['closed'] for b in bs),src)
    lo=[min(b['bbox']['min'][i] for b in bs) for i in range(3)]
    hi=[max(b['bbox']['max'][i] for b in bs) for i in range(3)]
    length=v['E']+v['L']+v['F'] if v['kind']=='screw' else v['B']+(2*v['B1'] if v['kind']=='needle' else 0)
    od=v['A'] if v['kind']=='screw' else v['D']
    R.num('Overall axial length',length,hi[0]-lo[0],0.005,src)
    for i in (1,2): R.num('Outside diameter axis '+str(i),od,hi[i]-lo[i],0.005,src)
    replies=run_measure(sc,[dict(command='model.faces',params=dict(body=b['name'])) for b in bs],out,slug(p.code)+'.faces')
    faces=[f for r in replies for f in (r['faces'] if isinstance(r,dict) else r[0]['faces'])]
    g=cyl_groups(faces)
    R.true('Nominal bore or shoulder diameter',round(v['d']/2,3) in g,src)
    if v['kind']=='screw':
        R.true('Thread major diameter',round(v['M']/2,3) in g,src)
        planes=[f for f in faces if f.get('plane_normal')]
        R.true('Socket floor at minimum depth t',any(abs(f['centroid'][0]-v['t'])<0.005 for f in planes),src)
        for label,x in [('Head thickness E',v['E']),('Shoulder end E+L',v['E']+v['L'])]:
            R.true(label,any(abs(abs(f['plane_normal'][0])-1)<1e-6 and abs(f['centroid'][0]-x)<0.005 for f in planes),src)
        socket=[f for f in planes if abs(f['plane_normal'][0])<1e-6 and f['centroid'][0]<v['t']]
        distances=[abs(sum(f['centroid'][i]*f['plane_normal'][i] for i in (1,2))) for f in socket]
        R.true('Six socket flats at B/2',sum(abs(x-v['B']/2)<0.005 for x in distances)==6,src)
    if v['kind']=='needle':
        for b in bs:
            expected=v['B'] if 'retainer' in b['name'] else v['B1']
            R.num(b['name']+' thickness',expected,b['bbox']['max'][0]-b['bbox']['min'][0],0.005,src)
    return R

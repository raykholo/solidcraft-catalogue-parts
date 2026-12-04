"""Measure each catalogue configuration, including named hole outputs."""
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug
def check(b,sc,out):
    r=b.row
    res=run_measure(sc,[{"command":"inspect.measure","params":{}},{"command":"model.faces","params":{"body":b.code}},{"command":"model.threads","params":{}},{"command":"document.metadata","params":{}}],out,slug(b.code))
    R=Rows(); m=res[0]; bb=m['bodies'][0]['bbox']; src='S1 p.'+r['page']
    R.eq('one closed insert',1,m['body_count'] if m['bodies'][0]['closed'] else 0,src)
    for axis,key in [(0,'L'),(1,'H' if float(r['H']) else 'A'),(2,'H' if float(r['H']) else 'A')]:
        R.num(key+' extent',float(r[key]),bb['max'][axis]-bb['min'][axis],.005,src)
    faces=res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
    g=cyl_groups(faces)
    if r['series']!='10':
        for key in ['A','P']:
            R.true(key+' cylinder',round(float(r[key])/2,3) in g,src)
    R.true('cosmetic thread designation',r['designation'] in str(res[2]),src)
    desc=find_key(res[3],'description') or ''
    for key in ['hole_d','hole_depth','hole_end_d','hole_taper','cb_d_min','cb_d_max','cb_depth_min','cb_depth_mean','boss_d_optimum_low','boss_d_optimum_high']:
        R.true(key+' named output',f"{key}={float(r[key]):g}" in desc or f"{key}={r[key]}" in desc,src+'; p.5 depth rule')
    if float(r['H']):
        R.true('head H cylinder',round(float(r['H'])/2,3) in g,src)
        R.true('head thickness T',any(f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6 and abs(f['centroid'][0]-float(r['T']))<.005 for f in faces),src)
    return R

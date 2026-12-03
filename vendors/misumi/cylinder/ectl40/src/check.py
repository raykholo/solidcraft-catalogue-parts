"""Check the retracted length, pilot and rod against every selected catalogue row."""
from runtime.check import Rows,run_measure
from runtime.sc import slug

def check(s,sc,out):
    results=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}}],out,slug(s.code))
    r=Rows(); bodies=results[0]['bodies']; d=s.d
    def extent(body,axis): return body['bbox']['max'][axis]-body['bbox']['min'][axis]
    body=bodies[0]
    r.num('body envelope width',d['width'],extent(body,0),0.005,'S1 '+d['page'])
    r.num('body envelope height',d['width'],extent(body,1),0.005,'S1 '+d['page'])
    low=min(b['bbox']['min'][2] for b in bodies); high=max(b['bbox']['max'][2] for b in bodies)
    r.num('retracted overall L for selected stroke',s.length,high-low,0.005,'S2 stroke table')
    for name,diameter,height in [('Pilot',d['pilot'],d['pilot_length']),('Push rod',d['rod'],d['nose']-d['tip']-d['pilot_length']),('Rod end',d['tip_diameter'],d['tip'])]:
        b=next(b for b in bodies if b['name']==name)
        r.num(name+' diameter',diameter,extent(b,0),0.005,'S1 '+d['page'])
        r.num(name+' length',height,extent(b,2),0.005,'S1 '+d['page'])
    faces=results[1]['faces'] if isinstance(results[1],dict) else results[1][0]['faces']
    if d['mount_thread'] and d['mount_pitch']:
        cylinders=[f['cylinder'] for f in faces if f.get('cylinder')]
        for x in (-d['mount_pitch']/2,d['mount_pitch']/2):
            for y in (-d['mount_pitch']/2,d['mount_pitch']/2):
                r.true(f'mount axis {x:g}, {y:g}',any(abs(c['origin'][0]-x)<0.005 and abs(c['origin'][1]-y)<0.005 and abs(abs(c['axis'][2])-1)<1e-6 for c in cylinders),'S1 '+d['page'])
    return r

"""Check the retracted length, pilot and rod against every selected catalogue row."""
from runtime.check import Rows,run_measure
from runtime.sc import slug
from .cylinder import E,B,T,base_holes
from math import sqrt

def check(s,sc,out):
    results=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}}],out,slug(s.code))
    r=Rows(); bodies=results[0]['bodies']; d=s.d
    def extent(body,axis): return body['bbox']['max'][axis]-body['bbox']['min'][axis]
    body=next(b for b in bodies if b['name']==s.code)
    r.num('front block width',E['front_width'],extent(body,0),0.005,'S1 '+d['page'])
    r.num('body envelope height',E['height'],extent(body,1),0.005,'S1 '+d['page'])
    low=min(b['bbox']['min'][2] for b in bodies); high=max(b['bbox']['max'][2] for b in bodies)
    r.num('retracted overall L for selected stroke',s.length,high-low,0.005,'S2 stroke table')
    for name,diameter,height in [('Pilot',d['pilot'],d['pilot_length']),('Push rod',d['rod'],d['nose']-d['tip']-d['pilot_length']),('Rod end',d['tip_diameter'],d['tip'])]:
        b=next(b for b in bodies if b['name']==name)
        r.num(name+' diameter',diameter,extent(b,0),0.005,'S1 '+d['page'])
        r.num(name+' length',height,extent(b,2),0.005,'S1 '+d['page'])
    faces=results[1]['faces'] if isinstance(results[1],dict) else results[1][0]['faces']
    if d['mount_thread']:
        pitch=E['mount_pcd']/sqrt(2) if E['mount_pcd'] else d['mount_pitch']
        cylinders=[f['cylinder'] for f in faces if f.get('cylinder')]
        for x in (-pitch/2,pitch/2):
            for y in (-pitch/2,pitch/2):
                r.true(f'mount axis {x:g}, {y:g}',any(abs(c['origin'][0]-x)<0.005 and abs(c['origin'][1]-y)<0.005 and abs(abs(c['axis'][2])-1)<1e-6 for c in cylinders),'S1 '+d['page'])
    if E['flange_width']:
        flange=next(b for b in bodies if b['name']=='Front flange')
        measured=run_measure(sc,[{'command':'model.faces','params':{'body':'Front flange'}}],out,slug(s.code)+'-flange')[0]
        cylinders=[f['cylinder'] for f in measured['faces'] if f.get('cylinder')]
        for x in (-E['hole_x']/2,E['hole_x']/2):
            for y in (-E['hole_y']/2,E['hole_y']/2):
                r.true(f'flange hole {x:g}, {y:g}',any(abs(c['origin'][0]-x)<0.005 and abs(c['origin'][1]-y)<0.005 and abs(c['radius']*2-E['hole_diameter'])<0.005 for c in cylinders),'S1 '+d['page'])
        for axis,key in enumerate(('flange_width','flange_height','flange_thickness')):
            r.num(key,E[key],extent(flange,axis),0.005,'S1 '+d['page'])
    base=next(b for b in bodies if b['name']=='Base')
    r.num('base width',B['width'],extent(base,0),0.005,'S1 '+B['page'])
    r.num('base height',B['height'],extent(base,1),0.005,'S1 '+B['page'])
    bm=run_measure(sc,[{'command':'model.faces','params':{'body':'Base'}}],out,slug(s.code)+'-base')[0]
    bores=[f['cylinder'] for f in bm['faces'] if f.get('cylinder') and abs(abs(f['cylinder']['axis'][1])-1)<1e-6]
    r.eq('base mounting hole count',len(base_holes(s)),sum(abs(2*c['radius']-B['hole_diameter'])<0.005 for c in bores),'S2 mounting table')
    for i,(x,z) in enumerate(base_holes(s)):
        r.true(f'base hole {i+1} axis and diameter',any(abs(c['origin'][0]-x)<0.005 and abs(c['origin'][2]-z)<0.005 and abs(2*c['radius']-B['hole_diameter'])<0.005 for c in bores),'S1 '+B['page'])
    r.num('axis height above reference surface',E['axis_height'],-body['bbox']['min'][1],0.005,'S1 '+E['page'])
    rodend=next(b for b in bodies if b['name']=='Rod end')
    r.num('front face to rod end',d['nose'],rodend['bbox']['max'][2],0.005,'S1 '+d['page'])
    r.num('pilot starts at front datum',0,next(b for b in bodies if b['name']=='Pilot')['bbox']['min'][2],0.005,'S1 '+d['page'])
    rear=next(b for b in bodies if b['name']=='Rear bracket')
    slide=next(b for b in bodies if b['name']=='Slide block')
    r.num('slide axial length',T['slide_length'],extent(slide,2),0.005,'S1 '+T['page'])
    r.num('slide width',T['slide_width'],extent(slide,0),0.005,'S1 '+T['page'])
    for i in range(2):
        z=-B['front_datum']-T['dowel_offset']-i*T['dowel_pitch']
        r.true(f'dowel {i+1} diameter and axis',any(abs(c['origin'][0])<0.005 and abs(c['origin'][2]-z)<0.005 and abs(c['radius']*2-T['dowel_diameter'])<0.005 for c in bores),'S1 '+T['page'])
    from .cylinder import SENSOR
    switches=[b for b in bodies if b['name'].startswith('Sensor ')]
    r.eq('sensor count',s.sensors,len(switches),'S2 '+SENSOR['page'])
    for switch in switches:
        for axis,key in enumerate(('width','height','length')):
            r.num(switch['name']+' '+key,float(SENSOR[key]),extent(switch,axis),0.005,'S2 '+SENSOR['page'])
    from .cylinder import motor_geometry,FOLD
    x,y,z,m=motor_geometry(s)
    mount=next(b for b in bodies if b['name']=='Motor mount')
    measured=run_measure(sc,[{'command':'model.faces','params':{'body':'Motor mount'}}],out,slug(s.code)+'-motor')[0]
    bores=[f['cylinder'] for f in measured['faces'] if f.get('cylinder')]
    r.true('motor locating bore diameter',any(abs(c['radius']*2-float(m['bore']))<0.005 for c in bores),'S2 '+m['page'])
    pitch=float(m['pcd'])/sqrt(2)
    for dx in (-1,1):
        for dy in (-1,1):
            r.true(f'motor bolt circle {dx} {dy}',any(abs(c['origin'][0]-x-dx*pitch/2)<0.005 and abs(c['origin'][1]-y-dy*pitch/2)<0.005 and abs(c['radius']*2-float(m['thread']))<0.005 for c in bores),'S2 '+m['page'])
    if s.direction!='BC':
        cover=next(b for b in bodies if b['name']=='Belt cover')
        key='side_span' if s.direction in ('BL','BR') else 'down_span'
        axis=0 if s.direction in ('BL','BR') else 1
        r.num('folded cover '+key,FOLD[key],extent(cover,axis),0.005,'S1 '+d['page'])
        if FOLD['bracket_pitch']:
            measured=run_measure(sc,[{'command':'model.faces','params':{'body':'Belt cover'}}],out,slug(s.code)+'-belt')[0]
            holes=[f['cylinder'] for f in measured['faces'] if f.get('cylinder')]
            for dx in (-1,1):
                for dy in (-1,1):
                    r.true(f'belt bracket thread {dx} {dy}',any(abs(c['origin'][0]-dx*FOLD['bracket_pitch']/2)<0.005 and abs(c['origin'][1]-dy*FOLD['bracket_pitch']/2)<0.005 and abs(c['radius']*2-FOLD['bracket_thread'])<0.005 for c in holes),'S1 '+d['page'])
        if axis==0: r.num('folded cover height',FOLD['side_height'],extent(cover,1),0.005,'S1 '+d['page'])
    return r

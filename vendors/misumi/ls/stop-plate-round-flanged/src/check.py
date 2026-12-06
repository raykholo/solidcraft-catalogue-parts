"""Check catalogue dimensions against measured faces; never certify unmeasured rows."""
from runtime.check import Rows, run_measure
from runtime.sc import slug
from .plate import C, DATA
from .settings import KIND
from runtime.table import read_csv


def check(s, sc, out):
    result = run_measure(sc, [
        {'command': 'inspect.measure', 'params': {}},
        {'command': 'model.faces', 'params': {'body': s.code}},
        {'command': 'model.faces', 'params': {'body': s.code+' lever (appearance, approximate)'}},
    ], out, slug(s.code))
    m, f, lever_faces = result
    faces = f['faces'] if isinstance(f, dict) else f[0]['faces']
    r = Rows()
    r.eq('plate and lever bodies', 2, m['body_count'], 'S1')
    r.true('closed solid', all(b['closed'] for b in m['bodies']), 'S1')
    plate = next(b for b in m['bodies'] if b['name'] == s.code)
    bb = plate['bbox']
    extent = [bb['max'][i] - bb['min'][i] for i in range(3)]
    def cyl(dia, axis=1):
        return [f['cylinder'] for f in faces if f.get('cylinder')
                and abs(f['cylinder']['radius'] - dia/2) < .005
                and abs(abs(f['cylinder']['axis'][axis])-1) < 1e-6]
    def span(dia, axis, at=None):
        origins = [c['origin'][axis] for c in cyl(dia)
                   if at is None or all(abs(c['origin'][i]-v)<.005 for i,v in at.items())]
        return max(origins)-min(origins) if origins else None
    def plane(value, axis):
        return any(f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6
                   and abs(f['centroid'][axis]-value)<.005 for f in faces)
    def outer_diameter():
        rings = [c for c in cyl_outer() if abs(c['origin'][0])<.005 and abs(c['origin'][2])<.005]
        return max((2*c['radius'] for c in rings), default=None)
    def cyl_outer():
        return [f['cylinder'] for f in faces if f.get('cylinder')
                and abs(abs(f['cylinder']['axis'][1])-1)<1e-6]
    d = s.d
    observations = {'D': bool(cyl(d['D']))}
    if KIND in ('square-support','round-support'):
        # D is the mating support's bearing I.D. Q, not a plate dimension.
        observations.pop('D')
    fixed = {}
    if KIND in ('side-handle', 'top-handle', 'compact', 'square-support'):
        if KIND == 'square-support':
            observations.update(T=extent[2], R=extent[1], H=None, E=bool(cyl(d['E'])))
            fixed.update(width=extent[0], mount_pitch=span(C['mount_d'],0),
                         mount_d=bool(cyl(C['mount_d'])), cb_d=bool(cyl(C['cb_d'])),
                         cb_depth=plane(C['cb_depth'],1))
        else:
            observations.update(B=extent[0])
            fixed.update(depth=extent[1])
            if KIND == 'compact':
                bore = cyl(d['D']); mount = cyl(C['mount_d'])
                observations['P'] = abs(bore[0]['origin'][2]-mount[0]['origin'][2]) if bore and mount else None
                fixed['mount_d'] = bool(mount)
            else:
                observations.update(A=extent[2], C=span(d['d'],0), d=bool(cyl(d['d'])))
            bore = cyl(d['D'])
            observations['E'] = extent[2]-bore[0]['origin'][2] if bore else None
            axis = 2 if KIND=='top-handle' else 0
            clamp = cyl(C['clamp_thread'],axis)
            observations['G'] = (abs(clamp[0]['origin'][0]) if axis==2 else extent[2]-clamp[0]['origin'][2]) if clamp else None
    elif KIND in ('indicator','round-square'):
        fixed.update(width=extent[0],height=extent[2],aux_d=bool(cyl(C['aux_d'])),mount_pitch=span(C['clamp_thread'],0,{2:C['mount_z']}))
        if KIND=='indicator': observations.update(L=extent[1],D1=bool(cyl(d['D1'])))
        else: fixed['depth']=extent[1]
    else:
        if KIND=='round-support':
            observations.update(A=outer_diameter(),B=extent[0],R=extent[1],C=bool(cyl(d['C'])),E=bool(cyl(d['E'])))
            fixed.update(mount_d=bool(cyl(C['mount_d'])),small_d=bool(cyl(C['small_d'])),cb_d=bool(cyl(C['cb_d'])),cb_depth=plane(C['cb_depth'],1))
        elif KIND=='round-bearing':
            observations.update(H=outer_diameter(),W=extent[0],L=extent[1],BD=bool(cyl(d['BD'])),d=bool(cyl(d['d'])),P=span(d['d'],2),F=span(d['d'],0),T=plane(d['L']-d['T'],1))
        else:
            observations.update(A=extent[2],H=extent[1],d=bool(cyl(d['d'])),T=plane(d['H']-d['T'],1))
    def origin(dia, axis, coordinate):
        values=cyl(dia,axis)
        return values[0]['origin'][coordinate] if values else None
    def delta(a,b):
        return None if a is None or b is None else a-b
    fixed.update(slit=plane(-C['slit']/2,0) and plane(C['slit']/2,0),
                 clamp_thread=bool(cyl(C['clamp_thread'],2 if KIND in ('top-handle','round-flanged') else 0)))
    if 'clamp_clearance' in C:
        fixed['clamp_clearance']=bool(cyl(C['clamp_clearance'],2 if KIND in ('top-handle','round-flanged') else 0))
    if KIND in ('side-handle','top-handle','compact','square-support'):
        fixed['bottom']=origin(C.get('mount_d',d.get('d')),1,2) if KIND!='square-support' else None
        if KIND=='top-handle': fixed['slit']=plane(extent[2]-d['E'],2) and plane(extent[2]-d['E']+C['slit'],2)
        if KIND=='square-support':
            observations['H']=delta(origin(d['E'],1,2),origin(C['mount_d'],1,2))
            fixed.update(mount_z=origin(C['mount_d'],1,2),rear_wall=plane(d['R']-C['rear_wall'],1),
                         step_radial=bool(cyl(d['D']+2*C['step_radial'])),
                         upper_offset=delta(extent[2],origin(C['clamp_thread'],0,2)),
                         relief_offset=delta(extent[2],origin(C['relief_d'],1,2)))
    if KIND in ('round-square','indicator'):
        fixed.update(mount_z=origin(C['clamp_thread'],1,2),bore_z=origin(d['D'],1,2),
                     aux_z=origin(C['aux_d'],1,2),clamp_z=origin(C['clamp_thread'],0,2))
        if KIND=='indicator':
            fixed.update(bearing_offset=plane(C['bearing_offset'],1),slit_end=plane(d['L']-C['slit_end'],1))
    if KIND=='round-bearing': fixed['seat_lip']=plane(d['L']-d['T']+C['seat_lip'],1)
    if KIND=='round-support':
        observations['G']=delta(0,origin(C['clamp_thread'],0,2))
        fixed.update(rear_wall=plane(d['R']-C['rear_wall'],1),mount_pitch=span(C['mount_d'],2))
    if KIND=='round-flanged':
        observations.update(B=plane(d['B']/2,2) and plane(-d['B']/2,2),
                            L=plane(d['L']/2,0) and plane(-d['L']/2,0),
                            C=delta(d['L']/2,origin(C['clamp_thread'],2,0)))
        mounts=cyl(d['d'])
        if len(mounts)>=2:
            dx=span(d['d'],0); dz=span(d['d'],2)
            observations['P']=(dx*dx+dz*dz)**.5
            from math import atan2, degrees
            fixed['angle']=degrees(atan2(dx,dz))
        fixed['slit']=plane(0,2) and plane(C['slit'],2)
    lever = next(b for b in m['bodies'] if b['name']==s.code+' lever (appearance, approximate)')['bbox']
    fixed['handle_reach']=lever['max'][0]-lever['min'][0]
    fixed['handle_rise']=lever['max'][2]-lever['min'][2]
    lf=lever_faces['faces'] if isinstance(lever_faces,dict) else lever_faces[0]['faces']
    if KIND in ('top-handle','round-flanged'):
        base=extent[2] if KIND=='top-handle' else d['B']/2
        end=lever['min'][0] if KIND=='top-handle' else lever['max'][0]
        walls=[f for f in lf if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6 and abs(f['centroid'][0]-end)<.005]
        fixed['handle_outer']=2*(walls[0]['centroid'][2]-base)-C['handle_rise'] if walls else None
    else:
        caps=[f for f in lf if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6 and abs(f['centroid'][2]-lever['max'][2])<.005]
        fixed['handle_tip']=2*(bb['min'][0]-caps[0]['centroid'][0])-C['handle_reach'] if caps else None
    # Every dimension gets a separate result. Missing measurement mappings fail,
    # rather than comparing the input table to itself or claiming coverage.
    for row in read_csv(DATA/'sizes.csv'):
        if row['code'] != s.code: continue
        for key,value in d.items():
            if key in ('mass','sin_angle','cos_angle') or (key=='D' and KIND in ('square-support','round-support')): continue
            got = observations.get(key)
            cite = f"{row['source']} p.{row['page']} {key}"
            if isinstance(got,bool): r.true(key,got,cite)
            elif got is None: r.true(key,False,cite,'Measurement mapping incomplete')
            else: r.num(key,value,got,.005,cite)
    for row in read_csv(DATA/'drawing.csv'):
        key=row['name']
        if row['status'] in ('approximate','derived') or key in ('sin_angle','cos_angle'): continue
        got=fixed.get(key)
        cite=f"{row['source']} p.{row['page']} {key}"
        if isinstance(got,bool): r.true(key,got,cite)
        elif got is None: r.true(key,False,cite,'Measurement mapping incomplete')
        else: r.num(key,C[key],got,.005,cite)
    return r

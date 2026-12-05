"""Geometric checks for all cited primary-layout robot tables."""
from runtime.check import Rows, find_key
from runtime.sc import slug


def check(s, sc, out, measure):
    results = measure(sc, [
        {'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':s.code}},
        {'command':'model.threads','params':{}},
        {'command':'component.metadata','params':{'component':s.code}},
        {'command':'document.metadata','params':{}}], out, slug(s.code))
    m, f, t, metadata, doc = results
    faces = f['faces'] if isinstance(f, dict) else f[0]['faces']
    threads = t['threads']
    R = Rows(); d=s.d; row=s.row
    source = f"S2 {row['page']}"
    R.eq('one closed envelope body',1,m['body_count'] if all(b['closed'] for b in m['bodies']) else 0,source)
    bb=m['bodies'][0]['bbox']
    R.num('actuator length plus primary mount extension',row['length']+d['extension'],bb['max'][0]-bb['min'][0],.005,source)
    R.num('height to carriage top',d['top_h'],bb['max'][2],.005,source)
    # Plane locations test labelled carriage outlines separately from the larger
    # base envelope. Values taken from appearance.csv are deliberately skipped.
    def planes(axis):
        return [x['centroid'][axis] for x in faces if x.get('plane_normal') and abs(abs(x['plane_normal'][axis])-1)<1e-6]
    def near(v, want): return any(abs(x-want)<.005 for x in v)
    for axis, key, center in [(0,'table_l',d['origin']),(1,'table_w',0)]:
        if key in d:
            R.true(key+' bounding planes',near(planes(axis),center-d[key]/2) and near(planes(axis),center+d[key]/2),source)
    R.true('base width planes',near(planes(1),-d['width']/2) and near(planes(1),d['width']/2),source)
    if d['extension']:
        R.num('primary motor-mount extension',-d['extension'],bb['min'][0],.005,source)
    # Each thread must occur at the printed longitudinal coordinates and, when
    # labelled, the transverse pitch. Never assert approximate coordinates.
    top_x=sorted(set(round(x,4) for x,y in s.top_points()))
    top=[v for v in threads if v['designation']==s.ordering['top_thread'] and any(abs(v['axis_point'][0]-x)<.005 for x in top_x)]
    R.eq('table tapped mounting count',len(s.top_points()),len(top),source)
    R.true('table longitudinal mounting coordinates',sorted(round(v['axis_point'][0],4) for v in top)==sorted(round(x,4) for x,y in s.top_points()),source)
    if 'top_y' in d:
        R.true('table transverse mounting pitch',bool(top) and all(abs(abs(v['axis_point'][1])-d['top_y']/2)<.005 for v in top),source)
    R.true('table thread designation and effective depth',bool(top) and all(v['designation']==s.ordering['top_thread'] and abs(abs(v['end']-v['start'])-d['top_depth'])<.01 for v in top),source)
    base=s.base_points()
    if base:
        if s.ordering['base_thread']:
            got=[v for v in threads if v['designation']==s.ordering['base_thread'] and any(abs(v['axis_point'][0]-x)<.005 and abs(v['axis_point'][1]-y)<.005 for x,y in base)]
            coords={(round(v['axis_point'][0],4),round(v['axis_point'][1],4)) for v in got}
            R.eq('base mounting coordinates and N',set((round(x,4),round(y,4)) for x,y in base),coords,source)
            R.eq('base tapped count N',row['N'],len(got),source)
            R.true('base mounting thread depth',bool(got) and all(abs(abs(v['end']-v['start'])-d['base_depth'])<.01 for v in got),source)
        else:
            def cylinders(diameter):
                return {(round(c['origin'][0],4),round(c['origin'][1],4)) for f in faces if (c:=f.get('cylinder')) and abs(abs(c['axis'][2])-1)<1e-6 and abs(c['radius']-diameter/2)<.005}
            want={(round(x,4),round(y,4)) for x,y in base}
            R.eq('base bore diameter, coordinates and N',want,cylinders(d['base_d']),source)
            R.eq('base counterbore diameter and count',want,cylinders(d['cb_d']),source)
            R.true('counterbore shoulder depth',near(planes(2),d['cb_depth']),source)
            R.true('base web thickness',near(planes(2),d['web']),source)
        R.eq('catalogue N agrees with measured pattern',row['N'],len(base),source)
        # These table fields describe the same measured station array. Assert
        # their relationships in addition to the per-hole coordinate checks.
        xs=sorted(set(x for x,y in base))
        regular=xs[:-1] if d['base_end'] else xs
        R.eq('M regular pitch intervals',row['M'],len(regular)-1,source)
        last=regular[-1]
        R.num('A final regular station to end datum',row['A'],row['length']-d.get('base_end',0)-last,.005,source)
    R.eq('part number',s.code,find_key(metadata,'part_number'), 'S1')
    R.eq('document part number',s.code,find_key(doc,'part_number'),'S1')
    return R

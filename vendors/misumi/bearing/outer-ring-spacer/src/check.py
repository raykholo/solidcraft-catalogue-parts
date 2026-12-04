"""Independent built-geometry checks for every ordering row in sizes.csv.

Manufacturing tolerances and mounting-groove reference dimensions are metadata,
not simulated fits. Illustration-only dimensions are deliberately not checked.
"""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from .part import FAMILY, AN_BEVEL
from runtime.metric_thread import thread_designation


def check(s, sc, out):
    r = s.row
    names = s.bodies
    cmds = [{'command': 'inspect.measure', 'params': {}}, {'command': 'model.threads', 'params': {}},
            {'command': 'component.metadata', 'params': {'component': s.code}}, {'command': 'document.metadata', 'params': {}}]
    cmds += [{'command': 'model.faces', 'params': {'body': n}} for n in names]
    replies = run_measure(sc, cmds, out, slug(s.code))
    bodies, threads = replies[0]['bodies'], replies[1]['threads']
    faces = {n: q['faces'] for n, q in zip(names, replies[4:])}
    R, src = Rows(), r['source'] + ' ' + r['page']
    R.eq('closed body count', len(names), sum(b['closed'] for b in bodies), src)
    body = next((b for b in bodies if b['name'] == s.code), bodies[0])
    fs = faces[s.code]
    groups = cyl_groups(fs)
    def diameter(label, value, f=fs):
        R.true(label, round(value / 2, 3) in cyl_groups(f), src)
    def plane(label, axis, value, f=fs):
        R.true(label, any(q.get('plane_normal') and abs(abs(q['plane_normal'][axis])-1)<1e-6 and abs(q['centroid'][axis]-value)<.005 for q in f), src)
    def height(label, expected, b=body):
        R.num(label, expected, b['bbox']['max'][2]-b['bbox']['min'][2], .005, src)
    def cylinder_centers(value, f=fs):
        return [q['centroid'][2] for q in f if q.get('cylinder') and abs(q['cylinder']['radius']-value/2)<.0005 and abs(abs(q['cylinder']['axis'][2])-1)<1e-6]
    diameter('outer diameter D', r['D'])
    diameter('bearing shaft or bore diameter', r['d'])
    if FAMILY == 'outer-ring-spacer':
        height('length L', r['L'])
        R.true('catalogue length range and increment', r['Lmin']<=r['L']<=r['Lmax'] and abs(r['L']/r['Lstep']-round(r['L']/r['Lstep']))<1e-7, src)
        R.eq('no threads', 0, len(threads), src)
        desc = find_key(replies[3], 'description') or ''
        R.true('manufacturing tolerances documented', 'D tolerance' in desc and 'd tolerance' in desc and 'L tolerance' in desc, src)
    elif FAMILY == 'shaft-screw':
        E, L, F = r['E'], r['L'], r['F']
        height('overall E + L + F', E+L+F)
        plane('head shoulder E', 2, E)
        plane('shaft end E + L', 2, E+L)
        plane('socket minimum depth t', 2, r['t'])
        plane('socket right flat B/2', 0, r['B']/2)
        plane('socket left flat -B/2', 0, -r['B']/2)
        td = float(r['thread'].split('x')[0][1:])
        diameter('threaded end nominal diameter', td)
        # Cylindrical head face starts at the published chamfer height C.
        cz = cylinder_centers(r['D'])
        R.true('head chamfer C', any(abs(2*z-E-r['C'])<.005 for z in cz), src)
        R.true('shaft tolerance and shoulder radius limit documented', 'R <= 0.5' in s.description and '-0.05/-0.01' in s.description, src)
    else:
        kind = r['kind']
        height('nut width h or B', r['B'] if kind=='eccentric' else r['L'])
        # Groove walls and radial floors verify both printed wrench dimensions.
        for i in [0,1]:
            plane('groove width +g/2 axis '+str(i), i, r['g']/2)
            plane('groove width -g/2 axis '+str(i), i, -r['g']/2)
            plane('groove floor D/2-t axis '+str(i), i, r['D']/2-r['t'])
            plane('groove floor -D/2+t axis '+str(i), i, -r['D']/2+r['t'])
        if kind in ('AN','ANAW'):
            top = [q for q in fs if q.get('plane_normal') and abs(abs(q['plane_normal'][2])-1)<1e-6 and abs(q['centroid'][2]-r['L'])<.005]
            area = sum(q['area'] for q in top)
            R.num('end diameter D2 from annular face', r['seat'], math.sqrt(4*area/math.pi+r['d']**2), .01, src)
            ch = (r['D']-r['seat'])/2*math.tan(math.radians(AN_BEVEL))
            R.true('30 degree nut bevel', any(abs(2*z-r['L']+ch)<.005 for z in cylinder_centers(r['D'])), src)
            if kind=='ANAW':
                wb = next(b for b in bodies if b['name']==names[1])
                wf = faces[names[1]]
                height('washer overall height V', r['V'], wb)
                diameter('washer bore d1', r['washer_d1'], wf)
                diameter('washer root circle D4', r['D4'], wf)
                plane('washer key k', 1, r['washer_k']-r['washer_d1']/2, wf)
                plane('washer key width S1/2', 0, r['S1']/2, wf)
                plane('washer sheet thickness t', 2, -r['washer_t'], wf)
                inclined=[q for q in wf if q.get('plane_normal') and abs(abs(q['plane_normal'][2])-math.cos(math.radians(r['tab_angle'])))<1e-6]
                R.at_least('bent tooth count and 25 degree angle', r['teeth'], len(inclined), src)
                tips=[q for q in wf if q.get('plane_normal') and abs(q['plane_normal'][2])<1e-6
                      and abs(q['centroid'][2]-(r['V']-1.5*r['washer_t']))<.005
                      and math.hypot(q['centroid'][0],q['centroid'][1])>r['D4']/2]
                R.eq('outer tab count',r['teeth'],len(tips),src)
                for index,q in enumerate(tips):
                    width=q['area']/r['washer_t']
                    R.num('tab width S2 '+str(index+1),r['S2'],width,.005,src)
                    diameter_at_tip=math.sqrt(4*(q['centroid'][0]**2+q['centroid'][1]**2)+width**2)
                    R.num('outer tooth diameter D3 '+str(index+1),r['D3'],diameter_at_tip,.01,src)

        elif kind=='F':
            diameter('rear seating diameter d', r['seat'])
            plane('rear relief 0.5', 2, r['relief'])
            lock=[t for t in threads if thread_designation(t['designation'])==thread_designation(r['lock_m'])]
            R.eq('four locking screw threads '+r['lock_m'],4,len(lock),src)
            axes=[c['axis'] for q in fs if (c:=q.get('cylinder')) and abs(abs(c['axis'][2])-math.cos(math.radians(r['angle'])))<1e-6]
            R.at_least('locking hole 60 degree axes',4,len(axes),src)
            R.true('locking hole 45 degree azimuths', len(axes)>=4 and all(abs(abs(a[0])-abs(a[1]))<1e-6 for a in axes),src)
        else:
            ub=next(b for b in bodies if b['name']==names[1]);uf=faces[names[1]]
            height('upper nut B',r['B'],ub)
            total=max(b['bbox']['max'][2] for b in bodies)-min(b['bbox']['min'][2] for b in bodies)
            R.num('set minimum thickness L',r['Lmin'],total,.005,src)
            R.true('set within printed L range',r['Lmin']-.005<=total<=r['Lmax']+.005,src)
            R.true('lower cone depth e',any(abs(2*z-r['B']+r['e'])<.005 for z in cylinder_centers(r['D'])),src)
            plane('upper bore start B',2,r['B'],uf)
            R.true('upper remaining bore length b',any(abs(2*(z-r['B'])-r['b'])<.005 for z in cylinder_centers(r['d'],uf)),src)
            R.num('upper seating depth e1 from bodies',r['e1'],2*r['B']-total,.005,src)
    if r['thread']:
        expected=2 if r.get('kind')=='eccentric' else 1
        R.eq('main cosmetic thread '+r['thread'],expected,sum(thread_designation(t['designation'])==thread_designation(r['thread']) for t in threads),src)
    R.eq('component part number',s.code,find_key(replies[2],'part_number'),'-')
    R.eq('design part number',s.code,find_key(replies[3],'part_number'),'-')
    R.eq('description including material and finish',s.description,find_key(replies[3],'description'),'-')
    return R

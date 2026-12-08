"""Independent nominal envelope, bore and shoulder measurements."""
import math
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug
from .idler import WIDE


def check(p, sc, out):
    r = p.row
    cite = f'{r["source"]} {r["page"]}'
    names = ['Pulley', 'Bearing envelope'] + (['Shaft'] if p.threaded else [])
    replies = run_measure(sc, [dict(command='inspect.measure', params={})] +
                          [dict(command='model.faces', params=dict(body=n)) for n in names] +
                          [dict(command='document.metadata', params={})], out, slug(p.code))
    result = Rows()
    bodies = {b['name']: b for b in replies[0]['bodies']}
    faces = {}
    for name, reply in zip(names, replies[1:]):
        faces[name] = reply['faces'] if isinstance(reply, dict) else reply[0]['faces']
    def extent(name, axis):
        bb = bodies[name]['bbox']
        return bb['max'][axis]-bb['min'][axis]
    def diameter(name, label, expected):
        radii = [f['cylinder']['radius']*2 for f in faces[name] if f.get('cylinder')]
        got = min(radii, key=lambda x: abs(x-expected)) if radii else None
        result.num(label, expected, got, .005, cite)
    length = r['T'] if WIDE else r['B']
    result.num('outside diameter D', r['D'], extent('Pulley', 1), .005, cite)
    result.num('width T' if WIDE else 'width B', length, extent('Pulley', 0), .005, cite)
    diameter('Pulley', 'bearing seat P', r['P'])
    if WIDE:
        diameter('Pulley', 'relief diameter dh', r['dh'])
        planes = [f['centroid'][0] for f in faces['Pulley'] if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
        result.num('bearing seat depth t', r['t'], min(planes, key=lambda x:abs(x-r['t'])) if planes else None, .005, cite)
    # Published sections: .codex-ref/pages/731.jpg (07-092), wide 60-degree
    # tangent flanks; .codex-ref/pages/732.jpg (07-093), narrow semicircle
    # with its centre 0.1 mm above PD. Use measured areas, never geometry().
    pf = faces['Pulley']
    outer = extent('Pulley', 1)/2
    curved = [f for f in pf if not f.get('cylinder') and not f.get('plane_normal')]
    root_faces = [f for f in curved if abs(f['centroid'][0]-length/2) < .005]
    arc = root_faces[0]['area'] if len(root_faces) == 1 else None
    theta = math.radians(180-r['angle']) if WIDE else math.pi
    radius = r['R']
    # Surface of revolution integral: A = 2*pi*R*(C*theta-2*R*sin(theta/2)).
    centre = None if arc is None else (arc/(2*math.pi*radius)+2*radius*math.sin(theta/2))/theta
    result.num('groove root diameter D1', r['D1'], None if centre is None else 2*(centre-radius), .005, cite)
    # Independently solve the same integral for R with the table root diameter.
    q = theta-2*math.sin(theta/2)
    b = r['D1']/2*theta
    measured_r = None if arc is None else 2*(arc/(2*math.pi))/(b+math.sqrt(b*b+4*q*arc/(2*math.pi)))
    result.num('groove radius R', radius, measured_r, .005, cite)
    result.num('pitch diameter PD', r['PD'], None if centre is None else 2*(centre-(0 if WIDE else r['lip'])), .005, cite)
    result.num('groove lip', r['lip'], None if centre is None else (outer-centre if WIDE else centre-r['PD']/2), .005, cite)
    if WIDE:
        # A conical flank has A=pi*(outer+join)*slant. Recover its angle
        # independently of the sketch points; require both symmetric flanks.
        flanks = [f for f in curved if abs(f['centroid'][0]-length/2) >= .005]
        result.eq('two groove flanks', 2, len(flanks), cite)
        join = r['D1']/2+radius*(1-math.sin(math.radians(r['angle']/2)))
        for i, face in enumerate(sorted(flanks, key=lambda f:f['centroid'][0])):
            slant = face['area']/(math.pi*(outer+join))
            ratio = (outer-join)/slant if slant else 2
            angle = 2*math.degrees(math.acos(ratio)) if 0 <= ratio <= 1 else None
            result.num(f'groove included angle flank {i+1}', r['angle'], angle, .05, cite)
    else:
        # Planar annuli bound a full semicircle (2R wide), not sloping rims.
        lips = [f for f in pf if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6 and .005 < f['centroid'][0] < length-.005]
        result.eq('two planar groove lips', 2, len(lips), cite)
        span = max(f['centroid'][0] for f in lips)-min(f['centroid'][0] for f in lips) if len(lips)==2 else None
        result.num('semicircular groove width 2R', 2*radius, span, .005, cite)
        for i, face in enumerate(lips):
            inner = math.sqrt(max(0, outer*outer-face['area']/math.pi))
            result.num(f'groove lip inner radius {i+1}', r['D1']/2+radius, inner, .005, cite)
    bearing = names[1]
    diameter(bearing, 'bearing outside diameter P', r['P'])
    diameter(bearing, 'bearing bore d', r['d'])
    result.num('bearing width B', r['B'], extent(bearing, 0), .005, cite)
    # p.731 (07-092): t is the depth to the seat floor the wide bearing sits on;
    # p.732 (07-093): the narrow bearing fills the width B.
    result.num('bearing axial position', r['t']-r['B'] if WIDE else 0, bodies[bearing]['bbox']['min'][0], .005, cite)
    if p.threaded:
        diameter('Shaft', 'shaft shoulder d', r['d'])
        diameter('Shaft', 'male thread nominal diameter M (envelope)', r['M'])
        result.num('shaft extension F + F1', r['F']+r['F1'], bodies['Shaft']['bbox']['max'][0]-length, .005, cite)
        planes = [f['centroid'][0] for f in faces['Shaft'] if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
        shoulder = min(planes, key=lambda x:abs(x-length-r['F1'])) if planes else None
        result.num('shoulder length F1', r['F1'], None if shoulder is None else shoulder-length, .005, cite)
        result.num('thread envelope length F', r['F'], None if shoulder is None else bodies['Shaft']['bbox']['max'][0]-shoulder, .005, cite)
    result.eq('part number', p.code, find_key(replies[-1], 'part_number'), cite)
    return result

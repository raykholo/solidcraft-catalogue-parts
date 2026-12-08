"""Check each row's nominal envelope; no internal or tolerance assertions."""
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug


def check(s, sc, out):
    replies = run_measure(sc, [dict(command='inspect.measure', params={}),
                              dict(command='document.metadata', params={})], out, slug(s.code))
    bodies = replies[0]['bodies']
    R = Rows()
    cite = f'{s.source} printed {s.page}'
    R.eq('one closed envelope', 1, sum(b['closed'] for b in bodies), cite)
    lo = [min(b['bbox']['min'][i] for b in bodies) for i in range(3)]
    hi = [max(b['bbox']['max'][i] for b in bodies) for i in range(3)]
    for i in (0, 1):
        R.num(f'outer extent axis {i}', s.D1 or s.D, hi[i]-lo[i], .005, cite)
    R.num('width B', s.B, hi[2]-lo[2], .005, cite)
    face_reply = run_measure(sc, [dict(command='model.faces', params=dict(body=bodies[0]['name']))], out, slug(s.code)+'.faces')[0]
    faces = face_reply['faces'] if isinstance(face_reply, dict) else face_reply[0]['faces']
    cylinders = cyl_groups(faces)
    for label, dia in [('bore d', s.d), ('barrel D', s.D)] + ([('flange D1', s.D1)] if s.C else []):
        R.true(label, round(dia/2, 3) in cylinders, cite)
    if s.C:
        planes = [f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
        R.true('flange shoulder at B-C', any(abs(z-(s.B-s.C))<.005 for z in planes), cite)
    R.eq('part number', s.code, find_key(replies[1], 'part_number'), '-')
    return R

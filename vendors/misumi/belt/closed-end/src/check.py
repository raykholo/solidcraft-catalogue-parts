"""Measure catalogue envelopes and repetition, without checking approximate flanks."""
import math
from runtime.check import Rows, run_measure
from runtime.sc import slug
from .belt import ROWS
from vendors.misumi.belt.timing.src.belt import APPEARANCE

def check(b, sc, out):
    result = run_measure(sc, [
        {'command': 'inspect.measure', 'params': {}},
        {'command': 'model.faces', 'params': {'body': b.code}}], out, slug(b.code))
    m, reply = result
    faces = reply['faces'] if isinstance(reply, dict) else reply[0]['faces']
    R = Rows()
    src = f'{b.source} {b.page}'
    R.eq('one belt body', 1, m['body_count'], src)
    body = m['bodies'][0]
    R.true('closed belt solid', body['closed'], src)
    bb = body['bbox']
    w = ROWS[b.profile, b.nominal]
    R.num('catalogue belt width', b.width, bb['max'][2]-bb['min'][2], .005,
          f"{w['source']} {w['page']}")
    # Side-face centroids recover the chord midpoints. Radial flanks have
    # tangential normals; root and tip chords have radial normals. The chord
    # correction recovers the radial envelope, not a claim about flank fit.
    radial = []
    for f in faces:
        n, c = f.get('plane_normal'), f.get('centroid')
        if not n or not c or abs(n[2]) > 1e-6:
            continue
        r = math.hypot(c[0], c[1])
        if r and abs(abs(n[0]*c[0]+n[1]*c[1])/r-1) < 1e-6:
            radial.append((math.atan2(c[1], c[0]) % (2*math.pi), r))
    # The root gap comprises two separate equal chords
    # meeting on each pitch boundary. Tip chords span tooth_fraction pitches.
    count = len(radial) // 3
    lr = w
    R.eq('catalogue tooth count', b.teeth, count, f"{lr['source']} {lr['page']}")
    cyl = [f['cylinder']['radius'] for f in faces if f.get('cylinder')]
    outer = max(cyl) if cyl else None
    frac = APPEARANCE['tooth_fraction']
    tips = sorted(radial, key=lambda v: v[1])[:b.teeth]
    roots = sorted(radial, key=lambda v: v[1])[b.teeth:]
    tip = sum(r for _, r in tips)/len(tips)/math.cos(math.pi*frac/b.teeth) if tips else None
    root = sum(r for _, r in roots)/len(roots)/math.cos(math.pi*(1-frac)/(2*b.teeth)) if roots else None
    R.num('catalogue total thickness H', b.thickness,
          outer-tip if outer is not None and tip is not None else None, .005, src)
    R.num('catalogue tooth height h', b.tooth_height,
          root-tip if root is not None and tip is not None else None, .005, src)
    angles = sorted(a for a, _ in tips)
    steps = [(angles[(i+1) % len(angles)]-a) % (2*math.pi) for i,a in enumerate(angles)]
    pitch_radius = outer-APPEARANCE['pitch_depth_fraction']*(b.thickness-b.tooth_height) if outer is not None else None
    R.num('catalogue pitch', b.pitch,
          sum(steps)/len(steps)*pitch_radius if steps and pitch_radius is not None else None, .005, src)
    R.num('catalogue pitch circumference', b.length,
          2*math.pi*pitch_radius if pitch_radius is not None else None, .01,
          f"{lr['source']} {lr['page']}", 'derived from published tooth count and pitch')
    R.true('uniform tooth spacing', bool(steps) and all(abs(s-2*math.pi/b.teeth)<1e-6 for s in steps), src)
    return R

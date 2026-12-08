"""Offline geometric contracts; these do not replace native release checks."""
import math
import unittest
from . import profiles as pr


class TangentSections(unittest.TestCase):
    def test_line_arc_line_and_printed_central_diagonal(self):
        for key in pr.ROWS:
            d = pr.section(key)
            for polygon in [pr.outline(d)] + pr.voids(d):
                corners = pr.rounded(polygon)
                for i, (a, mid, b, center) in enumerate(corners):
                    if a == b:
                        continue
                    radius = math.dist(a, center)
                    self.assertAlmostEqual(radius, math.dist(mid, center), places=12)
                    self.assertAlmostEqual(radius, math.dist(b, center), places=12)
                    for point, adjacent in ((a, corners[i-1][2]),
                                            (b, corners[(i+1) % len(corners)][0])):
                        dot = sum((point[j]-center[j])*(point[j]-adjacent[j]) for j in (0, 1))
                        self.assertAlmostEqual(dot, 0, places=12, msg=key)
        d = pr.section('3030')
        corners = pr.rounded(pr.voids(d)[0])
        # Every lobe has an opposing pair of concave shoulder arc midpoints.
        mid = corners[3][1]
        opposite = corners[13][1]
        self.assertAlmostEqual(math.dist(mid, opposite), d['void_diagonal'], places=12)

    def test_printed_slot_and_web_dimensions(self):
        for key in pr.ROWS:
            d=pr.section(key)
            for label,expected,a,b in pr.printed_slot_pairs(d):
                axis=1 if label=='span' else 0
                self.assertAlmostEqual(abs(a[axis]-b[axis]),expected,places=12,msg=(key,label))
            pairs=pr.diagonal_pairs(d)
            self.assertGreaterEqual(len(pairs),4,msg=key)
            self.assertIn(d['web'],[expected for _,expected,_,_ in pairs],msg=key)
            for label,expected,a,b in pairs:
                # Opposing 45-degree planes; tangent displacement drops out.
                distances=[abs((a[0]-b[0])+sign*(a[1]-b[1]))/math.sqrt(2) for sign in (-1,1)]
                self.assertLess(min(abs(value-expected) for value in distances),1e-12,msg=(key,label,distances))

    def test_2040_diagonal_probes_use_adjacent_flat_midpoints(self):
        d = pr.section('2040')
        polygons = [pr.outline(d)] + pr.voids(d)
        flats = []
        for polygon in polygons:
            corners = pr.rounded(polygon)
            flats.extend((c[2], corners[(i+1) % len(corners)][0])
                         for i,c in enumerate(corners))
        for label, expected, a, b in pr.diagonal_pairs(d):
            for q in (a,b):
                hits = [(u,v) for u,v in flats
                        if math.dist(q, tuple((x+y)/2 for x,y in zip(u,v))) < 1e-10]
                self.assertEqual(len(hits), 1, msg=label)
            # The normal foot must land inside the opposing bounded flat;
            # a matching infinite supporting plane alone hid the regression.
            u,v = next((u,v) for u,v in flats if
                       math.dist(b, tuple((x+y)/2 for x,y in zip(u,v))) < 1e-10)
            dx,dy = v[0]-u[0],v[1]-u[1]
            t = ((a[0]-u[0])*dx+(a[1]-u[1])*dy)/(dx*dx+dy*dy)
            self.assertGreater(t, 0, msg=label)
            self.assertLess(t, 1, msg=label)
            distance = abs((a[0]-u[0])*dy-(a[1]-u[1])*dx)/math.hypot(dx,dy)
            self.assertAlmostEqual(distance, expected, places=12, msg=label)

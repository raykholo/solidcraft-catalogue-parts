"""Table-driven inch sections; conversion to millimetres occurs only at command emission.

Outline-by-sides approach adapted from vendors/misumi/hfs/extrusion/src/profiles.py
(outline, side_frame and slot_local). No MISUMI dimensions are used.
"""
import math
from pathlib import Path
from runtime.table import read_csv
DATA = Path(__file__).resolve().parents[1] / 'data'
ROWS = {r['key']: r for r in read_csv(DATA / 'profiles.csv')}
MEASURED = {r['key']: r for r in read_csv(DATA / 'measured.csv')}
INCH = 25.4


def section(key):
    r = ROWS[key]
    d = {k: float(v) for k, v in r.items() if k not in ('source', 'page', 'status') and v}
    d.update({k: float(v) for k, v in MEASURED[key].items() if v and (k.endswith('_r') or k.startswith(('void_', 'groove_', 'slot_')))})
    return d


def grid(extent, module):
    return [(i + .5) * module - extent / 2 for i in range(round(extent / module))]


def outline(d):
    """CCW outline, vertices paired with measured corner radii (inches)."""
    w, h, p = d['w'], d['h'], d['module']
    depth = d['floor_depth']
    m, lip = d['mouth']/2, d['lip']
    # Adjacent 45-degree flanks are separated by the printed normal web.
    floor = p/2 - d['lip']/math.sqrt(2) - depth
    c = d['span']/2
    roof = depth-d['wall_end']
    wall = depth-(c-floor)
    slot = [(-m,0,lip/2),(-m,roof,lip/2),(-c,roof,d['undercut_r']),(-c,wall,d['undercut_r']),
            (-floor,depth,d['floor_r']),(floor,depth,d['floor_r']),
            (c,wall,d['undercut_r']),(c,roof,d['undercut_r']),(m,roof,lip/2),(m,0,lip/2)]
    pts=[]
    for n,t,center,half in [((1,0),(0,1),(w/2,0),h/2),((0,1),(-1,0),(0,h/2),w/2),
                            ((-1,0),(0,-1),(-w/2,0),h/2),((0,-1),(1,0),(0,-h/2),w/2)]:
        pts.append((center[0]-half*t[0],center[1]-half*t[1],d['corner_r']))
        for off in grid(2*half,p):
            pts.extend((center[0]+(off+u)*t[0]-v*n[0],center[1]+(off+u)*t[1]-v*n[1],rad) for u,v,rad in slot)
    return pts


def slot_depth_points(d):
    """Rightmost first slot: midpoints of floor, roof and ungrooved envelope flats."""
    def mid(a, b):
        return tuple((x+y)/2 for x,y in zip(a,b))
    corners = rounded(outline(d))
    floor = mid(corners[5][2], corners[6][0])
    roof = mid(corners[8][2], corners[9][0])
    runs = rounded(outline(d), d)
    envelope = []
    for i,c in enumerate(runs):
        a,b = c[2],runs[(i+1)%len(runs)][0]
        if abs(a[0]-d['w']/2)<1e-10 and abs(b[0]-a[0])<1e-10 and math.dist(a,b)>1e-10:
            envelope.append(mid(a,b))
    return min(envelope, key=lambda p: math.dist(p,roof)), roof, floor


def printed_slot_pairs(d):
    """Actual right-slot faces for the printed span and wall-end dimensions.

    Pick tangent-run midpoints, never the virtual sharp undercut vertices.
    Values are section inches; native release checks certify acceptance.
    """
    corners = rounded(outline(d))
    def midpoint(a, b):
        return tuple((x+y)/2 for x, y in zip(a, b))
    low = midpoint(corners[3][2], corners[4][0])
    high = midpoint(corners[7][2], corners[8][0])
    _, roof, floor = slot_depth_points(d)
    return [('span', d['span'], low, high),
            ('wall_end', d['wall_end'], roof, floor)]


def printed_web_pairs(d):
    """Midpoints of the two planar flanks surrounding each envelope corner."""
    poly=outline(d)
    corners=rounded(poly)
    lengths=[len(grid(d['h'],d['module'])),len(grid(d['w'],d['module']))]*2
    starts=[]; n=0
    for length in lengths:
        starts.append(n); n+=1+10*length
    def mid(i,j):
        return tuple((a+b)/2 for a,b in zip(corners[i][2],corners[j][0]))
    pairs=[]
    for side,length in enumerate(lengths):
        # Last slot's rising flank and next side's first falling flank.
        i=starts[side]+1+10*(length-1)+5
        j=starts[(side+1)%4]+1+3
        pairs.append(('corner diagonal web '+str(side+1),d['lip'],mid(i,i+1),mid(j,j+1)))
    return pairs


def diagonal_pairs(d):
    pairs=printed_web_pairs(d)
    outer=rounded(outline(d))
    def lines(corners):
        for i,c in enumerate(corners):
            a=c[2]; b=corners[(i+1)%len(corners)][0]
            dx,dy=b[0]-a[0],b[1]-a[1]
            if abs(dx)>1e-6 and abs(abs(dx)-abs(dy))<1e-8:
                yield ((a[0]+b[0])/2,(a[1]+b[1])/2), (1 if dx*dy<0 else -1)
    for index,poly in enumerate(voids(d) if d['w']>d['module'] else []):
        flats = list(lines(rounded(poly)))
        for n,(a,sign) in enumerate(flats):
            candidates=[(abs((a[0]-b[0])+sign*(a[1]-b[1]))/math.sqrt(2),b)
                        for b,s in lines(outer) if s==sign]
            distance,b=min(candidates,key=lambda item: math.dist(a,item[1]))
            if d['w'] == 2*d['module'] and d['h'] == 4*d['module']:
                # Separator cavities interrupt the inner flanks on 2040. Use
                # the midpoint of the collinear flat adjacent to the selected
                # envelope flank, rather than the remote flat on its plane.
                a = min((q for q,s in flats if s == sign and
                         abs((q[0]-a[0])+sign*(q[1]-a[1])) < 1e-10),
                        key=lambda q: math.dist(q,b))
            pairs.append((f'cavity {index+1} diagonal web {n+1}',d['web'],a,b))
    return pairs


def voids(d):
    p,w,h = d['module'],d['w'],d['h']
    nx,ny=round(w/p),round(h/p)
    rr=d['void_r']
    out=[]
    if nx==1:
        # Diamond cavities between successive bore blocks, flats tangent to the envelope wall.
        a=w/2-d['lip']; b=(p-d['core'])/2
        if d.get('void_reach'):
            # Measured extremum of a diamond with a rounded 90-degree tip.
            a=d['void_reach']+rr*(math.sqrt(2)-1)
        for i in range(ny-1):
            y=(i+1)*p-h/2
            f,v=d['void_flat_half'],d['void_side_half']
            out.append([(-f,y-b,rr),(f,y-b,rr),(a,y-v,rr),(a,y+v,rr),(f,y+b,rr),(-f,y+b,rr),(-a,y+v,rr),(-a,y-v,rr)])
    else:
        # Four-lobed central cavities between each pair of bore-block rows.
        b=(p-d['core'])/2
        cavity=p/2-d['lip']-d['lip']/math.sqrt(2)
        flank=1.5*p-cavity-d['lip']-d['web']*math.sqrt(2)
        a=flank-d['void_side_half']
        if d.get('void_reach'):
            a=d['void_reach']
            # Reach fixes the tip; the printed web fixes the diagonal flank.
        if d.get('void_diagonal'):
            # Opposing concave arc midpoints, along the 45-degree diagonal.
            b=(d['void_diagonal']-2*rr*(math.sqrt(2)-1))/(2*math.sqrt(2))
        for i in range(0,ny-1,2):
            cy=(i+1)*p-h/2
            poly=[]
            for k in range(4):
                for x,y in [(a,-(flank-a)),(a,flank-a),(flank-b,b),(b,b),(b,flank-b)]:
                    for _ in range(k): x,y=-y,x
                    poly.append((x,y+cy,d.get('void_tip_r',rr) if abs(x)==a or abs(y)==a else rr))
            out.append(poly)
        for i in range(1,ny-1,2):
            cy=(i+1)*p-h/2
            a=p/2-d['lip']; b=(p-d['core'])/2
            if d.get('void_separator_reach'):
                a=d['void_separator_reach']+d['void_separator_r']*(math.sqrt(2)-1)
            for x in grid(w,p):
                f=d.get('void_separator_flat',d['void_flat_half'])
                v=d.get('void_separator_side',d['void_side_half'])
                rr=d.get('void_separator_r',rr)
                out.append([(x-f,cy-b,rr),(x+f,cy-b,rr),(x+a,cy-v,rr),(x+a,cy+v,rr),(x+f,cy+b,rr),(x-f,cy+b,rr),(x-a,cy+v,rr),(x-a,cy-v,rr)])
    return out


def bores(d):
    return [(x,y,d['bore']) for x in grid(d['w'],d['module']) for y in grid(d['h'],d['module'])]


def rounded(poly, d=None):
    """Return tangent line/arc segments for a closed, rounded polygon.

    Tangent distances follow the specified radius; radii are never clipped.
    Envelope grooves are inserted into the resulting straight tangent runs.
    """
    poly=[v for i,v in enumerate(poly) if v[:2] != poly[i-1][:2]]
    corners=[]
    for i,(x,y,r) in enumerate(poly):
        if r == 0:
            corners.append(((x,y),(x,y),(x,y),(x,y)))
            continue
        a=poly[i-1];b=poly[(i+1)%len(poly)]
        la=math.hypot(a[0]-x,a[1]-y);lb=math.hypot(b[0]-x,b[1]-y)
        u=((a[0]-x)/la,(a[1]-y)/la);v=((b[0]-x)/lb,(b[1]-y)/lb)
        angle=math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1])))
        tangent=r/math.tan(angle/2)
        rad=tangent*math.tan(angle/2)
        center=(x+(u[0]+v[0])*tangent/(1+u[0]*v[0]+u[1]*v[1]),y+(u[1]+v[1])*tangent/(1+u[0]*v[0]+u[1]*v[1]))
        start=(x+u[0]*tangent,y+u[1]*tangent);end=(x+v[0]*tangent,y+v[1]*tangent)
        vx,vy=x-center[0],y-center[1];ln=math.hypot(vx,vy)
        mid=(center[0]+rad*vx/ln,center[1]+rad*vy/ln)
        corners.append((start,mid,end,center))
    if d is None:
        return corners
    result=[]
    for i, corner in enumerate(corners):
        previous=corners[i-1][2]; target=corner[0]
        dx,dy=target[0]-previous[0],target[1]-previous[1]
        length=math.hypot(dx,dy)
        if length and (abs(dx)<1e-10 or abs(dy)<1e-10):
            vertical=abs(dx)<1e-10
            envelope=d['w']/2 if vertical else d['h']/2
            coord=target[0] if vertical else target[1]
            if abs(abs(coord)-envelope)<1e-10:
                t=(dx/length,dy/length); inward=(-t[1],t[0]); r=d['groove_r']
                extent=d['h'] if vertical else d['w']
                candidates=[]
                for off in grid(extent,d['module']):
                    for name in ('groove_inner','groove_outer'):
                        for sign in (-1,1):
                            c=off+sign*d[name]
                            center=(coord,c) if vertical else (c,coord)
                            along=sum((center[j]-previous[j])*t[j] for j in (0,1))
                            if r < along < length-r:
                                candidates.append((along,center))
                for _,center in sorted(candidates):
                    a=tuple(center[j]-r*t[j] for j in (0,1))
                    b=tuple(center[j]+r*t[j] for j in (0,1))
                    m=tuple(center[j]+r*inward[j] for j in (0,1))
                    result.append((a,m,b,center))
        result.append(corner)
    return result


def sample(poly, d=None):
    pts=[]
    for a,m,b,c in rounded(poly, d):
        t0=math.atan2(a[1]-c[1],a[0]-c[0]);t1=math.atan2(b[1]-c[1],b[0]-c[0]);dt=(t1-t0+math.pi)%(2*math.pi)-math.pi
        tm=math.atan2(m[1]-c[1],m[0]-c[0])
        if dt and math.cos(tm-(t0+dt/2)) < 0:
            dt=dt-2*math.pi if dt>0 else dt+2*math.pi
        rad=math.dist(a,c)
        pts.extend((c[0]+rad*math.cos(t0+dt*j/32),c[1]+rad*math.sin(t0+dt*j/32)) for j in range(33))
    return pts


def moments(poly):
    a=ix=iy=0
    for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]):
        z=x*v-u*y;a+=z;ix+=(y*y+y*v+v*v)*z;iy+=(x*x+x*u+u*u)*z
    sign=1 if a>0 else -1
    return sign*a/2,sign*ix/12,sign*iy/12


def properties(d):
    a,ix,iy=moments(sample(outline(d), d))
    for v in voids(d):
        va,vx,vy=moments(sample(v));a-=va;ix-=vx;iy-=vy
    for x,y,dia in bores(d):
        r=dia/2;ba=math.pi*r*r;a-=ba;ix-=math.pi*r**4/4+ba*y*y;iy-=math.pi*r**4/4+ba*x*x
    return a,ix,iy

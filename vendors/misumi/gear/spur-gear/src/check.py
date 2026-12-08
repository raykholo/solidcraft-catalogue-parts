"""Measure printed catalogue geometry. Appearance dimensions are never checked."""
import math
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug

def check(s,sc,out):
 r=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}}],out,slug(s.code))
 bodies=r[0]['bodies']; faces=r[1]['faces']; groups=cyl_groups(faces); R=Rows(); d=s.dims; cite=f"{d['source']} {d['page']}"
 R.eq('one closed body',1,sum(b['closed'] for b in bodies),cite)
 R.num('overall axial length',s.height,max(b['bbox']['max'][2] for b in bodies)-min(b['bbox']['min'][2] for b in bodies),.005,cite)
 R.true('nominal shaft bore',round(s.bore/2,3) in groups,cite+' PH8 (nominal only)')
 # Face planes prove both tooth width and hub shoulder, independent of bbox parity.
 zs=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
 R.true('tooth width B',any(abs(z-s.B)<.005 for z in zs),cite)
 if s.shape!='A':
  R.true('hub diameter H',round(float(d['H'])/2,3) in groups,cite)
  R.num('hub length l1',float(d['l1']),s.height-s.B,.005,cite)
 # Radial flank vertices include the printed tip and root radii. Odd tooth
 # counts do not have the tip diameter as their axis-aligned bounding width.
 n=int(d['teeth']); tip=float(d['tip'])/2; pitch=float(d['pitch'])/2
 alpha=math.radians(float(d['pressure'])); rb=pitch*math.cos(alpha)
 t=math.sqrt((tip/rb)**2-1)
 half=math.pi/(2*n)+math.tan(alpha)-alpha-(t-math.atan(t))
 xs=[tip*math.cos(i*2*math.pi/n+sgn*half) for i in range(n) for sgn in (-1,1)]
 outer=float(d['root'])/2
 if s.shape!='A':outer=max(outer,float(d['H'])/2)
 expected=max(max(xs),outer)-min(min(xs),-outer)
 R.num('tip diameter D projected along X from derived involute endpoints',expected,max(b['bbox']['max'][0] for b in bodies)-min(b['bbox']['min'][0] for b in bodies),.01,cite+' derived from D, module, teeth and pressure')
 R.true('root cylindrical faces',round(float(d['root'])/2,3) in groups,cite)
 threads=r[2]['threads']
 R.eq('radial tap count',int(s.tapped),len(threads),cite)
 if s.tapped:R.eq('coarse tap designation','M'+format(float(d['M']),'g'),threads[0]['designation'] if threads else '',cite)
 return R

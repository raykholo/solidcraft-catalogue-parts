"""Measure threaded-end geometry against the cited catalogue row."""
import math
from runtime.check import Rows, run_measure, cyl_groups
from runtime.sc import slug
from .threaded import ROWS, RULES

def check(s, sc, out, *, measure=run_measure):
    row=ROWS[f'{s.family}_{s.D}']; x=s.external; source=f'S32 {row["page"]}'
    r=measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}}, {'command':'model.threads','params':{}},{'command':'component.metadata','params':{'component':s.code}}],out,slug(s.code))
    m=r[0];b=m['bodies'][0];bb=b['bbox'];faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces'];threads=r[2]['threads'];R=Rows()
    R.eq('one closed shaft',1,m['body_count'] if b['closed'] else 0,source)
    R.num('overall length F + L',s.L+s.F,bb['max'][0]-bb['min'][0],.005,source)
    for ax in (1,2):R.num(f'diameter D, axis {ax}',s.D,bb['max'][ax]-bb['min'][ax],.005,source)
    groups=cyl_groups(faces)
    R.true('main shaft cylinder',round(s.D/2,3) in groups,source)
    if s.F > x['g']: R.true('external end cylinder',round(s.P/2,3) in groups,source)
    if x['g']:R.true('undercut MC cylinder',round(x['MC']/2,3) in groups,'S32 p.451/454/455 undercut table')
    planes=[f['centroid'][0] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
    R.true('left end at -F',any(abs(v+s.F)<.005 for v in planes),source)
    if s.P!=s.D:R.true('shoulder at zero',any(abs(v)<.005 for v in planes),source)
    if x['g']:R.true('undercut shoulder at -g',any(abs(v+x['g'])<.005 for v in planes),source)
    expected=[]
    if x['B']:expected.append((f'M{s.P:g}',-s.F,-s.F+x['B'],'external'))
    for t in s.taps:expected.append((f'M{t["M"]:g}',s.L-t['depth'],s.L,'tap'))
    R.eq('thread count',len(expected),len(threads),source)
    for designation,lo,hi,label in expected:
        spans=[]
        for t in threads:
            if t['designation']!=designation:continue
            a=t['axis'][0];v=t['axis_point'][0];spans.append(sorted((v+a*t['start'],v+a*t['end'])))
        R.true(f'{label} {designation} x {lo:g}..{hi:g}',any(abs(a-lo)<.02 and abs(b-hi)<.02 for a,b in spans),source)
    for i,f in enumerate(s.flats):
        ax=1 if f['axis']=='Y' else 2
        half=f['across']/2 if f['kind']=='sc' else f['r']-f['depth']
        selected=[v for v in faces if v.get('plane_normal') and abs(abs(v['plane_normal'][ax])-1)<1e-6 and f['x0']-.005<=v['centroid'][0]<=f['x1']+.005]
        for sign in ((1,-1) if f['kind']=='sc' else (1,)):
            R.true(f'flat {i+1} {sign}: face offset',any(abs(v['centroid'][ax]-sign*half)<.005 for v in selected),source)
        R.true(f'flat {i+1}: start',abs(f['x0'])<.005 or any(abs(v-f['x0'])<.005 for v in planes),source)
        R.true(f'flat {i+1}: end',abs(f['x1']-s.L)<.005 or any(abs(v-f['x1'])<.005 for v in planes),source)
    if x['J']:
        tip=s.D/2-x['J']*math.tan(math.radians(RULES['taper_angle']))
        expected = math.pi * ((s.D/2)**2 * (s.L-x['J']) + x['J']/3 * ((s.D/2)**2+(s.D/2)*tip+tip**2) + (s.P/2)**2*s.F)
        R.num('tapered shaft volume (15 degree frustum)',expected,b['volume_mm3'],max(.01,expected*.0005),source)
        R.true('taper retains positive end radius',tip>0,source)
    R.eq('part metadata',s.code,(r[3].get('metadata') or r[3]).get('part_number'),source)
    R.true('catalogue L range',float(row['lmin'])<=s.L<=float(row['lmax']),source)
    R.true('catalogue thread selection',str(int(s.P)) in row['p_options'].split('|'),source)
    return R

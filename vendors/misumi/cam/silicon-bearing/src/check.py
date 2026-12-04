"""Measure catalogue envelopes, bore, roller width and stud thread for every code."""
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
import math

from .follower import thread_designation

def check(s, sc, out):
    reps=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.threads','params':{}},{'command':'model.faces','params':{'body':s.code+' Roller'}},{'command':'document.metadata','params':{}}],out,slug(s.code))
    bodies=reps[0]['bodies']; roller=next(b for b in bodies if b['name']==s.code+' Roller')
    R=Rows(); src=str(s.source)+' '+str(s.page)
    R.true('All bodies closed',all(b['closed'] for b in bodies),src)
    for i in (1,2): R.num('Roller nominal diameter '+str(i),s.D+2*s.coating,roller['bbox']['max'][i]-roller['bbox']['min'][i],.01,src+' D')
    R.num('Roller width B',s.B,roller['bbox']['max'][0]-roller['bbox']['min'][0],.005,src+' B')
    lo=min(b['bbox']['min'][0] for b in bodies);hi=max(b['bbox']['max'][0] for b in bodies)
    expected=s.B1 if s.kind=='bearing' else s.L if s.kind=='mini' else s.B1+s.L if s.kind=='rod' else (s.B1-s.B)/2+s.L
    R.num('Assembled axial extent',expected,hi-lo,.005,src+' L/B1 drawing datum')
    faces=reps[2]['faces'] if isinstance(reps[2],dict) else reps[2][0]['faces']
    cylinders=cyl_groups(faces)
    measured_b=roller['bbox']['max'][0]-roller['bbox']['min'][0]
    R.num('Assembly width B1 from roller datum',s.B1,2*roller['bbox']['min'][0]+measured_b,.005,src+' B1 and centred roller drawing')
    if s.crown:
        # Fill the measured internal hole virtually. This tests the published
        # exterior crown without asserting an appearance-only internal radius.
        hole=max(cylinders) if cylinders else None
        h=s.B/2; radius=s.crown; c=s.D/2-radius
        integral=2*h*(c*c+radius*radius)-2*h**3/3+2*c*(h*math.sqrt(radius*radius-h*h)+radius*radius*math.asin(h/radius))
        outer_volume=math.pi*integral
        measured_outer=roller['volume_mm3']+math.pi*hole*hole*measured_b if hole is not None else None
        R.num('Published crown R500 exterior volume',outer_volume,measured_outer,max(.001,outer_volume*1e-5),src+' R500, D, B')
    if s.D1 or s.coating:
        interface=s.D1 or s.D
        R.true('Published coating interface diameter',round(interface/2,3) in cylinders,src+' D1 / D')
    if s.kind=='bearing':
        name=s.code+' Inner ring (appearance, approximate)' if s.B1>s.B else s.code+' Core' if s.D1 else s.code+' Roller'
        bore_rep=run_measure(sc,[{'command':'model.faces','params':{'body':name}}],out,slug(s.code)+'.bore')[0]
        bore_faces=bore_rep['faces'] if isinstance(bore_rep,dict) else bore_rep[0]['faces']
        R.true('Published bearing bore d',round(s.d/2,3) in cyl_groups(bore_faces),src+' d')
    if s.coating:
        core=next(b for b in bodies if b['name']==s.code+' Core')
        core_d=core['bbox']['max'][1]-core['bbox']['min'][1]
        od=roller['bbox']['max'][1]-roller['bbox']['min'][1]
        R.num('Coating radial thickness',s.coating,(od-core_d)/2,.005,src+' 4 mm coating callout')
    threads=reps[1]['threads']
    if s.M:
        designation=thread_designation(s.M,s.pitch)
        R.true('Cited stud thread '+designation,any(t['designation']==designation for t in threads),src+' M')
    else:
        R.eq('No stud threads',0,len(threads),src)
    if s.kind!='bearing':
        stud_rep=run_measure(sc,[{'command':'model.faces','params':{'body':s.code+' Stud'}}],out,slug(s.code)+'.stud')[0]
        stud_faces=stud_rep['faces'] if isinstance(stud_rep,dict) else stud_rep[0]['faces']
        R.true('Published shank diameter d',round(s.d/2,3) in cyl_groups(stud_faces),src+' d')
        if s.M:
            R.true('Published thread cylinder nominal diameter',round(s.M/2,3) in cyl_groups(stud_faces),src+' M')
            selected=[v for v in threads if v['designation']==designation]
            R.eq('One cosmetic stud thread',1,len(selected),src+' M')
            if selected:
                thread=selected[0]
                length=abs(thread['end']-thread['start']) if 'start' in thread and 'end' in thread else thread.get('length')
                R.num('Published threaded length',s.thread_length,length,.005,src+' thread length')
        h=s.H or s.row.get('G')
        if h and s.drive=='hex':
            flats=[]
            for face in stud_faces:
                normal=face.get('plane_normal'); point=face.get('centroid')
                if normal and point and abs(normal[0])<1e-6:
                    offset=abs(normal[1]*point[1]+normal[2]*point[2])
                    if abs(offset-h/2)<.005: flats.append(offset)
            R.at_least('Six socket flats at published H/G',6,len(flats),src+' H/G')
    if s.kind=='bearing' and s.B1>s.B:
        inner=next(b for b in bodies if b['name']==s.code+' Inner ring (appearance, approximate)')
        R.num('Published assembly width B1',s.B1,inner['bbox']['max'][0]-inner['bbox']['min'][0],.005,src+' B1')
        diameter=s.row.get('a') or s.row.get('dr')
        if diameter:
            R.num('Published inner ring interface a/dr',diameter,inner['bbox']['max'][1]-inner['bbox']['min'][1],.005,src+' a/dr')
    R.eq('Part number',s.code,find_key(reps[3],'part_number'),src)
    return R

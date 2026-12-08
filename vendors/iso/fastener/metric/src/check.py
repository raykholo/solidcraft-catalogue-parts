"""Measure catalogue dimensions independently from the construction commands."""
from runtime.check import Rows,run_measure,find_key
from runtime.sc import slug
from runtime.metric_thread import COARSE_PITCH

def check(b,sc,out):
 res=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':b.code}},{'command':'model.threads','params':{}}],out,slug(b.code))
 m=res[0];body=m['bodies'][0];bb=body['bbox'];r=b.row;cite=r['source']+' '+r['page'];R=Rows()
 R.eq('one body',1,m['body_count'],cite);R.true('closed solid',body['closed'],cite)
 R.num('overall length',b.end,bb['max'][0]-bb['min'][0],.005,cite)
 fs=res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
 planes=[f for f in fs if f.get('plane_normal')];cylinders=[f['cylinder'] for f in fs if f.get('cylinder')]
 axial=[f['centroid'][0] for f in planes if abs(abs(f['plane_normal'][0])-1)<1e-6]
 if b.family in ('4032','7089'):R.num('thickness m or h',float(r['H']),bb['max'][0]-bb['min'][0],.005,cite)
 else:
  base=b.L-float(r['H']) if b.family=='10642' else b.L
  R.true('head height k bearing datum',any(abs(x-base)<.005 for x in axial) if b.family!='10642' else any(abs(c['radius']-b.d/2)<.005 for c in cylinders),cite)
  R.num('head height k',float(r['H']),bb['max'][0]-base,.005,cite)
 if b.family not in ('4017','4032'):
  R.num('head diameter dk or washer d2',float(r['A']),bb['max'][1]-bb['min'][1],.005,cite)
  if b.family=='7089':R.true('washer d1',any(abs(2*c['radius']-float(r['d1']))<.005 for c in cylinders),cite)
 if b.family!='7089':
  sides=[f for f in planes if abs(f['plane_normal'][0])<1e-6]
  offsets=[abs(sum(a*z for a,z in zip(f['plane_normal'][1:],f['centroid'][1:]))) for f in sides]
  R.true('socket or exterior hexagon across flats s',sum(abs(x-float(r['S'])/2)<.005 for x in offsets)>=6,cite)
  ts=res[2].get('threads',[]) if isinstance(res[2],dict) else res[2]
  if b.d in COARSE_PITCH: R.true('one metric cosmetic thread',len(ts)==1 and find_key(ts[0],'designation') in (f'M{b.d:g}', f"M{b.d:g}x{COARSE_PITCH[b.d]:g}"),cite)
  else: R.true('no cosmetic thread (no ISO 261 coarse pitch)',len(ts)==0,cite)
  if ts and b.family!='7380':R.num('thread length b clipped at head',b.tl,float(ts[0]['end'])-float(ts[0]['start']),.005,cite)
 return R

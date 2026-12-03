"""Measure each table-backed frame and pulley envelope independently."""
from runtime.check import Rows,run_measure
from runtime.sc import slug
def check(s,sc,out):
    m=run_measure(sc,[{'command':'inspect.measure','params':{}}],out,slug(s.code))[0]
    r=Rows(); bodies=m['bodies']; tracks=1 if s.d['single']==1 else 2
    # Appearance bodies are deliberately excluded from dimensional assertions.
    frames=[b for b in bodies if b.get('name','').startswith('Frame ') and '(appearance' not in b.get('name','')]
    pulleys=[b for b in bodies if b.get('name','').startswith('Pulley ') and '(appearance' not in b.get('name','')]
    r.eq('Frame count',tracks,len(frames),'S1')
    for b in frames:
        bb=b['bbox']; ext=[bb['max'][i]-bb['min'][i] for i in range(3)]
        for label,want,got in zip(('length','width','height'),(s.L,s.d['width'],s.d['height']),ext): r.num(label,want,got,0.005,'S1 '+s.d['page'])
    r.eq('Pulley count',tracks*2,len(pulleys),'S1')
    for b in pulleys:
        bb=b['bbox']; r.num('Pulley outside diameter',s.d['pulley'],bb['max'][2]-bb['min'][2],0.005,'S1 '+s.d['page'])
    if tracks==2 and len(frames)==2:
        centers=sorted((b['bbox']['min'][1]+b['bbox']['max'][1])/2 for b in frames)
        r.num('Track center spacing',s.B,centers[1]-centers[0],0.005,'S2')
    return r

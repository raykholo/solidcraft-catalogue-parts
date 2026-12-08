"""Measure catalogue envelopes and every mounting and positioning hole."""
from runtime.check import Rows,run_measure
from runtime.sc import slug

def check(s,sc,out):
    names=["Body","Slider"]
    cmds=[{"command":"inspect.measure","params":{}}]+[{"command":"model.faces","params":{"body":n}} for n in names]
    r=run_measure(sc,cmds,out,slug(s.code)); R=Rows(); d=s.d
    bodies=r[0]["bodies"]
    for name,dims in (("Body",[d['L'],d['W']]),("Slider",[d['table_l'],d['table_w']])):
        b=next(b for b in bodies if b.get('name',b.get('body'))==name)
        if name=='Slider':
            R.num('Slider top height',d['H'],b['bbox']['max'][2],0.005,'S1 drawing')
            R.num('Slider origin',d['origin'],(b['bbox']['max'][0]+b['bbox']['min'][0])/2,0.005,'S1 drawing')
        for i,want in enumerate(dims): R.num(name+" extent "+str(i),want,b['bbox']['max'][i]-b['bbox']['min'][i],0.005,"S1 drawing")
    for idx,name in enumerate(names):
        f=r[idx+1]; f=f['faces'] if isinstance(f,dict) else f[0]['faces']
        def cylinders(diam):
            return {(round(c['origin'][0],3),round(c['origin'][1],3)) for x in f if (c:=x.get('cylinder')) and abs(c['radius']-diam/2)<0.0005 and abs(abs(c['axis'][2])-1)<0.00001}
        if name=='Body':
            want={(round(d['head']+i*d['pitch'],3),round(sign*d['base_pitch']/2,3)) for i in range(int(d['N']/2)-1) for sign in (-1,1)}
            want |= {(round(d['head']+d['M']*d['pitch']+d['A'],3),round(sign*d['base_pitch']/2,3)) for sign in (-1,1)}
            R.eq('Base mounting hole positions and count',sorted(want),sorted({p for p in cylinders(d['base_d']) if abs(p[1])>0.001}),"S1 drawing N and pitch")
            want={(round(d['head']+i*100,3),0) for i in range(2)}
            R.eq('Base dowels',sorted(want),sorted({p for p in cylinders(d['base_dowel']) if abs(p[1])<0.001}),"S1 drawing")
        else:
            table={(round(d['origin']+d['tx'+str(i)],3),round(sign*d['table_pitch']/2,3)) for i in range(int(d['table_count']/2)) for sign in (-1,1)}
            dowels={(round(d['origin'],3),round(sign*d['table_pitch']/2,3)) for sign in (-1,1)}
            if d['table_d']==d['dowel']:
                # Equal bores are indistinguishable by diameter. Check the entire
                # union so missing, displaced and extra holes still fail.
                R.eq('Table mounting holes and slider dowels',sorted(table | dowels),sorted(cylinders(d['table_d'])),"S1 drawing")
            else:
                R.eq('Table mounting hole positions and count',sorted(table),sorted(cylinders(d['table_d'])),"S1 drawing")
                R.eq('Slider dowels',sorted(dowels),sorted(cylinders(d['dowel'])),"S1 drawing")
    return R

from runtime.parametric.body_names import measure_with_names
_raw_measure = run_measure
def run_measure(sc, commands, out, tag):
    return measure_with_names(_raw_measure, sc, commands, out, tag)

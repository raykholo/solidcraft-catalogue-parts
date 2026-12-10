"""Build catalogue configurations from the reference geometry command builder."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
import screw
from runtime.parametric import kit as pk
PKG=HERE/'adjusting-stopper-screw'

def build(package_only=False):
    rows=list(screw.ROWS.items())
    pk.write_csv(PKG/'tables/sizes.csv',['key']+list(rows[0][1]),[[k]+list(d.values()) for k,d in rows])
    text=['format = "solidcraft-generator/2"','id = "adjusting-stopper-screw"','name = "Adjusting stopper screw"','license = "CC0-1.0"','model = "adjusting-stopper-screw.sc"','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','[[template]]',"pattern = '{raw}'"]
    for key,d in rows:
        text += [f'[rows."{key}"]','source = "S1, sources.toml"','page = "12-066"','status = "needs_review"']
    (PKG/'generator.toml').write_text('\n'.join(text)+'\n')
    if package_only: return
    first=rows[0][1]; cols=['M','L','B','T','socket']
    cmds=[{'command':'parameters.add','params':{'name':k,'expression':str(first[k]),'unit':'mm'}} for k in cols]
    cmds+=screw.geometry(dict(first,**{k:k for k in cols}))
    features=[]
    for s in screw.SIZES:
        for pitch in (s['fine'],s['coarse']):
            for body,r,z,length in [('Screw',first['M']/2,first['L']/2,'L'),('Lock nut',first['M']*.85/2,first['T']/2,'T')]:
                name=f"{body} M{s['M']}x{pitch:g}"
                features.append(name)
                cmds.append({'command':'solid.thread','params':{'face':[r,0,z],'designation':f"M{s['M']}x{pitch:g}",'extent':'length','length':length,'name':name}})
    cfg=[]
    for key,d in rows:
        values={'param:'+k:str(d[k])+' mm' for k in cols}
        for f in features: values['suppress:'+f]=not f.endswith(f"M{d['M']}x{d['pitch']:g}")
        cfg.append((key,values))
    pk.build_model(PKG,'adjusting-stopper-screw.sc',cmds,cols,features,cfg,lambda ids:[],rows[0][0])
if __name__=='__main__': build('--package-only' in sys.argv)

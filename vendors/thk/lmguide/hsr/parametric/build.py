"""Build one feature model per printed block topology, with free rail length/count.

Packages are written beneath PKG, which callers may override. No geometry runs
with --package-only. Envelope construction follows ../src/build.py.
"""
from pathlib import Path
import importlib
import json
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric import kit
cat=importlib.import_module('vendors.thk.lmguide.hsr.src.catalogue')
PKG=ROOT/'.lane/thk-hsr-packages'

def package(model,b,r):
    options={sym:row for (m,sym),row in cat.OPTIONS.items() if m==model}
    symbols="|".join(options)
    p=PKG/model.lower();p.mkdir(parents=True,exist_ok=True)
    text='''format = "solidcraft-generator/2"
id = "'''+model.lower()+'''"
name = "THK HSR catalogue envelope"
license = "CC0-1.0"
model = "hsr.sc"
[parameters]
length = { type = "decimal", min = 0, max = 3090, unit = "mm" }
blocks = { type = "int", min = 1, max = 99 }
raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }
[[template]]
pattern = "'''+model+'''{n: int 0..9999}{seal: '''+symbols+'''}[{pre: C0|C1}]+{length: int 0..99999}L[{prec: UP|SP|H|P}][-{rails: II|III|IIII}]"
[[template]]
pattern = "{raw}"
'''
    if not options:
        start=text.index('[[template]]')
        end=text.index('[[template]]',start+1)
        text=text[:start]+text[end:]
        text+='\n[rows.refusal]\nsource = "S1: THK General Catalog, LM Guide, English"\npage = "A1-192"\nstatus = "not_modelled"\n'
    for sym,row in options.items():
        text+=f'\n[rows.{sym}]\nsource = "{row["source"]}: THK General Catalog, LM Guide options, English"\npage = "{row["page"]}"\nstatus = "needs_review"\n'
    (p/'generator.toml').write_text(text)
    lengths={sym:float(row['L']) for sym,row in options.items()}
    (p/'generator.rhai').write_text('''fn resolve(f) {
    if "raw" in f { return refuse("invalid", "Expected printed THK assembly code for this block topology"); }
    let lengths = '''+json.dumps(lengths).replace('{','#{',1)+''';
    if !(f.seal in lengths) { return refuse("invalid", "Option has no printed length for this model"); }
    let block_length = lengths[f.seal];
    if f.n < 1 || f.n > 99 { return refuse("invalid", "Block count must be 1 to 99"); }
    if f.length > '''+str(r['maximum'])+''' { return refuse("invalid", "Rail exceeds printed maximum length"); }
    if f.length < '''+str(2*r['G'])+''' { return refuse("invalid", "Rail shorter than two standard end distances"); }
    if f.n.to_float() * block_length > f.length { return refuse("invalid", "Blocks do not fit on rail"); }
    #{configuration: f.seal, parameters: #{length:f.length, blocks:f.n}}
}
fn fields(row, p) { #{n:p.blocks, length:p.length, seal:row} }
''')
    return p

def commands(b,r):
    c=[]
    def add(cmd,**p):c.append(dict(command=cmd,params=p))
    for name,e,u in [('length',str(2*r['G']+10*r['F']),'mm'),('blocks','1',''),('holes',f"floor((length - {2*r['G']} mm) / {r['F']} mm) + 1",''),('end',f"(length - (holes - 1) * {r['F']} mm) / 2",'mm'),('cx','length / (2 * blocks)','mm'),('block_length',str(b['L']),'mm')]:add('parameters.add',name=name,expression=e,unit=u)
    add('component.create',name='HSR')
    add('solid.box',length='length',width=r['W1'],height=r['M1'],corner=[0,-r['W1']/2,0],operation='new',body_name='Rail',name='Rail')
    add('sketch.create',plane={'origin':[0,0,r['M1']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Rail holes')
    add('sketch.point',point=['end',0]);add('sketch.finish')
    add('solid.hole',sketch='Rail holes',diameter=r['d1'],type='counterbore',cb_diameter=r['d2'],cb_depth=r['h'],targets=['Rail'],name='Rail hole')
    add('solid.pattern.rectangular',features=['Rail hole'],dir1=[1,0,0],count1='max(holes, 2)',spacing1=r['F'],name='Rail holes pattern')
    bottom=b['M']-b['K'];nm='Block 1'
    add('solid.box',length='block_length',width=b['W'],height=b['K'],corner=['cx - block_length / 2',-b['W']/2,bottom],operation='new',body_name=nm,name=nm)
    add('solid.box',length='block_length + 2 mm',width=r['W1'],height=r['M1']-bottom,corner=['cx - block_length / 2 + 1 mm',-r['W1']/2,bottom],operation='cut',targets=[nm],name='Block channel (appearance, approximate)')
    side=b['type']=='YR'
    plane={'origin':[0,-b['W']/2,0],'x_dir':[1,0,0],'y_dir':[0,0,1]} if side else {'origin':[0,0,b['M']],'x_dir':[1,0,0],'y_dir':[0,1,0]}
    add('sketch.create',plane=plane,name='Block holes')
    xs=[-b['C']/2,b['C']/2]
    if b['type'] in ['CA','HA','CB','HB']:xs.insert(1,0)
    ys=[b['M']-b['B1']-b['B'],b['M']-b['B1']] if side else [-b['B']/2,b['B']/2]
    for x in xs:
        for y in ys:add('sketch.point',point=[f'cx + ({x} mm)',y])
    add('sketch.finish')
    hp={'diameter':b['hole_d']} if b['hole_d'] else {'thread':b['S'],'depth':b['depth']}
    add('solid.hole',sketch='Block holes',targets=[nm],name='Block mounting holes',**hp)
    add('solid.pattern.rectangular',features=[nm,'Block channel (appearance, approximate)','Block mounting holes'],dir1=[1,0,0],count1='max(blocks, 2)',spacing1='length / blocks',name='Blocks pattern')
    return c

def build(package_only=False):
    for model,b in cat.BLOCKS.items():
        r=cat.RAILS[str(b['size'])];p=package(model,b,r)
        if package_only:continue
        vals={'param:length':str(2*r['G']+10*r['F']),'param:blocks':'1','suppress:Blocks pattern':True,'suppress:Rail holes pattern':False}
        def rules(ids):
            out=[]
            for parameter, feature in [('blocks','Blocks pattern'),('holes','Rail holes pattern')]:
                for op,on in [('eq',True),('gt',False)]:
                    out.append({'id':feature.replace(' ','-')+'-'+op,'name':feature+' '+op,
                        'condition':{'type':'parameter','parameter':parameter,'operator':op,'expression':'1'},
                        'effect':{'type':'drive_suppression','feature':ids[feature],'value':on}})
            return out
        configurations=[]
        for (m,sym),row in cat.OPTIONS.items():
            if m==model:configurations.append((sym,dict(vals,**{'param:block_length':str(row['L'])})))
        kit.build_model(p,'hsr.sc',commands(b,r),['length','blocks','block_length'],['Blocks pattern','Rail holes pattern'],configurations,rules,'UU')
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--package-only',action='store_true')
    ap.add_argument('--tables-only',action='store_true')
    ap.add_argument('--out',type=Path)
    a=ap.parse_args()
    if a.out:PKG=a.out
    build(a.package_only or a.tables_only)
    # Broad prefix package routes malformed or unlisted model numbers to a refusal.
    b=next(iter(cat.BLOCKS.values()));r=cat.RAILS[str(b['size'])]
    package('HSR',b,r)


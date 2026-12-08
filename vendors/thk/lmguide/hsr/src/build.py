"""Envelope construction adapted from vendors/hiwin/hg/guideway/src/build.py.
THK-specific table keys, side mounting and six-hole layouts; no HIWIN dimensions.
"""
from .catalogue import parse
from runtime.appearance import APPX

def parse_build(code, appearance=True):
    s=parse(code)
    return s,commands(s,appearance)
def description(s):
    return 'THK HSR catalogue envelopes. Seal '+s.seal+'; clearance '+(s.preload or 'normal')+'; accuracy '+(s.precision or 'normal')+'. Not made or endorsed by THK. APPEARANCE (approximate, not a catalogue dimension): envelope channel and undimensioned exterior profile; no balls, end plates, nipple or recirculation modelled.'
def block_centres(s):
    step=s.rail_length/s.n_blocks
    return [(i+.5)*step for i in range(s.n_blocks)]
def commands(s, appearance=True):
    cmds=[]
    def add(c,**p):cmds.append(dict(command=c,params=p))
    r,b=s.rail,s.block
    add('component.create',name=s.code)
    add('solid.box',length=s.rail_length,width=r['W1'],height=r['M1'],corner=[0,-r['W1']/2,0],operation='new',body_name='Rail',name='Rail')
    add('sketch.create',plane={'origin':[0,0,r['M1']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Rail holes')
    for i in range(s.holes):add('sketch.point',point=[s.end_distance+i*r['F'],0])
    add('sketch.finish')
    add('solid.hole',sketch='Rail holes',diameter=r['d1'],type='counterbore',cb_diameter=r['d2'],cb_depth=r['h'],targets=['Rail'],name='Rail mounting holes')
    for i,cx in enumerate(block_centres(s)):
        nm=f'Block {i+1}';bottom=b['M']-b['K']
        add('solid.box',length=b['L'],width=b['W'],height=b['M']-bottom,corner=[cx-b['L']/2,-b['W']/2,bottom],operation='new',body_name=nm,name=nm)
        add('solid.box',length=b['L']+2,width=r['W1'],height=r['M1']-bottom,corner=[cx-b['L']/2-1,-r['W1']/2,bottom],operation='cut',targets=[nm],name=f'{nm} rail channel {APPX}')
        side=b['type']=='YR'
        plane={'origin':[0,-b['W']/2,0],'x_dir':[1,0,0],'y_dir':[0,0,1]} if side else {'origin':[0,0,b['M']],'x_dir':[1,0,0],'y_dir':[0,1,0]}
        add('sketch.create',plane=plane,name=nm+' holes')
        xs=[-b['C']/2,b['C']/2]
        if b['type'] in ['CA','HA','CB','HB']:xs.insert(1,0)
        ys=[b['M']-b['B1']-b['B'],b['M']-b['B1']] if side else [-b['B']/2,b['B']/2]
        for x in xs:
            for y in ys:add('sketch.point',point=[cx+x,y])
        add('sketch.finish')
        if b['hole_d']:add('solid.hole',sketch=nm+' holes',diameter=b['hole_d'],targets=[nm],name=nm+' mounting holes')
        else:add('solid.hole',sketch=nm+' holes',thread=b['S'],depth=b['depth'],targets=[nm],name=nm+' mounting threads')
    add('component.metadata.set',component=s.code,part_number=s.code,description=description(s),material=s.material)
    add('document.metadata.set',values={'part_number':s.code,'description':description(s)})
    return cmds

"""AG's own crossed-rail model. Catalogue envelopes, with nominal holes; no vendor CAD."""
from . import catalogue as cat

DESCRIPTION = ('HIWIN AG angle linear guideway matched set. Two perpendicular rails and one crossing block, '
               'catalogue envelopes and mounting holes. Ball grooves, block outline, seals, caps, grease fittings, '
               'preload and accuracy effects are not modelled (appearance, approximate).')

def description(s):
    return DESCRIPTION

def parse_build(code, appearance=True):
    s = cat.parse(code)
    return s, commands(s, appearance)

def commands(s, appearance=True, symbolic=False):
    """Use the same topology for Python numbers and parametric expressions.

    Geometry contains no dimension constants: every length comes from the cited tables.
    The block is an envelope rather than an inferred unlabelled casting outline.
    """
    b = s.block
    t = cat.TAPPED[s.model[2:4]]
    r = cat.RAILS[s.model[2:4]]
    def v(k): return k if symbolic else b[k]
    H,H1,L1,WR,HR = [v(k) for k in ('H','H1','L1','WR','HR')]
    half=lambda x: f'({x})/2' if symbolic else x/2
    neg=lambda x: f'-({x})' if symbolic else -x
    sub=lambda a,b: f'({a})-({b})' if symbolic else a-b
    cmds=[]
    def add(c,**p): cmds.append(dict(command=c,params=p))
    if not symbolic: add('component.create',name=s.code)
    for axis,length,mount in [('X',s.x_length,s.x_mount),('Y',s.y_length,s.y_mount)]:
        ln = 'x_length' if axis=='X' else 'y_length'
        ln = ln if symbolic else length
        top = axis=='Y'
        z = sub(H,HR) if top else 0
        name='Rail '+axis
        add('solid.box',length=WR if top else ln,width=ln if top else WR,height=HR,
            corner=[neg(half(WR if top else ln)),neg(half(ln if top else WR)),z],
            operation='new',body_name=name,name=name)
        # R mounts from the exposed rail face; Y's exposed face is above the block.
        # For T reverse the drill direction and start from the opposite rail face.
        face_top = (mount=='R') == (not top)
        plane_z = sub(H,HR) if top else HR
        if face_top: plane_z = H if top else HR
        else: plane_z = sub(H,HR) if top else 0
        nm=name+' hole'
        add('sketch.create',plane=dict(origin=[0,0,plane_z],x_dir=[1,0,0],y_dir=[0,1 if face_top else -1,0]),name=nm)
        es='Es' if symbolic else r['Es']
        first=sub(es,half(ln))
        add('sketch.point',point=[0,first if face_top else neg(first)] if top else [first,0])
        add('sketch.finish')
        if mount=='R':
            add('solid.hole',sketch=nm,diameter=v('d'),type='counterbore',cb_diameter=v('D'),cb_depth=v('h'),targets=[name],name=nm+' 1')
        else:
            add('solid.hole',sketch=nm,thread=t['S'],depth='hT' if symbolic else t['hT'],targets=[name],name=nm+' 1')
        count=f'floor(({ln}-2*Es)/P)+1' if symbolic else round((length-2*r['Es'])/r['P'])+1
        add('solid.pattern.rectangular',features=[nm+' 1'],dir1=[0,1,0] if top else [1,0,0],count1=count,
            spacing1='P' if symbolic else r['P'],name=name+' holes')
    add('solid.box',length=L1,width=L1,height=sub(sub(H,H1),H1),corner=[neg(half(L1)),neg(half(L1)),H1],operation='new',body_name='Block',name='Block')
    for axis in ('X','Y'):
        top=axis=='Y'
        # Channel cutters terminate at the envelope, avoiding a made-up groove profile.
        add('solid.box',length=WR if top else L1,width=L1 if top else WR,height=sub(HR,H1),
            corner=[neg(half(WR if top else L1)),neg(half(L1 if top else WR)),sub(H,HR) if top else H1],
            operation='cut',targets=['Block'],name='Block '+axis+' channel')
    # p.210: two/five tapped points per exposed side; the other side is rotated 90 degrees and inverted.
    for axis in ('X','Y'):
        nm='Block '+axis+' mounting'
        if axis=='X':
            plane=dict(origin=[0,neg(half(L1)),0],x_dir=[1,0,0],y_dir=[0,0,1])
        else:
            plane=dict(origin=[half(L1),0,H],x_dir=[0,-1,0],y_dir=[0,0,-1])
        add('sketch.create',plane=plane,name=nm)
        for sign in (-1,1):
            add('sketch.point',point=[neg(half(v('B'))) if sign<0 else half(v('B')),v('C4')])
        add('sketch.finish')
        add('solid.hole',sketch=nm,thread=b['M'],depth=v('l'),targets=['Block'],name=nm+' threads')
        if s.model.endswith('H'):
            nm += ' inner'
            add('sketch.create',plane=plane,name=nm)
            add('sketch.point',point=[0,v('C4')])
            for sign in (-1,1):
                add('sketch.point',point=[neg(half(v('C'))) if sign<0 else half(v('C')),v('C1')])
            add('sketch.finish')
            add('solid.hole',sketch=nm,thread=b['M'],depth=v('l'),targets=['Block'],name=nm+' threads')
    if not symbolic:
        add('component.metadata.set',component=s.code,part_number=s.code,description=DESCRIPTION,material='Steel')
        add('document.metadata.set',values=dict(part_number=s.code,description=DESCRIPTION))
    return cmds

"""Turned catalogue groove cuts shared by the round-belt pulley families."""
def groove(add,e,body,center,trap,name):
    add('sketch.create',plane='XZ',name=name+' profile')
    if trap:
        pts=[['D1/2',f'{center}-W/2-(D1-D2)/2*slope'],['D1/2',f'{center}+W/2+(D1-D2)/2*slope'],['D2/2',f'{center}+W/2'],['D2/2',f'{center}-W/2']]
        add('sketch.line',points=[[e(x) for x in p] for p in pts],closed=True)
    else:
        add('sketch.circle.center',center=[e('D2/2+R'),e(center)],diameter=e('2*R'))
    add('sketch.finish');add('solid.revolve',axis='z',operation='cut',targets=[body],name=name)
    if not trap:
        # Circle tangencies at radial offset -R/2; 60 degree included flank angle.
        add('sketch.create',plane='XZ',name=name+' tangent profile')
        pts=[['D2/2+R/2',f'{center}-R*root3/2'],['D1/2',f'{center}-R*root3/2-(D1/2-D2/2-R/2)/root3'],['D1/2',f'{center}+R*root3/2+(D1/2-D2/2-R/2)/root3'],['D2/2+R/2',f'{center}+R*root3/2']]
        add('sketch.line',points=[[e(x) for x in p] for p in pts],closed=True)
        add('sketch.finish');add('solid.revolve',axis='z',operation='cut',targets=[body],name=name+' tangents')

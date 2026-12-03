"""One ordered feature plan, interpreted numerically or stored as parametric expressions.

Switches suppress optional features. Construction overruns are appearance only.
The ordering-code resolvers are independent of this geometry plan.
"""
from runtime.expr import Ctx, evaluate

def plan():
    """(switch, command, params); ${...} cells are millimetre expressions."""
    c=[]
    def add(switch,command,**params): c.append((switch,command,params))
    add('', 'solid.cylinder', diameter='${main_d}',height='${main_l}',base=['${main_x}',0,0],axis='X',operation='new',body_name='Part',name='Screw or nut barrel')
    for n in ('left_inner','left_outer','right_inner','right_outer'):
        add(n,'solid.cylinder',diameter='${'+n+'_d}',height='${'+n+'_l}',base=['${'+n+'_x}',0,0],axis='X',operation='join',targets=['Part'],name=n)
    add('collar','solid.cylinder',diameter='${collar_d}',height='${collar_l}',base=['${main_x+main_l}',0,0],axis='X',operation='join',targets=['Part'],name='Support shoulder collar')
    add('flange','solid.cylinder',diameter='${flange_d}',height='${flange_t}',base=[0,0,0],axis='X',operation='join',targets=['Part'],name='Round flange')
    add('square','sketch.create',plane={'origin':[0,0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name='Square flange profile')
    # W1 is the side spacing of a square rotated 45 degrees. Its corners are
    # clipped by the published D1 circle, rather than inventing a corner radius.
    q='(square_side/sqrt(2))'
    a=f'(({q}+sqrt(flange_d*flange_d/2-{q}*{q}))/2)'
    b=f'({q}-{a})'
    def e(x): return '${'+x+'}'
    points=[(a,b),(b,a),('-'+b,a),('-'+a,b),('-'+a,'-'+b),('-'+b,'-'+a),(b,'-'+a),(a,'-'+b)]
    through=[(0,'flange_d/2'),('-flange_d/2',0),(0,'-flange_d/2'),('flange_d/2',0)]
    for i in range(4):
        p0,p1=points[2*i],points[2*i+1]
        p2=points[(2*i+2)%8]
        add('square','sketch.line',points=[[e(x) for x in p0],[e(x) for x in p1]])
        add('square','sketch.arc.three_point',start=[e(x) for x in p1],through=[e(x) if isinstance(x,str) else x for x in through[i]],end=[e(x) for x in p2])
    add('square','sketch.finish')
    add('square','solid.extrude',distance='${flange_t}',operation='join',targets=['Part'],name='Square flange')
    for i,lo in enumerate(('flat_w/2','-flat_w/2-flange_d')):
        add('flat','solid.box',length='${flange_t}',width='${flange_d}',height='${2*flange_d}',corner=[0,'${'+lo+'}','${-flange_d}'],operation='cut',targets=['Part'],name=f'Flange flat {i+1}')
    add('bore','solid.cylinder',diameter='${bore_d}',height='${L}',base=[0,0,0],axis='X',operation='cut',targets=['Part'],name='Thread bore (appearance, approximate)')
    for i in range(4):
        add(f'h{i}','solid.cylinder',diameter='${hole_d}',height='${flange_t}',base=[0,'${h'+str(i)+'_y}','${h'+str(i)+'_z}'],axis='X',operation='cut',targets=['Part'],name=f'Mounting hole {i+1}')
    # Rounded keyway: a rectangle and two tangent semicircular ends cut downward
    # from the +Z surface. J=0 opens the last end instead of rounding it.
    add('key','solid.box',length='${key_c-key_w/2-key_round*key_w/2}',width='${key_w}',height='${main_d+clearance}',corner=['${key_x+key_w/2}','${-key_w/2}','${key_z}'],operation='cut',targets=['Part'],name='Keyway straight')
    add('key','solid.cylinder',diameter='${key_w}',height='${main_d+clearance}',base=['${key_x+key_w/2}',0,'${key_z}'],axis='Z',operation='cut',targets=['Part'],name='Keyway inner end')
    add('key_round','solid.cylinder',diameter='${key_w}',height='${main_d+clearance}',base=['${key_x+key_c-key_w/2}',0,'${key_z}'],axis='Z',operation='cut',targets=['Part'],name='Keyway outer end')
    add('groove','sketch.create',plane={'origin':['${groove_x}',0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name='Retaining groove profile')
    add('groove','sketch.circle.center',center=[0,0],diameter='${left_inner_d+2*clearance}')
    add('groove','sketch.circle.center',center=[0,0],diameter='${groove_d}')
    add('groove','sketch.finish')
    add('groove','solid.extrude',distance='${groove_w}',operation='cut',targets=['Part'],name='Retaining ring groove')
    return c

def transform(v, expression):
    if isinstance(v,str) and v.startswith('${') and v.endswith('}'):
        return expression(v[2:-1])
    if isinstance(v,list): return [transform(x,expression) for x in v]
    if isinstance(v,dict): return {k:transform(x,expression) for k,x in v.items()}
    return v

def numeric(p,code,description,material):
    ctx=Ctx(p)
    c=[{'command':'component.create','params':{'name':code}}]
    def rename(v):
        if isinstance(v,str): return code if v=='Part' else v
        if isinstance(v,list): return [rename(x) for x in v]
        if isinstance(v,dict): return {k:rename(x) for k,x in v.items()}
        return v
    for switch,command,params in plan():
        if switch and not p[switch]: continue
        c.append({'command':command,'params':rename(transform(params,lambda e:evaluate(e,ctx)))})
    c.extend([
        {'command':'component.metadata.set','params':{'component':code,'part_number':code,'description':description,'material':material}},
        {'command':'document.metadata.set','params':{'values':{'part_number':code,'description':description}}},
    ])
    return c

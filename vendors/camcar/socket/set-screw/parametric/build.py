#!/usr/bin/env python3
"""Build shared point/drive features with one catalogue row per thread size.

The resolver computes length-dependent coordinates; thread picks remain literal.
"""
import argparse,ast,csv,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
PKG=HERE
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(HERE))
from runtime.parametric import cli
import expressions as expr_module


def run_build(commands, **kw):
    """One SolidCraft run; raises on its error. A command capture stubs this."""
    res,err=cli(commands,**kw)
    if err:raise RuntimeError(err)
    return res

def modules():
    from runtime import registry
    folder=HERE.parent
    name='pin' if folder.name=='dowel-pin' else 'screw'
    # Relative imports in checks require a package, not a standalone module.
    package='vendors.camcar.'+('pin.dowel-pin' if name=='pin' else 'socket.set-screw')+'.src'
    return __import__(package+'.'+name,fromlist=[name]),__import__(package+'.check',fromlist=['check'])

def topology(p):
    return 'screw' if hasattr(p,'point') else 'pin'

def normalized(s):return s.lower().replace(' ','').replace('"','').replace('#','').replace('–','-')

def code_list(mod):
    if hasattr(mod,'THREADS'):
        for t in mod.THREADS:
            if t['size']=='7/16':continue
            for point in ['cup','flat','cone','oval','half-dog','external-knurled-cup','internal-knurled-cup']:
                for drive in ['hex','TORX PLUS']:
                    if drive!='hex' and mod.SOCKET[t['size']]['drive']=='–':continue
                    for length in mod.STANDARD+[7.,8.,12.]:
                        yield f"SS:{t['size']}:{t['series']}:{point}:{drive}:{length:g}"
    else:
        for row in mod.L:
            if row['size'] not in mod.D or row['size'] in ('3/32','5/32'):continue
            for series in ['standard','oversize']:yield f"DP:{series}:{row['size']}:{row['length']}"

TRIG = ('sin', 'cos', 'tan', 'asin', 'acos', 'atan')


def coordinate_statements(expression):
    """Lower arithmetic in postorder, preserving every operation and its order.

    Each assignment has only one operation so the exported script stays within
    the host's expression depth limit even for nested symbolic profiles.
    """
    statements = []
    def lower(node):
        if isinstance(node, (ast.Name, ast.Constant)):
            return ast.unparse(node)
        if isinstance(node, ast.BinOp):
            left, right = lower(node.left), lower(node.right)
            op = {ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/'}[type(node.op)]
            value = f'{left}{op}{right}'
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            value = '-' + lower(node.operand)
        elif isinstance(node, ast.Call):
            name = node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id
            if isinstance(node.func, ast.Attribute) and not (isinstance(node.func.value, ast.Name) and node.func.value.id == 'math'):
                args = [lower(node.func.value)] + [lower(arg) for arg in node.args]   # x.tan() -> m_tan(x)
            else:
                args = [lower(arg) for arg in node.args]
            # SolidCraft's script engine has no trigonometry: runtime/rhai/trig.rhai, appended below, supplies it
            function = 'm_' + name if name in TRIG else name
            value = function + '(' + ','.join(args) + ')'
        else:
            raise ValueError(f'Unsupported coordinate expression: {ast.dump(node)}')
        name = f'c{len(statements)}'
        statements.append(f' let {name}={value};\n')
        return name
    result = lower(ast.parse(expression, mode='eval').body)
    return ''.join(statements), result


def build(out=None, tables_only=False):
    expr = expr_module
    if out is None:
        parser=argparse.ArgumentParser()
        parser.add_argument('--out',type=Path,default=ROOT/'.lane/camcar-set-screw/packages')
        parser.add_argument('--tables-only',action='store_true')
        args=parser.parse_args();out=args.out;tables_only |= args.tables_only
    mod,_=modules()
    parts=[]
    for code in code_list(mod):
        try: parts.append(mod.parse(code))
        except ValueError: pass
    pkg=out/'screw';(pkg/'tables').mkdir(parents=True,exist_ok=True)
    for obsolete in ('configs.csv','long.csv','rejects.csv'):
        (pkg/'tables'/obsolete).unlink(missing_ok=True)
    work=pkg/'work';work.mkdir(exist_ok=True)
    seed=mod.parse('SS:1/4:UNC:cup:hex:1')
    points=['cup','flat','cone','oval','half-dog','external-knurled-cup','internal-knurled-cup']
    drives=['hex','torx plus']
    names=list(mod.dimensions(seed))
    symbolic={k:expr.Expr(k) for k in names}
    geo=expr.geometry(mod)
    units=[]
    # A point profile, socket cut and knurl cuts are independent timeline units.
    for i,point in enumerate(points[:5]):
        cmds=geo(symbolic,'Body',point,'hex','thread')
        end=next(j for j,c in enumerate(cmds) if c['command']=='solid.revolve')+1
        units.append((cmds[:end], 'point', i))
    for i,drive in enumerate(drives):
        cmds=geo(symbolic,'Body','cup',drive,'thread')
        start=next(j for j,c in enumerate(cmds) if c['params'].get('name')=='Socket profile')
        end=next(j for j,c in enumerate(cmds) if c['command']=='solid.extrude')+1
        units.append((cmds[start:end],'drive',i))
    for i,point in enumerate(points[5:],5):
        cmds=geo(symbolic,'Body',point,'hex','thread')
        units.append(([c for c in cmds if c['command']=='solid.cylinder'],'knurl',i))
    expressions={};expression_keys={};defaults={};feature_choices={};model=[]
    for index,(cmds,choice,value) in enumerate(units):
        mapping={c['params']['name']:c['params']['name']+' '+str(index) for c in cmds if 'name' in c['params']}
        def convert(v):
            if isinstance(v,expr.Expr):
                if str(v) not in expression_keys:
                    key='v'+str(len(expressions));expressions[key]=str(v);expression_keys[str(v)]=key
                return expression_keys[str(v)]
            if isinstance(v,list):return [convert(x) for x in v]
            if isinstance(v,dict):return {k:convert(x) for k,x in v.items()}
            return v
        for c in cmds:
            c['params']=convert(c['params'])
            if 'name' in c['params']:
                name=mapping[c['params']['name']];c['params']['name']=name
                feature_choices[name]=(choice,value)
        model.extend(cmds)
        model.extend({'command':'timeline.suppress','params':{'feature':n,'suppressed':True}} for n in mapping.values())
    # The shared thread retains the literal catalogue pick, as the API requires.
    thread=next(c for c in mod.commands(seed) if c['command']=='solid.thread')
    thread['params'].update(designation='thread',length='length')
    model.extend({'command':'timeline.suppress','params':{'feature':n,'suppressed':False}} for n,(c,v) in feature_choices.items() if v==0 and c!='knurl')
    model.append(thread)
    defaults={k:expr.evaluate(e,mod.dimensions(seed)) for k,e in expressions.items()}
    defaults['length']=seed.length*25.4
    additions=[{'command':'parameters.add','params':{'name':k,'expression':str(v),'unit':'mm'}} for k,v in defaults.items()]
    additions += [{'command':'parameters.add','params':{'name':k,'expression':str(mod.dimensions(seed)[k]),'unit':'mm'}} for k in ('radius','tip','dog','dog_length','oval','pitch')]
    additions += [{'command':'parameters.add','params':{'name':k,'expression':'0','unit':''}} for k in ('point','drive','knurl')]
    additions.append({'command':'parameters.add','params':{'name':'thread','expression':mod.thread_designation(seed),'unit':'text'}})
    commands=additions+[{'command':'component.create','params':{'name':'Set screw'}}]+model
    results=[] if tables_only else run_build(commands,save=pkg/'model.sc',workdir=work)
    ids={c['params'].get('name'):r.get('feature',r.get('sketch')) for c,r in zip(commands,results or []) if isinstance(r,dict)}
    rows={}
    for p in parts: rows.setdefault(p.size+':'+p.series,p)
    catalogue=['radius','tip','dog','dog_length','oval','pitch']
    config=[{'command':'config.configure','params':{'params':['thread']+catalogue,'features':[]}}]
    config.extend({'command':'config.row','params':{'name':key,'values':{'param:thread':mod.thread_designation(p),**{'param:'+k:str(mod.dimensions(p)[k]) for k in catalogue}}}} for key,p in rows.items())
    rules=[]
    for name,(choice,value) in feature_choices.items():
        cond={'type':'parameter','parameter':choice,'operator':'eq','expression':str(value)}
        for active in (True,False):
            rules.append({'id':str(len(rules)),'name':name+str(active),'condition':cond if active else {'type':'not','condition':cond},'effect':{'type':'drive_suppression','feature':ids.get(name,name),'value':not active}})
    from runtime.parametric import limit_rules
    config.append({'command':'config.rule','params':{'rules':limit_rules(rules)}})
    config.append({'command':'config.activate','params':{'row':next(iter(rows))}})
    if not tables_only:run_build(config,src=pkg/'model.sc',save=pkg/'model.sc',workdir=work)
    with (pkg/'tables/sizes.csv').open('w') as f:
        socket_cols=[k for k in mod.SOCKET[seed.size] if k not in ('status','source','page')]
        point_cols=[k for k in mod.POINT[seed.size] if k not in ('status','source','page')]
        cols=['key','configuration','status','thread']+socket_cols+['pt_'+k for k in point_cols]+['tpi']
        w=csv.writer(f);w.writerow(cols)
        for key,p in rows.items():w.writerow([normalized(key),key,'needs_review',mod.thread_designation(p)]+[p.row[k] for k in socket_cols]+[mod.POINT[p.size][k] for k in point_cols]+[p.thread['tpi']])
    # Keep the Python catalogue refusals verbatim for the declared invalid codes.
    with (pkg/'tables/rejects.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['key','message'])
        for line in (HERE.parent/'codes.txt').read_text().splitlines():
            if line.startswith('!'):
                code=line[1:].split(' #',1)[0].strip()
                try:mod.parse(code)
                except ValueError as error:w.writerow([normalized(code),str(error)])
    manifest='''format = "solidcraft-generator/2"
id = "camcar-screw"
name = "Camcar set screw"
license = "CC0-1.0"
model = "model.sc"
[parameters]
raw = { type = "text", min = 1, max = 128, escape = "[ -~–]" }
[[template]]
pattern = '{raw}'
'''
    (pkg/'generator.toml').write_text(manifest)
    script=(HERE/'generator.rhai').read_text()
    script += '\nfn coordinates(radius,length,tip,dog,dog_length,oval,angle,depth,socket,chamfer,cup_depth,pitch) {\n let p=#{};\n'
    for k,e in expressions.items():
        statements, result = coordinate_statements(e)
        script += ' {\n' + statements
        script += f' p.{k}={result};\n }}\n'
    # Numbers, not "<n> mm" strings: Rhai counts every string held in the map against its 4096-byte string limit,
    # and ~240 of them pass it. SolidCraft takes a bare number as the parameter's own unit (mm).
    script+=' p.length=length; p\n}\n'
    def fill(name,empty,value):
        nonlocal script
        stub=f'fn {name}() {{ {empty} }}'
        assert script.count(stub)==1,stub
        script=script.replace(stub,f'fn {name}() {{ {value} }}')
    fill('rules_map','#{}',json.dumps({k:v for k,v in mod.RULES.items()}).replace('{','#{'))
    fill('standard_lengths','[]',json.dumps(mod.STANDARD))
    script=script.rstrip('\n')+'\n\n'+(ROOT/'runtime/rhai/trig.rhai').read_text()
    (pkg/'generator.rhai').write_text(script)
    return {'screw':parts}

if __name__=='__main__':build()

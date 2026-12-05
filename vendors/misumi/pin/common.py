"""Catalogue-driven pin and cantilever families; dimensions live in each family's CSV.

The command recipe is shared by the reference builder and the parametric builder.
A leading '=' denotes a numeric expression, evaluated only from catalogue values.
"""
from dataclasses import dataclass
from pathlib import Path
import math,re
from runtime.table import read_csv,num

MESSAGE='Unsupported ordering code or option combination; select a type, size, length and options from the catalogue table'
INPUTS=('L','Y','F','N','MA','E')

def rows(folder):
    text={'key','type','size','kind','tolerance','material','hardness','surface','source','page','status'}
    return {r['key']:{k:(v if k in text else num(v)) for k,v in r.items()} for r in read_csv(Path(folder)/'data/configurations.csv')}

class CodeError(ValueError):
    """An ordering code outside the published table."""

@dataclass
class Part:
    code: str
    dims: dict
    values: dict
    @property
    def description(self):
        r=self.dims
        return f"{self.code}; {r['material']}; {r['surface']}; diameter tolerance {r['tolerance']} ({r['upper']:.3f}/{r['lower']:.3f} mm); nominal catalogue dimensions."


def parse(folder,code):
    code=code.strip().upper()
    tokens=code.split('-')
    if len(tokens)<3: raise CodeError(MESSAGE)
    key='-'.join(tokens[:2]);r=rows(folder).get(key)
    if not r:raise CodeError(MESSAGE)
    if not re.fullmatch(r'\d+(?:\.\d+)?',tokens[2]):raise CodeError(MESSAGE)
    shaft=r['kind'].startswith('shaft')
    v={k:r.get(k,0) for k in INPUTS};v.update(L=r['lmin'],Y=r['Ymin'],E=r['E'] or 1)
    v['Y' if shaft else 'L']=float(tokens[2])
    opts={}
    for tok in tokens[3:]:
        m=re.fullmatch(r'(MA|F|N|E)(\d+(?:\.\d+)?)',tok)
        if not m or m[1] in opts:raise CodeError(MESSAGE)
        opts[m[1]]=float(m[2])
    allowed=set()
    if shaft:
        allowed.add('F')
        if 'XN' in r['type']:allowed.add('N')
        if r['MA']:allowed.add('MA')
    elif r['kind']=='set-flat':allowed={'F','E'}
    if set(opts)!=allowed:raise CodeError(MESSAGE)
    v.update(opts)
    def whole(x):return math.isfinite(x) and abs(x-round(x))<1e-7
    if shaft:
        if not all(whole(v[k]) for k in opts|{'Y':v['Y']}):raise CodeError(MESSAGE)
        if not r['Ymin']<=v['Y']<=r['Ymax'] or not r['Fmin']<=v['F']<=r['Fmax']:raise CodeError(MESSAGE)
        if 'N' in allowed and not r['Nmin']<=v['N']<=r['Nmax']:raise CodeError(MESSAGE)
        if 'MA' in allowed:
            if v['MA'] not in [float(x) for x in str(r['MA']).split('|')]:raise CodeError(MESSAGE)
            limits={num(x['MA']):num(x['minimum']) for x in read_csv(Path(folder)/'data/tap-clearance.csv')}
            if r['kind']=='shaft-tap' and v['Y']+v['F']<limits[v['MA']]:raise CodeError(MESSAGE)
            if r['kind']=='shaft-screw-tap':
                # S1, page 10-019 (HTML 882): t ends at the MA x 2 tap.
                t = v['Y'] + v['F'] - 2 * v['MA']
                if t < r['tmin']:
                    raise CodeError('Tapped-end clearance t = Y + F - 2*MA is below the catalogue minimum')
    else:
        if not r['lmin']<=v['L']<=r['lmax'] or not whole(v['L']/r['step']):raise CodeError(MESSAGE)
        if r['kind']=='set-flat':
            if not whole(v['F']) or not whole(v['E']) or not 1<=v['E']<=50 or not (v['F']==0 or 2<=v['F']<=v['L']/2) or v['F']+v['E']>v['L']:raise CodeError(MESSAGE)
    return Part(code,r,v)


def recipe(kind,thread_sizes=()):
    """(commands, condition) groups; optional features use the same conditions both ways."""
    groups=[]
    def group(cmds,condition=None):groups.append((cmds,condition))
    def c(cmd,**p):return {'command':cmd,'params':p}
    def cyl(name,diameter,height,base,op='join',cond=None):
        group([c('solid.cylinder',diameter=diameter,height=height,base=base,axis='X',operation=op,targets=['Pin'] if op!='new' else [],body_name='Pin',name=name)],cond)
    shaft=kind.startswith('shaft');ring='ring' in kind
    start='=-N' if kind=='ring-straight' else '=-N-d/2' if kind=='cotter-straight' else 0
    end='=L+N' if kind.startswith('ring') else '=L+delta-T' if kind=='cotter-head' else '=L+d/2+N' if kind=='cotter-straight' else '=Y+F' if shaft else '=L'
    # A turned outline gives exact groove positions without approximate cut tooling.
    pts=[[start,0],[end,0],[end,'=D/2']]
    if ring:
        gx='=Y+F-tip' if shaft else '=L'
        pts += [[f'={gx.lstrip("=")}+m','=D/2'],[f'={gx.lstrip("=")}+m','=d/2'],[gx,'=d/2'],[gx,'=D/2']]
    if kind=='ring-straight':pts += [[0,'=D/2'],[0,'=d/2'],['=-m','=d/2'],['=-m','=D/2']]
    pts += [[start,'=D/2']]
    group([c('sketch.create',plane='XY',name='Turned profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',body_name='Pin',name='Shaft')])
    head=kind.endswith('head') or kind.startswith(('lock','tap-')) and kind!='tap-both' or shaft
    if head:
        if shaft:
            x=0;length='=Y';op='join';diam='=H'
        else:x='=-T';length='=T';op='join';diam='=H'
        if kind=='shaft-hex-ring':
            # B is across flats; C is a reference across corners only.
            points=[['=B/2','=B/(2*sqrt(3))'],[0,'=B/sqrt(3)'],['=-B/2','=B/(2*sqrt(3))'],['=-B/2','=-B/(2*sqrt(3))'],[0,'=-B/sqrt(3)'],['=B/2','=-B/(2*sqrt(3))']]
            group([c('sketch.create',plane='YZ',name='Hex head profile'),c('sketch.line',points=points,closed=True),c('sketch.finish'),c('solid.extrude',distance=length,operation='join',targets=['Pin'],name='Hex head')])
        else:cyl('Head',diam,length,[x,0,0])
        if kind in ('lock-flat','tap-flat') or shaft and kind!='shaft-hex-ring':
            across='B' if not shaft else 'W';flatlen='T' if not shaft else 'wrench_span';x0='-T' if not shaft else 'Y-wrench_span'
            for sign in [1,-1]:
                lo=f'{across}/2' if sign==1 else '-H/2-1'
                group([c('solid.box',length='='+flatlen,width=f'=H/2+1-{across}/2',height='=H+2',corner=['='+x0,'='+lo,'=-H/2-1'],operation='cut',targets=['Pin'],name='Wrench flat '+str(sign))])
    if 'cotter' in kind:
        positions=['=L+d/2']+(['=-d/2'] if kind=='cotter-straight' else [])
        for i,x in enumerate(positions):
            group([c('solid.cylinder',diameter='=d',height='=D+2',base=[x,0,'=-D/2-1'],axis='Z',operation='cut',targets=['Pin'],name='Cotter hole '+str(i+1))])
    if kind=='set-flat':
        group([c('solid.box',length='=E',width='=D+2',height='=flat_depth+1',corner=['=F','=-D/2-1','=D/2-flat_depth'],operation='cut',targets=['Pin'],name='Set screw flat')])
    # Socket recess is a labelled hexagon B across flats, depth E.
    if kind.endswith('socket'):
        points=[['=B/2','=B/(2*sqrt(3))'],[0,'=B/sqrt(3)'],['=-B/2','=B/(2*sqrt(3))'],['=-B/2','=-B/(2*sqrt(3))'],[0,'=-B/sqrt(3)'],['=B/2','=-B/(2*sqrt(3))']]
        group([c('sketch.create',plane={'origin':['=-T',0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name='Socket profile'),c('sketch.line',points=points,closed=True),c('sketch.finish'),c('solid.extrude',distance='=E',operation='cut',targets=['Pin'],name='Hex socket')])
    if kind.startswith('lock') or shaft and not kind.startswith('shaft-screw'):
        x='=-mount_length' if shaft else '=L';length='=mount_length' if shaft else '=F'
        cyl('Threaded end','=M',length,[x,0,0])
        # Each literal designation has its own feature, selected by numeric M.
        for size in thread_sizes:
            group([c('solid.thread',face=[f'={x.lstrip("=")}+({length.lstrip("=")})/2','=M/2',0],designation=f'M{size:g}',extent='length',length=length,**{'from':[x,'=M/2',0]},name=f'External M{size:g}')],('M',size))
    if kind.startswith('tap-'):
        for size in thread_sizes:
            group([c('solid.hole',position=['=L',0,0],thread=f'M{size:g}',depth='=M*2',targets=['Pin'],name=f'Right tap M{size:g}')],('M',size))
            if kind=='tap-both':group([c('solid.hole',position=[0,0,0],thread=f'M{size:g}',depth='=N*2',targets=['Pin'],name=f'Left tap M{size:g}')],('N',size))
    if shaft:
        if 'screw' in kind:
            # The catalogue explicitly allows through mounting threads.
            depth='min(M*1.5,Y+F)'
            for size in thread_sizes:
                group([c('solid.hole',position=[0,0,0],thread=f'M{size:g}',depth='='+depth,targets=['Pin'],name=f'Mount tap M{size:g}')],('M',size))
        if kind.endswith('tap'):
            for size in thread_sizes:
                group([c('solid.hole',position=['=Y+F',0,0],thread=f'M{size:g}',depth='=MA*2',targets=['Pin'],name=f'End tap M{size:g}')],('MA',size))
    return groups


def subst(value,env,symbolic=False):
    if isinstance(value,str) and value.startswith('='):
        return value[1:] if symbolic else eval(value[1:],{'__builtins__':{}},{**env,'sqrt':math.sqrt,'min':min,'max':max})
    if isinstance(value,list):return [subst(x,env,symbolic) for x in value]
    if isinstance(value,dict):return {k:subst(v,env,symbolic) for k,v in value.items()}
    return value


def commands(s):
    e=s.dims|s.values
    # Fixed length cantilevers use the catalogue's M x 1.5 threaded end.
    e['wrench_span']=e['Y'] if e['Y']<e['flat_threshold'] else e['flat_length']
    e['tip']=s.dims['N']
    e['mount_length']=e['N'] if 'XN' in e['type'] else e['M']*1.5
    out=[{'command':'component.create','params':{'name':s.code}}]
    sizes=sorted({float(e[k]) for k in ['M','N','MA'] if isinstance(e.get(k),(int,float)) and e[k]>0})
    for cmds,cond in recipe(e['kind'],sizes):
        if cond and e[cond[0]]!=cond[1]:continue
        out += subst(cmds,e)
    # Pin is a stable recipe target; final naming is the ordering code in the reference.
    def rename(x):
        if isinstance(x,str):return s.code if x=='Pin' else x
        if isinstance(x,list):return [rename(v) for v in x]
        if isinstance(x,dict):return {k:rename(v) for k,v in x.items()}
        return x
    out=rename(out)
    out += [{'command':'component.metadata.set','params':{'component':s.code,'part_number':s.code,'description':s.description,'material':f"{e['material']}; {e['surface']}"}}, {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}}]
    return out


def parse_build(folder,code):
    s=parse(folder,code)
    return s,commands(s)


def preview_views(part):
    """Frame the X-axis turned profile, head and external mounting thread."""
    r, v = part.dims, part.values
    kind = r['kind']
    shaft = kind.startswith('shaft')
    start = -r['N'] if kind == 'ring-straight' else -r['N']-r['d']/2 if kind == 'cotter-straight' else 0
    end = (v['L']+r['N'] if kind.startswith('ring') else
           v['L']+r['delta']-r['T'] if kind == 'cotter-head' else
           v['L']+r['d']/2+r['N'] if kind == 'cotter-straight' else
           v['Y']+v['F'] if shaft else v['L'])
    head = kind.endswith('head') or kind.startswith(('lock', 'tap-')) and kind != 'tap-both' or shaft
    diameter = r['D']
    if head:
        start = min(start, 0 if shaft else -r['T'])
        diameter = max(diameter, 2*r['B']/math.sqrt(3) if kind == 'shaft-hex-ring' else r['H'])
    if kind.startswith('lock'):
        end = max(end, v['L']+v['F'])
        diameter = max(diameter, r['M'])
    if shaft and not kind.startswith('shaft-screw'):
        start = min(start, -(v['N'] if 'XN' in r['type'] else r['M']*1.5))
        diameter = max(diameter, r['M'])
    return [('', dict(target=[(start+end)/2, 0, 0], yaw=-0.7, pitch=0.4,
                      distance=max(2*(end-start), 3*diameter)))]

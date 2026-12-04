"""Catalogue-driven straight carrier envelopes; no articulated motion simulation."""
from dataclasses import dataclass
from pathlib import Path
import csv, math, io
from runtime.check import Rows, run_measure
from runtime.sc import slug

@dataclass
class Carrier:
    code: str
    row: dict
    links: int
    separators: int = 0
    combs: int = 0
    @property
    def description(self): return 'MISUMI cable carrier, straight catalogue envelope'
    @property
    def length(self): return self.links * self.row['P']

def table(folder):
    with (Path(folder)/'data/links.csv').open() as f:
        rows = {r['key']: {k: int(v) if v.isdigit() else v for k,v in r.items()} for r in csv.DictReader(f)}
    accessories = Path(folder)/'data/accessories.csv'
    with accessories.open() if accessories.exists() else io.StringIO('key\n') as f:
        acc = {r['key']: r for r in csv.DictReader(f)}
    for r in rows.values():
        ar = acc.get('S'+str(r['A']), {})
        # Unprinted dimensions below are explicitly appearance, approximate.
        r['min_separators'] = int(ar.get('min_quantity') or 0)
        r['max_separators'] = int(ar.get('max_quantity') or 0)
        cr = acc.get('Z'+str(r['A']), {})
        r['min_combs'] = int(cr.get('min_quantity') or 0)
        r['max_combs'] = int(cr.get('max_quantity') or 0)
        r['sep_t'] = float(ar.get('thickness') or min(2, r['C']/10))
        r['sep_w'] = float(ar.get('foot_width') or min(10, r['P']/2))
    return rows

def parse(code, folder, length_mm=None):
    code=code.strip().upper(); parts=code.split('-')
    if len(parts)<5: raise ValueError('Expected type-height-width-radius-links')
    key='-'.join(parts[:4]); r=table(folder).get(key)
    if r is None: raise ValueError('Unsupported catalogue type, inner size or bend radius')
    if not parts[4].isascii() or not parts[4].isdigit(): raise ValueError('Link count must be an integer')
    n=int(parts[4])
    if length_mm is not None:
        if not math.isfinite(length_mm) or length_mm<=0: raise ValueError('Length must be finite and positive')
        n=math.ceil(length_mm/r['P'])
    if not r['min_links']<=n<=r['max_links']: raise ValueError('Number of links outside catalogue range')
    seen=set(); sep=comb=0
    for i in range(5,len(parts),2):
        if i+1>=len(parts): raise ValueError('Incomplete accessory option')
        tag,q=parts[i:i+2]
        if tag in seen: raise ValueError('Repeated accessory option')
        seen.add(tag)
        if not q.isascii() or not q.isdigit(): raise ValueError('Accessory quantity must be an integer')
        q=int(q)
        if tag=='S'+str(r['A']):
            if not r['separator'] or not r['min_separators']<=q<=r['max_separators']: raise ValueError('Separators unavailable or quantity outside 4..65')
            sep=q
        elif tag=='Z'+str(r['A']):
            if r['type']!='E-MXA' or not r['min_combs']<=q<=r['max_combs']: raise ValueError('Connector comb plates unavailable or quantity outside 2..10')
            comb=q
        else: raise ValueError('Unsupported accessory option')
    return Carrier(code,r,n,sep,comb)


def accessory_rules(ids):
    rules=[]
    for name,fid in ids.items():
        if name.startswith(('Separator ', 'Comb ')) and '(appearance, approximate)' in name:
            kind,index=name.split()[:2]; parameter='separators' if kind=='Separator' else 'combs'
            for op,suppressed in [('ge',False),('lt',True)]:
                rules.append({'id':name+' '+op,'name':name+' '+op,
                    'condition':{'type':'parameter','parameter':parameter,'operator':op,'expression':index},
                    'effect':{'type':'drive_suppression','feature':fid,'value':suppressed}})
    return rules


def commands(part, parametric=False):
    r=part.row; cmds=[]
    def add(c,**p): cmds.append({'command':c,'params':p})
    add('component.create',name=part.code)
    if parametric:
        for k in ['A','B','C','W','P','sep_t','sep_w']:
            add('parameters.add',name=k,expression=str(r[k]),unit='mm')
        add('parameters.add',name='length',expression=str(part.length),unit='mm')
        add('parameters.add',name='links',expression='ceil(length / P)',unit='')
        add('parameters.add',name='separators',expression=str(part.separators),unit='')
        add('parameters.add',name='combs',expression=str(part.combs),unit='')
    def v(k): return k if parametric else r[k]
    # Four-sided section retains both printed clear dimensions. The axial
    # crossbar depth is an appearance approximation, not a catalogue value.
    a,b,c,w=[v(k) for k in ['A','B','C','W']]
    pts=([['-W/2','-B/2'],['W/2','-B/2'],['W/2','B/2'],['-W/2','B/2']],
         [['-C/2','-A/2'],['C/2','-A/2'],['C/2','A/2'],['-C/2','A/2']]) if parametric else (
         [[-w/2,-b/2],[w/2,-b/2],[w/2,b/2],[-w/2,b/2]],
         [[-c/2,-a/2],[c/2,-a/2],[c/2,a/2],[-c/2,a/2]])
    add('sketch.create',plane='YZ',name='Link section')
    for loop in pts: add('sketch.line',points=loop,closed=True)
    add('sketch.finish')
    add('solid.extrude',distance='P' if parametric else r['P'],name='Link',body_name='Link 1')
    add('solid.pattern.rectangular',features=['Link'],dir1=[1,0,0],count1='links' if parametric else part.links,spacing1=v('P'),name='Links')
    # Appearance placement: spread across links, then across the clear width.
    # The medium-load separator alone has printed thickness and axial width.
    for i in range(65 if parametric else part.separators):
        name=f'Separator {i+1} (appearance, approximate)'
        if parametric:
            x=f'(mod({i}, links) + 0.5) * P - sep_w/2'
            y=f'-C/2 + (floor({i}/links) + 1)*C/(ceil(max(separators,1)/links)+1) - sep_t/2'
            dimensions=['sep_w','sep_t','A'];corner=[x,y,'-A/2']
        else:
            x=(i%part.links+0.5)*r['P']-r['sep_w']/2
            y=-r['C']/2+(i//part.links+1)*r['C']/(math.ceil(part.separators/part.links)+1)-r['sep_t']/2
            dimensions=[r['sep_w'],r['sep_t'],r['A']];corner=[x,y,-r['A']/2]
        add('solid.box',length=dimensions[0],width=dimensions[1],height=dimensions[2],corner=corner,name=name,body_name=name)
    # Optional comb plates: a notched polygon at each end. Outline, tooth
    # count and stacking are unprinted appearance choices for the Z options.
    for i in range(10 if parametric else part.combs):
        name=f'Comb {i+1} (appearance, approximate)'
        # Draw on YZ and extrude along X. Teeth alternate across the width.
        if parametric:
            x='0' if i%2==0 else '(links-1)*P'
            bottom=f'B/2 + {i//2} * B/8'
            pts=[['-C/2',bottom],['C/2',bottom]]
            for j in range(7,-1,-1):
                pts += [[f'-C/2+{j+1}*C/8',f'{bottom}+B/{4 if j%2==0 else 8}'],[f'-C/2+{j}*C/8',f'{bottom}+B/{4 if j%2==0 else 8}']]
        else:
            x=0 if i%2==0 else (part.links-1)*r['P']
            bottom=r['B']/2+(i//2)*r['B']/8
            pts=[[-r['C']/2,bottom],[r['C']/2,bottom]]
            for j in range(7,-1,-1):
                z=bottom+r['B']/(4 if j%2==0 else 8)
                pts += [[-r['C']/2+(j+1)*r['C']/8,z],[-r['C']/2+j*r['C']/8,z]]
        add('sketch.create',plane='YZ',offset=x,name=f'Comb sketch {i+1}')
        add('sketch.line',points=pts,closed=True)
        add('sketch.finish')
        add('solid.extrude',distance='P/3' if parametric else r['P']/3,name=name,body_name=name)
    add('component.metadata.set',component=part.code,part_number=part.code,description=part.description,material='PA' if r['type'].startswith('C-MS') else 'PA+Glass Fiber')
    add('document.metadata.set',values={'part_number':part.code,'description':part.description})
    return cmds

def check(part,sc,out):
    r=part.row; src=r['source']+' '+r['page']; R=Rows()
    results=run_measure(sc,[{'command':'inspect.measure','params':{}}],out,slug(part.code))
    m=results[0]
    sep=[b for b in m['bodies'] if b['name'].startswith('Separator ')]
    comb=[b for b in m['bodies'] if b['name'].startswith('Comb ')]
    bodies=[b for b in m['bodies'] if b not in sep and b not in comb]
    R.eq('link count',part.links,len(bodies),src)
    R.eq('installed separator quantity',part.separators,len(sep),src)
    R.eq('installed comb plate quantity',part.combs,len(comb),src)
    if r['A']==25 and r['type'] in ['E-MPU','E-MPD']:
        for i,b in enumerate(sep):
            bb=b['bbox']
            for axis,key in enumerate(['sep_w','sep_t','A']):
                R.num(f'separator {i+1} {key}',r[key],bb['max'][axis]-bb['min'][axis],0.005,src)
    # Other accessory outlines have no printed dimensions and are not checked.
    # Inspect every link, including copies; no approximate detail is checked.
    for i,body in enumerate(sorted(bodies,key=lambda b:b['bbox']['min'][0])):
        bb=body['bbox']; dims=[bb['max'][j]-bb['min'][j] for j in range(3)]
        for axis,k in enumerate(['P','W','B']): R.num(f'link {i+1} {k}',r[k],dims[axis],0.005,src)
        R.num(f'link {i+1} pitch position',i*r['P'],bb['min'][0],0.005,src)
        R.num(f'link {i+1} section volume',(r['W']*r['B']-r['C']*r['A'])*r['P'],body['volume_mm3'],0.01,src)
    if bodies:
        body=sorted(bodies,key=lambda b:b['bbox']['min'][0])[0]['name']
        x=r['P']/2
        probes=[]
        for p,q in [([x,-r['C']/2,0],[x,r['C']/2,0]),([x,0,-r['A']/2],[x,0,r['A']/2])]:
            probes.append({'command':'inspect.measure','params':{'items':[{'type':'face','body':body,'point':p},{'type':'face','body':body,'point':q}]}})
        distances=run_measure(sc,probes,out,slug(part.code)+'-clearance')
        for key,measurement in zip(['C','A'],distances):
            R.num('inner clearance '+key,r[key],measurement.get('distance_mm'),0.005,src)
    return R

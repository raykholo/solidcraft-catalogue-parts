"""Data-only export of lead screws. Tables are derived solely from cited CSV rows.

Each grammar alternative follows a catalogue part-number example. Optional
alterations outside the supported fields are refused. The parametric /2 form
also accepts those required fields in other orders.
"""
import importlib
import math
from runtime.table import num, read_csv
from . import table

def describe(gen):
    sh=importlib.import_module(gen.pkg+'.lead_screw')
    geo=importlib.import_module(gen.pkg+'.geometry')
    kinds={'straight':'','W':'FVSQ','A':'SQ','K':'FRTQSE','C':'TQSE','X':'FVTGQSE',
           'support':'S','V':'FVSQCJ','B':'SQCJ','D':'TQSE CJB'.replace(' ','')}
    types=sh.rows('types')
    nuttypes=[]
    for key,spec in sh.SHAPES.items():
        for hand in ('R','L'):
            nuttypes.append(dict(type='C-MTS'+key+hand+'C',kind='nut',material='Copper alloy',shape_key=key))
    alltypes=types+nuttypes
    grammar=[]
    for kind,fields in kinds.items():
        alt=[{'field':'type','enum':[r['type'] for r in types if r['kind']==kind]},
             {'field':'D','int':{'min':0,'max':99}},{'lit':'-'},{'field':'length','int':{'min':0,'max':999999}}]
        for f in fields: alt += [{'lit':'-'+f},{'field':f,'int':{'min':0,'max':999999}}]
        grammar.append(alt)
    grammar.append([{'field':'type','enum':[r['type'] for r in nuttypes]},{'field':'D','int':{'min':0,'max':99}}])
    defaults={}
    def membership(ts): return ' || '.join('type == "'+t+'"' for t in ts) or 'false'
    defaults['is_nut']=membership([r['type'] for r in nuttypes])
    defaults['length_input']='is_nut ? 0 : length'
    defaults['key_d']='('+membership([r['type'] for r in types if r['kind']=='D'])+') ? E : (('+membership([r['type'] for r in types if r['kind'] in ('B','V')])+') ? Q : 6)'
    defaults['rule_key']='"stepped"'
    defaults['app_key']='"cut_clearance"'
    # Combined catalogue selection row; unused cells are neutral construction
    # values and are never checked. Every row retains its original citation.
    columns=['type','d','kind','shape','material','pitch','min_L','max_L','ends','double_ends',
      'nd','nl','fd','ft','pcd','hk','fw','side','angles','sF','sR','sB','sT','sQ','sA','sE','smin','smax','gd','gw','cd','cl','source','page','status']
    columns += [f'h{i}_{axis}' for i in range(4) for axis in ('y','z')]
    selection=[]
    for tr in alltypes:
        kind=tr['kind']
        for D,sr in sh.SHAFTS.items():
            r=dict.fromkeys(columns,0)
            r.update(type=tr['type'],d=D,kind=kind,shape='',material=tr['material'],pitch=sr['pitch'],
                     ends=str(sr['ends']).replace('|',' '),double_ends=str(sr['double_ends']).replace('|',' '),
                     min_L=sr['min_L'] if kind=='straight' else sr['step_min_L'],
                     max_L=sr['max_L'] if kind=='straight' else sr['step_max_L'],
                     source=sr['source'],page=sr['page'],status=sr['status'],angles='')
            if kind=='nut':
                spec=sh.SHAPES[tr['shape_key']]
                n=sh.NUTS.get((spec['family'],D))
                if n is None or D<spec['min_d']: continue
                r.update(shape=spec['shape'],nd=n['D'],nl=n['L'],fd=n['D1'],ft=n['T'],pcd=n['PCD'],hk=n['K'],
                         fw=n['D'] if spec['shape']=='N' else n['W'],side=n['W1'],angles=str(spec['angles']).replace('|',' '),
                         source=n['source'],page=n['page'],status=n['status'])
                for i,angle in enumerate(str(spec['angles']).split('|')):
                    r[f'h{i}_y']=n['PCD']/2*math.cos(math.radians(float(angle)))
                    r[f'h{i}_z']=n['PCD']/2*math.sin(math.radians(float(angle)))
            elif kind=='support':
                s=sh.SUPPORT.get(D)
                if s is None: continue
                for target,source in [('sF','F'),('sR','R'),('sB','B'),('sT','T'),('sQ','Q'),('sA','A'),('sE','E'),('smin','min_thread'),('smax','S_max'),('gd','groove_d'),('gw','groove_w'),('cd','collar_d'),('cl','collar_l')]:r[target]=s[source]
                r.update(source=s['source'],page=s['page'],status=s['status'])
            elif kind in ('K','C','X','V','B','D') and not sr['double_ends']: continue
            selection.append([r[k] for k in columns])
    textcols={'type','kind','shape','material','source','page','status'}
    tables={'selection':table({k:'text' if k in textcols else 'list' if k in ('angles','ends','double_ends') else 'number' for k in columns},['type','d'],columns,selection)}
    for name,key in [('rules','key'),('appearance','key'),('keyways','diameter')]:
        rs=sh.rows(name);hdr=list(rs[0]);texts={'key','source','page','status'}
        tables[name]=table({k:'text' if k in texts else 'number' for k in hdr},[key],hdr,[[r[k] for k in hdr] for r in rs])
    lookups=[{'table':'selection','as':'s','key':{'type':'type','d':'D'},'missing':sh.MESSAGE},
             {'table':'rules','as':'r','key':{'key':'rule_key'}},
             {'table':'appearance','as':'app','key':{'key':'app_key'}},
             {'table':'keyways','as':'kw','key':{'diameter':'key_d'},'missing':sh.MESSAGE}]
    vs=[]
    def v(n,e):vs.append({'name':n,'expr':e})
    def k(*args):return '('+' || '.join('s.kind == "'+x+'"' for x in args)+')'
    for f in 'FVSQRTGECJB':
        ks=[kind for kind,fields in kinds.items() if f in fields]
        v('f'+f,k(*ks)+' ? '+f+' : 0')
    v('code','code_in');v('keyed',k('V','B','D'));v('double',k('K','C','D','X','V','B'))
    v('L','is_nut ? s.nl : length_input')
    v('left_outer',k('X')+' ? 1 : 0')
    v('left_inner',k('W','V','K','X','support')+' ? 1 : 0')
    v('right_inner','!is_nut && s.kind != "straight" ? 1 : 0')
    v('right_outer',k('K','C','D','X','support')+' ? 1 : 0')
    v('left_outer_d','left_outer > 0 ? fV : 1');v('left_outer_l','left_outer > 0 ? fF : 1');v('left_outer_x','0')
    v('left_inner_d',k('support')+' ? s.sR : ('+k('X')+' ? fQ : ('+k('K')+' ? fR : (left_inner > 0 ? fV : 1)))')
    v('left_inner_l',k('support')+' ? s.sF : ('+k('X')+' ? fG : (left_inner > 0 ? fF : 1))')
    v('left_inner_x','left_outer * left_outer_l')
    v('right_inner_d',k('support')+' ? s.sQ : (right_inner > 0 ? fQ : 1)')
    v('right_inner_l',k('support')+' ? s.sT : (right_outer > 0 ? fT : (right_inner > 0 ? fS : 1))')
    v('right_outer_d',k('support')+' ? s.sE : (right_outer > 0 ? fE : 1)');v('right_outer_l','right_outer > 0 ? fS : 1')
    v('main_d','is_nut ? s.nd : D');v('main_x','is_nut ? s.ft : left_outer*left_outer_l+left_inner*left_inner_l')
    v('main_l','L-main_x-right_inner*right_inner_l-right_outer*right_outer_l')
    v('right_inner_x','main_x+main_l');v('right_outer_x','right_inner_x+right_inner*right_inner_l')
    v('collar',k('support')+' && s.cd > 0 ? 1 : 0');v('collar_d','collar > 0 ? s.cd : 1');v('collar_l','collar > 0 ? s.cl : 1')
    v('flange','is_nut && s.shape != "C" ? 1 : 0');v('square','is_nut && s.shape == "C" ? 1 : 0')
    v('flat','is_nut && (s.shape == "N" || s.shape == "G") ? 1 : 0')
    v('square_side','square > 0 ? s.side : 1')
    for n,e in [('flange_d','s.fd'),('flange_t','s.ft'),('flat_w','s.fw'),('bore_d','D'),('hole_d','s.hk')]:v(n,'is_nut ? '+e+' : 1')
    v('bore','is_nut ? 1 : 0')
    for i in range(4):
        v(f'h{i}',f'is_nut && len(s.angles) > {i} ? 1 : 0')
        for a in ('y','z'):v(f'h{i}_{a}',f's.h{i}_{a}')
    v('key','keyed ? 1 : 0');v('key_j','fJ');v('key_c','keyed ? fC : 1');v('key_x','L-key_j-key_c')
    v('key_w','keyed ? kw.width : 1');v('key_z','keyed ? key_d/2-kw.depth : 0');v('key_round','keyed && fJ > 0 ? 1 : 0')
    v('groove',k('support')+' ? 1 : 0');v('groove_x',k('support')+' ? s.sF-s.sB-s.gw : 0')
    v('groove_w',k('support')+' ? s.gw : 1');v('groove_d',k('support')+' ? s.gd : 1');v('clearance','app.value')
    v('desc','concat("MISUMI Economy lead screw ", code, "; pitch ", s.pitch, " mm. Thread form (appearance, approximate); nominal cylindrical envelope. End chamfers and reliefs (appearance, approximate) omitted.")')
    rules=[]
    def bad(e):rules.append({'when':e,'refuse':sh.MESSAGE})
    bad('!is_nut && (L < s.min_L || L > s.max_L)');bad('main_l <= 0')
    bad(k('support')+' && (fS < r.min_length || fS > s.smax || main_l < s.smin)')
    for f in ('Q','R','V'):
        # X's V is specified by Q-relative limits, not the discrete Q list.
        used={'Q':('W','V','A','B','K','C','D','X'),'R':('K',),'V':('W','V','X')}
        cond=k(*used[f])
        if f=='V': cond+=' && s.kind != "X"'
        bad(cond+' && !(double ? in(concat(f'+f+'),s.double_ends) : in(concat(f'+f+'),s.ends))')
    bad(k('X')+' && (fV < fQ*r.end_min_fraction || fV > fQ-r.end_max_offset)')
    bad(k('K','C','D','X')+' && (fE < fQ*r.end_min_fraction || fE > fQ-('+k('D')+' ? r.key_E_offset : r.end_max_offset))')
    bad(k('D')+' && fE < r.key_E_min')
    bad('keyed && (fC <= kw.width || fC > r.key_max || (fJ != 0 && fJ < r.key_end_gap) || fS-fC-fJ < r.key_gap)')
    bad('keyed && D == 12 && fQ == 6')
    bad(k('D')+' && fB > 0 && (fB < r.bearing_min || fB > fQ*r.bearing_factor || fB > fT-r.bearing_gap || fQ == 7 || fQ == 9 || fQ == 16)')
    for length,diameter,condition in [('fF','left_inner_d',k('W','V','K')),('fF','fV',k('X')),('fT','fQ',k('K','C','D','X')),('fS','right_outer > 0 ? fE : fQ','!is_nut && s.kind != "straight" && s.kind != "support"')]:
        bad(condition+f' && ({length} < r.min_length || {length} > ({diameter})*(({diameter}) <= r.small_limit ? r.small_factor : r.large_factor))')
    bad(k('X')+' && fG < r.min_length')
    def rename(x):
        if isinstance(x,str): return '${code}' if x=='Part' else x
        if isinstance(x,list):return [rename(y) for y in x]
        if isinstance(x,dict):return {k:rename(y) for k,y in x.items()}
        return x
    steps=[dict(command=c,params=rename(p),**({'when':sw+' > 0'} if sw else {})) for sw,c,p in geo.plan()]
    steps += [dict(command='component.metadata.set',params=dict(component='${code}',part_number='${code}',description='${desc}',material='${s.material}')),
              dict(command='document.metadata.set',params=dict(values=dict(part_number='${code}',description='${desc}')))]
    return {'package':dict(grammar=dict(alternatives=grammar,refuse=sh.MESSAGE),tables=tables,defaults=defaults,lookups=lookups,vars=vs,rules=rules,steps=steps,insert={'component':'${code}'}),
            'dimension_vars':['L','main_d','main_l']}

def sweep(rng,n):
    # Catalogue boundaries and malformed fields, beyond the per-code fixtures.
    out=[]
    for typ in ('C-MTSR','C-MTSTL'):
        for d in (8,10,12,14,16,20,22,25):
            for length in (49,50,79,80,100,150,500,1000,1200,1201):out.append(f'{typ}{d}-{length}')
    return out

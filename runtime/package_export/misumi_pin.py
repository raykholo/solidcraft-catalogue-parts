"""Declarative package export shared by the MISUMI locating-pin families."""
from collections import defaultdict
import json
from vendors.misumi.pin.shared import pin
from vendors.misumi.pin.shared.parametric import sample
from vendors.misumi.pin.shared.expressions import Expression, Functions
from . import table

def describe(gen):
    cat=pin.Catalogue(gen.dir); rows=list(cat.rows.values());dims=pin.DIMENSIONS
    orders=defaultdict(list)
    for row in rows:orders[row['order']].append(row['key'])
    alternatives=[]
    for order,keys in orders.items():
        names=order.split('|') if order else []
        fields=['P' if x=='number' else 'L' if x=='length' else x for x in names]
        missing={f'i{n}':-1 for n in dims if n not in fields}
        missing['position']='X'
        tokens=[{'optional':[{'lit':'~'}],'default':missing},{'field':'key','enum':keys}]
        for name,field in zip(names,fields):
            if name=='position':
                tokens += [{'lit':'-'},{'field':'position','enum':['X','Y']}]
                continue
            tokens.append({'lit':'-'+('' if name in ('number','length') else name)})
            tokens.append({'field':'i'+field,'decimal':{'min':0,'digits':6}})
        alternatives.append(tokens)
    # Normalize repeated material/tolerance choices away from geometry. This
    # retains catalogue row citations while respecting package row/size limits.
    metadata_names=['material','surface','hardness','dtol','ptol']
    ignored={'key','prefix','size',*metadata_names}
    signatures={};spec_rows=[];relations=[];metadata={}
    for row in rows:
        signature=tuple(sorted((k,v) for k,v in row.items() if k not in ignored))
        if signature not in signatures:
            signatures[signature]=str(len(signatures));spec_rows.append(dict(row,spec_id=signatures[signature]))
        sid=signatures[signature];mid=row['prefix']
        metadata[mid]=[mid,*[row[n] for n in metadata_names],row['source'],row['page'],row['status']]
        relations.append([row['key'],sid,mid,row['source'],row['page'],row['status']])
    relation_header=['key','spec_id','meta_id','source','page','status']
    fixed=['spec_id',*dims,'tip','mount','head','shape','source','page','status','tip_min','C_short']
    tables={
        'rows':table({n:'text' for n in relation_header},['key'],relation_header,relations),
        'specs':table({k:'number' if k in dims or k in ('tip_min','C_short') else 'text' for k in fixed},['spec_id'],fixed,
            [[float(r.get(k) or 0) if k in dims or k in ('tip_min','C_short') else r.get(k,'') for k in fixed] for r in spec_rows]),
        'metadata':table({k:'text' for k in ['meta_id',*metadata_names,'source','page','status']},['meta_id'],['meta_id',*metadata_names,'source','page','status'],list(metadata.values()))}
    lookups=[{'table':'rows','as':'link','key':{'key':'key'},'missing':'Unsupported catalogue type, shape, tolerance or size combination'},
             {'table':'specs','as':'s','key':{'spec_id':'link.spec_id'}},
             {'table':'metadata','as':'meta','key':{'meta_id':'link.meta_id'}}]
    variables=[{'name':'code','expr':'code_in'}]+[{'name':n,'expr':'position == "Y" ? 1 : 0' if n=='fixing' else 'L<D && s.C_short>0 ? s.C_short : (iC>=0 ? iC : s.C)' if n=='C' else 's.mount == "threaded-hex" ? M*s.thread_ratio : (iML>=0 ? iML : s.ML)' if n=='ML' else f'i{n} >= 0 ? i{n} : s.{n}'} for n in dims]
    rules=[]
    for n in dims:
        header=['spec_id','lo','hi','bounded','step','choices','source','page','status']
        values=[]
        for r in spec_rows:
            choices=r.get(n+'_values') or (r.get('length_values') if n=='L' else '') or ''
            values.append([r['spec_id'],float(r.get(n+'_min') or 0),float(r.get(n+'_max') or 0),int(bool(r.get(n+'_max'))),float(r.get(n+'_step') or 0),choices.replace('|',' '),r['source'],r['page'],r['status']])
        name='limit_'+n
        tables[name]=table({'spec_id':'text','lo':'number','hi':'number','bounded':'number','step':'number','choices':'list','source':'text','page':'text','status':'text'},['spec_id'],header,values)
        lookups.append({'table':name,'as':'q'+n,'key':{'spec_id':'link.spec_id'}})
        rules += [{'when':f'i{n} >= 0 && len(q{n}.choices) > 0 && !in(concat("", {n}), q{n}.choices)','refuse':n+' is not a listed catalogue choice'},
                  {'when':f'i{n} >= 0 && len(q{n}.choices) == 0 && ({n}<q{n}.lo || (q{n}.bounded>0 && {n}>q{n}.hi))','refuse':n+' is outside the catalogue range'},
                  {'when':f'i{n} >= 0 && len(q{n}.choices) == 0 && q{n}.step > 0 && abs({n}/q{n}.step-round({n}/q{n}.step)) > 0.000001','refuse':n+' must use the catalogue increment'}]
    rules += [{'when':'s.tip == "taper" && E>0 && P-2*E*tan(A)<s.tip_min','refuse':'P - 2 E tan A must be at least 0.73 mm'},
              {'when':'s.tip == "cap" && R<P/2','refuse':'R must be at least P/2'},
              {'when':'s.tip == "round-cone" && R>P/2','refuse':'R must be at most P/2'},
              {'when':'s.tip == "truncated" && G>P','refuse':'G must be at most P'},
              {'when':'s.mount == "screw-z" && G>=P','refuse':'G must be smaller than P'}]
    if rows[0].get('radius_bands'):
        bands=[x.split(':') for x in rows[0]['radius_bands'].split(';')]
        header=['band','emin','emax','radii','source','page','status']
        tables['radius_bands']=table({'band':'text','emin':'number','emax':'number','radii':'list','source':'text','page':'text','status':'text'},['band'],header,
            [[str(i),float(b[2]),float(b[3]),b[4].replace('|',' '),rows[0]['source'],rows[0]['page'],'published'] for i,b in enumerate(bands)])
        band_expression='"'+str(len(bands)-1)+'"'
        for i in reversed(range(len(bands)-1)):
            band_expression='iP <= '+bands[i][1]+' ? "'+str(i)+'" : ('+band_expression+')'
        defaults={'radius_band':band_expression}
        lookups.append({'table':'radius_bands','as':'rb','key':{'band':'radius_band'}})
        rules.append({'when':'E<rb.emin || E>rb.emax || !in(concat("",R),rb.radii)','refuse':'E and R must satisfy the P-dependent catalogue table'})
    else:defaults={}
    # Symbolic profile templates preserve the Python construction rather than
    # embedding a prebuilt solid or a finite list of configurable codes.
    groups={}
    for row in rows:
        s=cat.parse(sample(row));key=(row['tip'],row['mount'],row['head'],row['shape'],s.C>0,s.L>0,s.T>0,s.M>=6)
        groups.setdefault(key,s)
    def encode(value):
        if isinstance(value,Expression):return '${'+value.text+'}'
        if isinstance(value,dict):return {k:encode(v) for k,v in value.items()}
        if isinstance(value,list):return [encode(v) for v in value]
        if isinstance(value,tuple):return [encode(v) for v in value]
        return value
    steps=[];original=pin.math
    for key,s in groups.items():
        part=pin.Pin('${code}',s.row,{n:Expression(n,s.values[n]) for n in dims},gen.dir)
        pin.math=Functions()
        try:cmds=pin.commands(part)
        finally:pin.math=original
        cond=' && '.join('s.'+n+' == "'+s.row[n]+'"' for n in ['tip','mount','head','shape'])
        cond+=' && '+('M>=6' if s.M>=6 else 'M<6')+' && '+('C>0' if s.C else 'C==0')+' && '+('L>0' if s.L else 'L==0')+' && '+('T>0' if s.T else 'T==0')
        for cmd in cmds:
            if cmd['command'] in ('component.create','component.metadata.set','document.metadata.set'):continue
            cmd=encode(cmd);cmd['when']=cond
            if cmd['command']=='solid.hole':cmd['params']['thread']='M${M}'
            if cmd['command']=='solid.thread':cmd['params']['designation']='M${M}'
            steps.append(cmd)
    # Factor identical command templates across the Cartesian topology choices.
    # This preserves every predicate while keeping the package's step budget.
    merged={}
    for step in steps:
        signature=json.dumps({k:v for k,v in step.items() if k!='when'},sort_keys=True)
        merged.setdefault(signature,[]).append(step['when'].split(' && '))
    factored=[]
    for signature,terms in merged.items():
        terms=list(dict.fromkeys(frozenset(t) for t in terms))
        categorical={name:{'s.'+name+' == "'+r[name]+'"' for r in rows} for name in ('tip','mount','head','shape')}
        changed=True
        while changed:
            changed=False
            for name,choices in categorical.items():
                buckets={}
                for term in terms:
                    selected=term & choices
                    if selected:buckets.setdefault(term-choices,set()).update(selected)
                full=next((rest for rest,seen in buckets.items() if seen==choices),None)
                if full is not None:
                    terms=[t for t in terms if t-choices!=full or not t&choices]+[full]
                    changed=True;break
            if changed:continue
            for a in list(terms):
                for b in list(terms):
                    if a==b:continue
                    da,db=a-b,b-a
                    if len(da)==len(db)==1:
                        x,y=next(iter(da)),next(iter(db))
                        complements=[('C>0','C==0'),('L>0','L==0'),('T>0','T==0'),('M>=6','M<6')]
                        if (x,y) in complements or (y,x) in complements:
                            terms.remove(a);terms.remove(b);terms.append(a&b);changed=True;break
                if changed:break
        command=json.loads(signature)
        command['when']=' || '.join('('+' && '.join(sorted(t))+')' if t else 'true' for t in dict.fromkeys(terms))
        factored.append(command)
    steps=factored
    description='MISUMI catalogue locating pin ${code}; D${D}; P${P}; L${L}; B${B}; ${meta.material}; ${meta.surface}; ${meta.hardness}; D tolerance ${meta.dtol}; P tolerance ${meta.ptol}'
    steps += [{'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':description,'material':'${meta.material}'}},
              {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':description}}}]
    return {'package':{'grammar':{'alternatives':alternatives,'refuse':'Expected a catalogue prefix, size and ordered dimension options'},'tables':tables,'defaults':defaults,'lookups':lookups,'vars':variables,'rules':rules,'steps':steps,'insert':{'component':'${code}'},
        'x-parametric':{'manifest':str(gen.dir.relative_to(gen.dir.parents[3])/'parametric/pin/generator.toml'),'resolver':'generator.rhai','model':'pin.sc'}},'dimension_vars':list(dims)}

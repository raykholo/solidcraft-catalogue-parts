"""Camcar metric socket screws as a table-driven v1 generator package.

Export remains subject to the repository's Checked guarantee gate. No dummy
SolidCraft results or lower guarantee level are introduced for a new generator.
"""
import importlib
from . import table


def code_with_options(code,opts):
    if opts:raise ValueError('Camcar metric screws have no command-line options')
    return code.strip().upper()


def describe(gen):
    s=gen.module('screw')
    pf=importlib.import_module('.'.join(gen.dir.relative_to(__import__('runtime.registry',fromlist=['ROOT']).ROOT).parts)+'.parametric.pkgfiles')
    parts=list(s.all_parts());names=list(s.parameters(parts[0]));rows=[];aliases=[]
    for b in parts:
        rows.append([b.canonical.upper(),pf.variant(b)[0],b.drive,b.designation,s.TITLE[b.family],b.point or 'none',str(pf.variant(b)[2])]+list(s.parameters(b).values()))
        # The package matches input exactly (no case folding): each code as written and in capitals, and the catalogue title.
        for code in dict.fromkeys((b.canonical,b.canonical.upper(),pf.alias(b))):aliases.append([code,b.canonical.upper()])
    cols=['key','style','drive','designation','title','point','full']+names
    types={k:('number' if k in names else 'text') for k in cols}
    tables={'configurations':table(types,['key'],cols,rows),
            'aliases':table({'input':'text','key':'text'},['input'],['input','key'],aliases)}
    # Preserve the cited source tables alongside derived geometry selections.
    import csv
    for f in sorted((gen.dir/'data').glob('*.csv')):
        rs=list(csv.DictReader(f.open()));header=list(rs[0])
        tables['source_'+f.stem.replace('-','_')]=table({k:'text' for k in header},header[:1],header,[[r[k] for k in header] for r in rs])
    # Multi-key source tables are evidence, not lookups; use a generated row key
    # so repeated diameters or family names do not collide in the package index.
    for name,t in list(tables.items()):
        if not name.startswith('source_'):continue
        import io
        rs=list(csv.reader(io.StringIO(t['csv'])))
        tables[name]=table({'row':'text',**t['columns']},['row'],['row']+rs[0],[[str(i)]+r for i,r in enumerate(rs[1:])])
    steps=[]
    for style,drive,full in pf.variants():
        V={k:'s.'+k for k in names}
        commands=s.geometry(style,drive,V,'${code}',fully_threaded=full)
        def wrap(v):
            if isinstance(v,list):return [wrap(x) for x in v]
            if isinstance(v,dict):return {k:wrap(x) for k,x in v.items()}
            return '${'+v+'}' if isinstance(v,str) and 's.' in v and '${' not in v else v
        for command in commands:
            steps.append(dict(command,params=wrap(command['params']),when=f's.style == "{style}" && s.drive == "{drive}" && s.full == "{full}"'))
    # Cosmetic thread face coordinates match Python's choice inside the flank.
    steps += [{'command':'solid.thread','params':{'face':['${xface}','${s.Dt / 2}',0],
        'designation':'${s.designation}','extent':'length','length':'${s.tl}','from':['${xstart}','${s.Dt / 2}',0],'name':'M-profile cosmetic thread'}},
        {'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${desc}','material':'Alloy steel'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${desc}'}}}]
    return {'package':{'grammar':{'alternatives':[[{'field':'input','enum':[a[0] for a in aliases]}]],'refuse':s.ERROR},
        'tables':tables,'lookups':[{'table':'aliases','as':'a','key':{'input':'input'},'missing':s.ERROR},
                                {'table':'configurations','as':'s','key':{'key':'a.key'},'missing':s.ERROR}],
        'vars':[{'name':'xstart','expr':'s.style == "set-I" || s.style == "set-III" ? max(s.cup_bevel, s.cup / 2) : 0'}, {'name':'code','expr':'input'},
                {'name':'drive_text','expr':'s.drive == "HEX" ? "Hex" : "TORX PLUS"'},
                {'name':'point_text','expr':'s.point == "none" ? "" : concat(", cup point Type ", s.point)'},
                {'name':'desc','expr':'concat("STANLEY Engineered Fastening (Camcar) ", s.title, ", M", s.D, " x ", s.L, " mm, ", drive_text, " drive", point_text, ". Catalogue nominal envelope; cosmetic M-profile thread. Recess lobes, button crown, fillets, bevels and cup interior are appearance, approximate.")'},
                {'name':'xface','expr':'s.style == "set-I" || s.style == "set-III" ? (max(s.cup_bevel, s.cup / 2) + s.L - s.T) / 2 : s.tl / 2'}],
        'steps':steps,'insert':{'component':'${code}'}},'dimension_vars':[]}


def sweep(rng,n):
    from runtime.registry import ROOT,Generator
    s=Generator(ROOT/'vendors/camcar/socket/screws-metric').module('screw')
    return [b.canonical.upper() for b in s.all_parts()]

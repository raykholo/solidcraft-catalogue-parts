"""MISUMI timing pulleys in the declarative v1 package format.

The same derived catalogue tables feed the v2 resolver. The publish gate stays
in export(): an unchecked generator cannot acquire a published package badge.
"""
from . import table


def describe(gen):
    p, model, catalog = (gen.module(n) for n in ('pulley', 'model', 'catalog'))
    derived = catalog.tables()
    tables = {}
    unused = {'pitch', 'groove'}
    computed_geometry = {'teeth', 'shoulder', 'hubbed', 'flange_right', 'length', 'tap_radius'}
    computed_state = {'bore', 'keyed', 'keyless', 'collared'}
    for name, rows in derived.items():
        header = list(rows[0])
        if name == 'geometry':
            # Bore-state columns are supplied by the separate b lookup. Keeping
            # thousands of unused copies would exceed the package size budget.
            header = [k for k in header if k not in set(catalog.STATE) | unused | computed_geometry]
        if name == 'bores':
            header = [k for k in header if k not in computed_state]
        columns = {k: 'number' if isinstance(rows[0][k], (float, int)) else 'text' for k in header}
        list_columns = {'allowed', 'exceptional', 'codes'}
        for key in list_columns & columns.keys():
            columns[key] = 'list'
        values = [[str(r[k]).replace('|', ' ') if k in list_columns else r[k] for k in header] for r in rows]
        tables[name] = table(columns, ['key'], header, values)
    types = sorted({r['types'] for r in p.table('types')})
    profiles = sorted(p.DETAILS, key=len, reverse=True)
    widths = sorted({w for _, w in p.WIDTHS})
    grammar = [{'field':'type', 'enum':types}, {'field':'n', 'int':{'min':min(n for _, n in p.DIAMETERS), 'max':max(n for _, n in p.DIAMETERS)}},
               {'field':'profile', 'enum':profiles}, {'field':'width', 'enum':widths}, {'lit':'-'},
               {'field':'shape', 'enum':['A','B','K','E','F']}, {'lit':'-'},
               {'optional':[{'field':'spec', 'enum':['H','P','NK','N']}], 'default':{'spec':''}},
               {'field':'d', 'decimal':{'min':0, 'max':999, 'digits':3}}]
    # Family classification is ordering syntax, not dimensional data. Valid type
    # and profile combinations are still checked by the catalogue type lookup.
    defaults = {
        'family':'type == "E-HHAA" ? "HHAA" : type == "E-HHTA" ? "HHTA" : (type == "E-HTLA" || type == "E-HTLK" || type == "E-HTPL" || type == "E-HTLG") ? "HTL" : "standard"',
        'type_key':'concat(type,"/",profile)',
        'geometry_key':'concat(family,"/",profile,"/",width,"/",shape,"/",n)',
    }
    no_taps = []
    for profile, row in p.DETAILS.items():
        if row['no_n_taps'] == '1':
            no_taps.append(f'(profile == "{profile}" && shape == "A")')
        if profile == 'XL':
            no_taps.append(f'(profile == "{profile}" && shape == "A" && width == "{row["p_exception_width"]}" && n <= {row["p_exception_teeth"]})')
    defaults['tapless_key'] = '('+' || '.join(no_taps)+') ? 1 : 0'
    exceptions = [f'(profile == "{pr}" && width == "{r["p_exception_width"]}")' for pr,r in p.DETAILS.items() if r['p_exception_width']]
    defaults['availability_width'] = '(family != "standard" || (spec == "P" && shape == "A" && ('+' || '.join(exceptions)+'))) ? width : "-"'
    defaults['availability_key'] = 'concat(family,"/",profile,"/",availability_width,"/",shape,"/",n,"/",spec)'
    defaults['bore_key'] = 'family == "standard" ? concat(family,"/",profile,"/",spec,"/",d,"/",tapless_key) : concat(family,"/",profile,"/",width,"/",shape,"/",spec,"/",d,"/",tapless_key)'
    defaults['special_key'] = '"codes"'
    lookups = [{'table':name, 'as':alias, 'key':{'key':key}, 'missing':p.ERROR} for name, alias, key in
               [('types','t','type_key'), ('geometry','g','geometry_key'), ('availability','av','availability_key'), ('bores','b','bore_key'), ('special','sp','special_key')]]
    names = [k for k in derived['geometry'][0] if k not in ('key','source','page','status')]
    variables = [{'name':name, 'expr':('b.' if name in catalog.STATE else 'g.')+name} for name in names if name not in unused]
    expressions = {'teeth':'n', 'shoulder':'(g.w-g.a)/2',
                   'hubbed':'(shape == "B" || shape == "K") ? 1 : 0',
                   'flange_right':'shape == "K" ? 0 : 1',
                   'length':'(shape == "B" || shape == "K") ? g.hub_start+g.hub : g.w',
                   'tap_radius':'(shape == "B" || shape == "K") ? g.hub_d/2 : g.od/2',
                   'bore':'d', 'keyed':'(spec == "N" || spec == "NK") ? 1 : 0',
                   'keyless':'family == "standard" ? 0 : 1', 'collared':'family == "HHAA" ? 1 : 0',
                   'hub_d':'(shape == "B" || shape == "K") ? g.hub_d : d'}
    for variable in variables:
        if variable['name'] in expressions:
            variable['expr'] = expressions[variable['name']]
    variables += [{'name':name, 'expr':expression} for name,expression,_ in model.DERIVED]
    variables += [{'name':'code','expr':'concat(type,n,profile,width,"-",shape,"-",spec,d)'},
                  {'name':'material','expr':'concat(t.material,"; ",t.surface)'},
                  {'name':'description','expr':'concat("MISUMI Economy timing pulley ",code,"; ",n," teeth; pitch diameter ",pd," mm; outside diameter ",od," mm; bore ",bore," mm H7; ",t.material,"; ",t.surface,". Nominal catalogue dimensions. Rolled tooth flank, flange slope, tap depth and keyless taper (appearance, approximate).")'}]
    import re
    expression_names = set(names) | {n for n,_,_ in model.DERIVED}
    tokens = re.compile(r'\b('+'|'.join(re.escape(n) for n in expression_names)+r')\b')
    identifiers = re.compile(r'[A-Za-z_][A-Za-z_0-9]*')
    def convert(value):
        if isinstance(value, dict): return {k:convert(v) for k,v in value.items()}
        if isinstance(value, list): return [convert(v) for v in value]
        if isinstance(value, str) and tokens.search(value) and set(identifiers.findall(value)) <= expression_names | {'sin','cos','tan','sqrt','min','max'}:
            return '${'+value+'}'
        return value
    steps = [{'command':'component.create','params':{'name':'${code}'}}]
    groups = list(model.units())
    for feature_names, cmds, condition in groups:
        if condition.startswith('tooth:'):
            continue
        when = None
        if condition.startswith('tap:'): when = 'tap == '+condition.split(':')[1]
        elif condition != 'always': when = condition+' != 0'
        for cmd in cmds:
            step = {'command':cmd['command'], 'params':convert(cmd['params'])}
            if when: step['when'] = when
            steps.append(step)
    # One sketch with all disjoint grooves is the v1 equivalent of the v2
    # alternative features. This avoids a package extension for command groups.
    # It is placed after the other solid operations; every cut targets Pulley.
    repeat = {'var':'i','count':'teeth','max':max(n for _,n in p.DIAMETERS)}
    def rotate(point):
        x,y = point
        return ['${('+x+')*cos(i*360/teeth)-('+y+')*sin(i*360/teeth)}',
                '${('+x+')*sin(i*360/teeth)+('+y+')*cos(i*360/teeth)}']
    for curved in (False,True):
        when = 'curved != 0' if curved else 'curved == 0'
        def add(command, params, repeated=False):
            step = {'command':command,'params':params,'when':when}
            if repeated: step['repeat'] = repeat
            steps.append(step)
        bottom,upper = model.groove_points(curved)
        add('sketch.create', {'plane':{'origin':[0,0,'${shoulder}'],'x_dir':[1,0,0],'y_dir':[0,1,0]},
                             'name':('Curved' if curved else 'Straight')+' rack rolling (appearance, approximate)'})
        add('sketch.line', {'points':[rotate(x) for x in bottom]}, True)
        if curved:
            add('sketch.line', {'points':[rotate(x) for x in upper]}, True)
            add('sketch.arc.three_point', {'start':rotate(bottom[1]),'through':rotate(['arc_x','arc_y']),'end':rotate(upper[0])}, True)
            add('sketch.arc.three_point', {'start':rotate(upper[-1]),'through':rotate(['-arc_x','arc_y']),'end':rotate(bottom[0])}, True)
        else:
            add('sketch.line', {'points':[rotate(bottom[1]),rotate(upper[0])]}, True)
            add('sketch.line', {'points':[rotate(x) for x in upper]}, True)
            add('sketch.line', {'points':[rotate(upper[-1]),rotate(bottom[0])]}, True)
        add('sketch.fillet', {'points':['l${i+1}.start','l${i+1}.end'],'radius':'${root_r}'}, True)
        points = (['l${teeth+5*i+1}.start','l${teeth+5*i+5}.end'] if curved else
                  ['l${teeth+i+1}.end','l${2*teeth+5*i+5}.end'])
        add('sketch.fillet', {'points':points,'radius':'${tip_r}'}, True)
        add('sketch.finish', {})
        add('solid.extrude', {'distance':'${a}','operation':'cut','targets':[model.BODY],
                              'name':'Rack rolling (appearance, approximate)'})
    steps += [{'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${description}','material':'${material}'}},
              {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${description}'}}}]
    return {'dimension_vars':['od', 'bore'], 'package':{'grammar':{'alternatives':[grammar], 'refuse':p.ERROR},
            'tables':tables, 'defaults':defaults, 'lookups':lookups, 'vars':variables,
            'rules':[{'when':'!in(concat(d),av.allowed) || code != code_in || (in(concat(d),av.exceptional) && !in(code,sp.codes))','refuse':p.ERROR}],
            'steps':steps, 'insert':{'component':'${code}'}}}

"""Finite fixed-length pin package; the catalogue lists every complete code."""
from . import table,pts

def describe(gen):
    mod=gen.module('pin');rows=[]
    for code,r in mod.ROWS.items():
        part=mod.parse(code);rows.append([code,r['D'],r['L'],pts(mod.profile(r)),part.description,'S1','10-005','labelled'])
    columns={'code':'text','D':'number','L':'number','profile':'points','description':'text','source':'text','page':'text','status':'text'}
    return {'package':{'grammar':{'alternatives':[[{'field':'code','enum':list(mod.ROWS)}]],'refuse':'Unsupported pin code: select a catalogue type, diameter and fixed length; alterations are not offered'},'tables':{'sizes':table(columns,['code'],list(columns),rows)},'lookups':[{'table':'sizes','as':'r','key':{'code':'code'}}],'vars':[{'name':'D','expr':'r.D'},{'name':'L','expr':'r.L'}],'steps':[
        {'command':'sketch.create','params':{'plane':'XY','name':'Catalogue profile'}},
        {'command':'sketch.line','params':{'points':'${r.profile}','closed':True}},
        {'command':'sketch.finish','params':{}},
        {'command':'solid.revolve','params':{'axis':'x','name':'Pin','body_name':'${code}'}},
        {'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${r.description}','material':'S45C equivalent; black oxide film'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${r.description}'}}}], 'insert':{'component':'${code}'}},'dimension_vars':['D','L']}

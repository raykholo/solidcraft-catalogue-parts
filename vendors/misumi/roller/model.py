"""Table-driven native roller recipes shared by the MISUMI roller families.

Recipes contain only dimensions derived from the cited CSV row. This module
contains no catalogue sizes. Cosmetic details are named in each manifest.
"""
from dataclasses import dataclass
from copy import deepcopy
from pathlib import Path
import json
from runtime.table import read_csv

MESSAGE = 'Unsupported catalogue code or option; select a listed catalogue combination'

@dataclass
class Roller:
    code: str
    row: dict
    @property
    def description(self):
        return self.row['description']
    @property
    def material(self):
        return self.row['material']

def table(folder):
    return {r['code']:r for r in read_csv(Path(folder)/'data/sizes.csv')}

def parse(code, rows):
    code=code.strip().upper()
    if code not in rows: raise ValueError(MESSAGE)
    return Roller(code,rows[code])

def commands(part):
    props=dict(part_number=part.code,description=part.description,material=part.material)
    return ([dict(command='component.create',params=dict(name='Roller'))]
            + deepcopy(json.loads(part.row['recipe']))
            + [dict(command='component.metadata.set',params=dict(component='Roller',**props)),
               dict(command='document.metadata.set',params=dict(values=props))])

def signature(recipe):
    """Group the same feature topology; dimensions become configuration parameters."""
    def shape(v):
        if isinstance(v,(float,int)): return '#'
        if isinstance(v,list): return [shape(x) for x in v]
        if isinstance(v,dict): return {k:shape(x) for k,x in v.items()}
        return v
    return json.dumps(shape(recipe),sort_keys=True)

def parameterize(recipe,prefix):
    """Return native commands plus numeric columns, preserving literal thread picks.

    A thread's literal face reference is selected on the seed row and follows its
    supporting face when the profile parameters change, as in the collar form.
    """
    columns={}; count=0
    def walk(v):
        nonlocal count
        if isinstance(v,(int,float)):
            name=f'{prefix}v{count}'; count+=1; columns[name]=v
            return name
        if isinstance(v,list): return [walk(x) for x in v]
        if isinstance(v,dict): return {k:walk(x) for k,x in v.items()}
        return v
    result=[]
    for c in recipe:
        cmd=c['command']; p=deepcopy(c['params'])
        if cmd=='sketch.create' and isinstance(p.get('plane'),dict): p['plane']['origin']=walk(p['plane']['origin'])
        elif cmd=='solid.extrude': p['distance']=walk(p['distance'])
        elif cmd=='sketch.line': p['points']=walk(p['points'])
        elif cmd=='solid.box':
            for k in ['length','width','height','corner']: p[k]=walk(p[k])
        elif cmd=='solid.hole': p['position']=walk(p['position'])
        elif cmd=='solid.thread': p['length']=walk(p['length'])
        result.append(dict(command=cmd,params=p))
    return result,columns

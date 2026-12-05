"""Separator dimensions only where printed; undimensioned variants are appearance."""
import csv
from pathlib import Path
from dataclasses import dataclass

@dataclass
class Separator:
    code: str
    row: dict
    @property
    def description(self): return 'MISUMI cable carrier separator (appearance, approximate)'

def table():
    folder=Path(__file__).resolve().parents[1]/'data'
    with (folder/'compatibility.csv').open() as f:
        heights={r['code']:float(r['carrier_height']) for r in csv.DictReader(f)}
    with (folder/'separators.csv').open() as f: rows=list(csv.DictReader(f))
    for r in rows:
        r['dimensioned']=bool(r['height'])
        # These defaults for undimensioned models are appearance only.
        r['height']=float(r['height']) if r['height'] else heights[r['code']]
        r['thickness']=float(r['thickness'] or 2)
        r['foot_width']=float(r['foot_width'] or 10)
    return {r['code']:r for r in rows}

def parse_build(code):
    r=table().get(code.strip().upper())
    if r is None: raise ValueError('Unsupported separator type or option')
    p=Separator(r['code'],r)
    cmds=[{'command':'component.create','params':{'name':p.code}},
          {'command':'solid.box','params':{'length':r['foot_width'],'width':r['thickness'],'height':r['height'],'name':'Separator (appearance, approximate)','body_name':'Separator (appearance, approximate)'}},
          {'command':'component.metadata.set','params':{'component':p.code,'part_number':p.code,'description':p.description,'material':'PA'}}]
    return p,cmds

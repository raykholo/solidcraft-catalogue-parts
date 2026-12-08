"""Catalogue-driven mounting geometry; internals omitted (appearance, approximate)."""
import csv, math
from pathlib import Path
from types import SimpleNamespace
DATA=Path(__file__).resolve().parents[1]/'data'/'sizes.csv'
def rows():
    out=[]
    for r in csv.DictReader(DATA.open()):
        for k,v in list(r.items()):
            try: r[k]=float(v)
            except ValueError: pass
        out.append(r)
    return out
def support(r):
    part = SimpleNamespace(**r)
    part.description = description(part)
    return part
def parse(code):
    code=code.strip().upper()
    for r in rows():
        if r['code']==code: return support(r)
    raise ValueError('Unsupported catalogue size or option; use a listed ordering code')
def description(b): return b.code+'; catalogue mounting geometry; internals omitted (appearance, approximate)'
def geometry(b, symbolic=False):
    c=[]
    def add(cmd,**p): c.append(dict(command=cmd,params=p))
    def ring(name,x,length,bore,od,kind='plain'):
        # Coordinates are expressions in the parametric model, numeric in Python.
        if symbolic:
            x=str(x); length=str(length); bore=str(bore); od=str(od)
            start=x; end=f'({x})+({length})'; lo=f'({bore})/2'; hi=f'({od})/2'
        else: start=x; end=x+length; lo=bore/2; hi=od/2
        pts=[[start,lo],[end,lo],[end,hi]]
        if kind=='V':
            if symbolic: pts += [['B/2+(D-root)/2','D/2'],['B/2','root/2'],['B/2-(D-root)/2','D/2']]
            else: pts += [[b.B/2+(b.D-b.root)/2,b.D/2],[b.B/2,b.root/2],[b.B/2-(b.D-b.root)/2,b.D/2]]
        if kind=='U':
            e='sqrt(radius*radius-((root/2+radius)-D/2)*((root/2+radius)-D/2))' if symbolic else math.sqrt(b.radius**2-(b.root/2+b.radius-b.D/2)**2)
            right=['B/2+('+e+')','D/2'] if symbolic else [b.B/2+e,b.D/2]
            left=['B/2-('+e+')','D/2'] if symbolic else [b.B/2-e,b.D/2]
            through=['B/2','root/2'] if symbolic else [b.B/2,b.root/2]
            pts.append(right)
        pts.append([start,hi]) if kind!='U' else None
        add('sketch.create',plane='XY',name=name+' profile')
        add('sketch.line',points=pts,closed=kind!='U')
        if kind=='U':
            add('sketch.arc.three_point',start=right,through=through,end=left)
            add('sketch.line',points=[left,[start,hi],[start,lo]])
        add('sketch.finish')
        add('solid.revolve',axis='x',name=name,body_name=name)
    v=lambda k: k if symbolic else getattr(b,k)
    if b.kind=='needle':
        ring('Lower thrust ring',0,v('B1'),v('d1'),v('D1'))
        ring('Retainer envelope (appearance, approximate)',v('B1'),v('B'),v('d'),v('D'))
        ring('Upper thrust ring','B1+B' if symbolic else b.B1+b.B,v('B1'),v('d1'),v('D1'))
    elif b.kind=='thrust':
        ring('Shaft washer (appearance, approximate)',0,'B/3' if symbolic else b.B/3,v('d'),v('D'))
        ring('Rolling assembly envelope (appearance, approximate)','B/3' if symbolic else b.B/3,'B/3' if symbolic else b.B/3,v('D1'),v('D'))
        ring('Housing washer (appearance, approximate)','2*B/3' if symbolic else 2*b.B/3,'B/3' if symbolic else b.B/3,v('D1'),v('D'))
    else: ring('Bearing envelope (appearance, approximate)',0,'B*count' if symbolic and hasattr(b,'count') else b.B*getattr(b,'count',1) if not symbolic else 'B',v('d'),v('D'),b.kind)
    return c
def commands(b):
    return [dict(command='component.create',params=dict(name=b.code))]+geometry(b)+[
      dict(command='component.metadata.set',params=dict(component=b.code,part_number=b.code,description=description(b),material='Steel')),
      dict(command='document.metadata.set',params=dict(values=dict(part_number=b.code,description=description(b))))]
def parse_build(code):
    b=parse(code); return b,commands(b)

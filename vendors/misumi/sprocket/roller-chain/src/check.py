"""Measure every applicable catalogue row through the selected code."""
from runtime.check import Rows, run_measure, cyl_groups
from runtime.sc import slug
from .chain import CHAINS

def check(e, sc, out):
    r=e.spec
    cmds=[{'command':'inspect.measure','params':{}},
          {'command':'model.faces','params':{'body':'Roller 1'+(' (appearance, approximate)' if e.number in ('50','60') else '')}},
          {'command':'model.faces','params':{'body':'Pin 1'+(' (appearance, approximate)' if e.number in ('50','60') else '')}}]
    m,rf,pf=run_measure(sc,cmds,out,slug(e.code))
    R=Rows(); src=r['source']+' '+r['page']
    bodies=m['bodies']
    def body(prefix): return next((b for b in bodies if b.get('name')==prefix), None)
    def extent(b,axis):
        return b['bbox']['max'][axis]-b['bbox']['min'][axis] if b else None
    def dim(label,expected,b,axis): R.num(label,expected,extent(b,axis),.01,src)
    roller=body('Roller 1'); pin=body('Pin 1')
    if e.number not in ('50','60'):
        attachment_src = src
        base = CHAINS[e.number]
        src = base['source']+' '+base['page']
        dim('roller diameter',r['roller'],roller,0)
        dim('minimum inner width',r['inner'],roller,2)
        dim('pin diameter',r['pin'],pin,0)
        dim('plate height',r['height'],body('Plate 1 1 (appearance, approximate)'),1)
        src = attachment_src
    pin=pin or body('Pin 1 (appearance, approximate)')
    dim('pin L1 + L2',r['L1']+r['L2'],pin,2)
    R.num('pin projection L1',r['L1'],-pin['bbox']['min'][2] if pin else None,.01,src)
    if not e.kind.startswith('joint'):
        # Second seed and final-copy bounds test both pitch and requested repetition.
        second=body('Pin 2') or body('Pin 2 (appearance, approximate)')
        R.num('pitch',r['pitch'],(second['bbox']['min'][0]-pin['bbox']['min'][0]) if second and pin else None,.01,src)
        xs=[b['bbox']['max'][0] for b in bodies if b.get('name','').startswith('Pin')]
        R.num('last pin at requested link count', (e.links-1)*r['pitch']+r['pin']/2,max(xs) if xs else None,.01,src)
    if e.kind!='plain':
        dim('slab thickness',r['t'],body('Plate 1 1 (appearance, approximate)'),2)
        for side in ([1,-1] if e.kind.endswith('T') else [1]):
            a=body(f'Attachment {side} (appearance, approximate)')
            dim(f'attachment N {side}',r['N'],a,0)
            dim(f'attachment thickness {side}',r['t'],a,2)
            R.num(f'attachment C {side}',r['C'],
                  2*(a['bbox']['min'][1] if side==1 else -a['bbox']['max'][1]) if a else None,.01,src)
            R.num(f'attachment Y {side}',r['Y'],
                  (a['bbox']['max'][1] if side==1 else -a['bbox']['min'][1]) if a else None,.01,src)
            # Hole diameter is measured from cylindrical faces, independent of body bbox.
            faces=run_measure(sc,[{'command':'model.faces','params':{'body':f'Attachment {side} (appearance, approximate)'}}],out,slug(e.code)+f'-attachment-{side}')[0]
            faces=faces['faces'] if isinstance(faces,dict) else faces[0]['faces']
            holes=cyl_groups(faces).get(round(r['d']/2,3), [])
            R.true(f'attachment hole diameter {side}',bool(holes),src)
            R.num(f'attachment X {side}',r['X'],
                  side*holes[0][0][1] if holes else None,.01,src)
    elif e.number!='16B': dim('plate thickness',r['t'],body('Plate 1 1 (appearance, approximate)'),2)
    R.true('all bodies closed',all(b['closed'] for b in bodies),src)
    return R

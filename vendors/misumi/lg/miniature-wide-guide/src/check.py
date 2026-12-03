"""Check all dimension columns against measured faces, threads and datums.

Only L2's published overall envelope is checked on the end pieces; their
undimensioned cap/channel details are excluded from the guarantee.
"""
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug


def check(s, sc, out):
    prefix = getattr(s, 'body_prefix', '')
    commands = [{'command':'inspect.measure','params':{}},
                {'command':'model.faces','params':{'body':prefix+'Rail'}},
                {'command':'model.threads','params':{}},
                {'command':'component.metadata','params':{'component':s.code}},
                {'command':'document.metadata','params':{}}]
    result = run_measure(sc, commands, out, slug(s.code))
    d=s.d; source=d['source']+' '+d['page']; R=Rows()
    bodies={b['name']:b for b in result[0]['bodies']}
    rail=bodies[prefix+'Rail']['bbox'];block=bodies[prefix+'Block']['bbox']
    faces=result[1]['faces'];threads=[t for t in result[2]['threads'] if t['body']==prefix+'Block']
    def num(label,want,got):R.num(label,want,got,0.005,source)
    R.eq('one rail, one block and two end pieces',4,len(bodies),source)
    for name in ['Rail','Block']:
        R.true(name+' is closed',bodies[prefix+name]['closed'],source)
    for label,axis,want in [('rail length',0,s.length),('WR',1,d['WR']),('HR',2,d['HR'])]:
        num(label,want,rail['max'][axis]-rail['min'][axis])
    num('rail bottom datum',0,rail['min'][2])
    num('W',d['W'],block['max'][1]-block['min'][1])
    num('L1',d['L1'],block['max'][0]-block['min'][0])
    num('H',d['H'],block['max'][2]-rail['min'][2])
    num('H1',d['H1'],block['min'][2]-rail['min'][2])
    num('N',d['N'],rail['min'][1]-block['min'][1])
    end_bounds=[bodies[prefix+f'End {side} (appearance, approximate)']['bbox'] for side in [-1,1]]
    num('published overall block length L2',d['L2'],end_bounds[1]['max'][0]-end_bounds[0]['min'][0])
    ys=[-d['WB']/2,d['WB']/2] if d['WB'] else [0]
    expected={(round(s.end+i*d['P'],3),round(y,3)) for i in range(s.holes) for y in ys}
    for label,diameter in [('d',d['d']),('D',d['D'])]:
        cylinders=[f['cylinder'] for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-diameter/2)<0.005 and abs(abs(f['cylinder']['axis'][2])-1)<1e-6]
        actual={(round(c['origin'][0],3),round(c['origin'][1],3)) for c in cylinders}
        R.true('rail '+label+' diameters, count and positions',actual==expected,source)
        for c in cylinders:num('rail '+label,diameter,2*c['radius'])
    floors=[f for f in faces if f.get('plane_normal') and abs(f['plane_normal'][2]-1)<1e-6 and abs(f['centroid'][2]-(d['HR']-d['h']))<0.005]
    R.eq('counterbore floors at HR-h',s.holes*len(ys),len(floors),source)
    for f in floors:num('h',d['h'],d['HR']-f['centroid'][2])
    actual_x=sorted({round(f['cylinder']['origin'][0],3) for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-d['d']/2)<0.005})
    if len(actual_x)>=2:
        num('P',d['P'],actual_x[1]-actual_x[0])
        num('E left',s.end,actual_x[0]-rail['min'][0])
        num('E right',s.end,rail['max'][0]-actual_x[-1])
    actual_y=sorted({round(f['cylinder']['origin'][1],3) for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-d['d']/2)<0.005})
    num('WB',d['WB'],actual_y[-1]-actual_y[0] if actual_y else None)
    want={(round(s.length/2+x,3),round(y,3)) for x in ([-d['C']/2,d['C']/2] if d['C'] else [0]) for y in [-d['B']/2,d['B']/2]}
    points={(round(t['axis_point'][0],3),round(t['axis_point'][1],3)) for t in threads}
    R.eq('mounting thread count',len(want),len(threads),source)
    R.true('mounting thread B and C positions',points==want,source)
    for t in threads:
        R.eq('thread designation',d['thread'],t['designation'],source)
        num('thread depth',d['depth'],abs(t['end']-t['start']))
    if points:
        xs=sorted({x for x,y in points}); ty=sorted({y for x,y in points})
        num('B',d['B'],ty[-1]-ty[0]);num('C',d['C'],xs[-1]-xs[0])
        num('B1',d['B1'],ty[0]-block['min'][1])
    R.true('length in catalogue range',d['min_length']<=s.length<=d['max_length'],source)
    # E_threshold encodes the printed final length for two mounting stations.
    R.eq('published mounting-count interval',max(2,(__import__('math').ceil((s.length-d['E_threshold'])/d['P'])+2)),s.holes,source)
    R.eq('part number',s.code,(result[3].get('metadata') or result[3]).get('part_number'),source)
    R.eq('document part number',s.code,find_key(result[4],'part_number'),source)
    return R

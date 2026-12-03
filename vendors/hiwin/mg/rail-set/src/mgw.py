"""Wide MG tables, HIWIN G99TE24-2410 printed pages 78, 85 and 89."""
from .catalogue import DATA, MgnSet, holes_for
from runtime.table import read_csv, num
BLOCKS = {(r['size'], r['block']): {k: (v if k == 'M' else num(v)) for k,v in r.items() if k not in ('size','block','source','page','status')} for r in read_csv(DATA / 'mgw_blocks.csv')}
RAILS = {r['size']: {k: (v if k == 'bolt' else num(v)) for k,v in r.items() if k not in ('size','source','page','status')} for r in read_csv(DATA / 'mgw_rails.csv')}

def parse_mgw(code, m):
    size, typ = m['size'], m['block'].upper()
    if (size, typ) not in BLOCKS:
        raise ValueError('MGW: unsupported size or block type')
    if bool(m['outer']) != (size == '5'):
        raise ValueError('MGW5 requires -O; other MGW sizes do not support -O')
    if size in ('2', '3') and (m['preload'] or '').upper() == 'Z1':
        raise ValueError('MGW2/3 do not support Z1 preload (p.78)')
    if m['eblock'] or m['erail'] or m['options']:
        raise ValueError('MGW: special E geometry and accessory options are unsupported')
    if not 1 <= int(m['n_blocks']) <= 4:
        raise ValueError('MGW: blocks per rail must be 1 to 4')
    material = (m['material'] or '').upper()
    if size in ('2','3','5') and material != 'M':
        raise ValueError('MGW2/3/5 rails are stainless only; specify M (p.85)')
    if size == '14' and material == 'M':
        raise ValueError('MGWR14 is carbon steel only (p.85)')
    rail = dict(RAILS[size]); L = float(m['length'])
    if material == 'M': rail['max_len'] = rail['max_stainless']
    if L > rail['max_len']: raise ValueError(f'MGWR{size}: maximum length {rail["max_len"]:g} mm')
    n,e = holes_for(L,rail['P'],rail['Es'])
    b = dict(BLOCKS[size,typ])
    # MGW3 M2-THRU: top to bottom of the block, from H to H1.
    if size == '3': b['M_depth'] = b['H'] - b['H1']
    return MgnSet(code,size,typ,int(m['n_blocks']),L,n,e,(m['preload'] or '').upper() or None,(m['precision'] or '').upper() or None,{'M':'stainless','HC':'carbon steel + hard chrome','NC':'carbon steel + coating'}.get(material,'carbon steel'),len(m['rails'] or 'I'),None,b,rail,[])

def is_wide(s):
    return s.code.strip().upper().startswith('MGW')

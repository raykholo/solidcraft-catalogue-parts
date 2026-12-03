"""WE catalogue G99TE24-2410, pp.62-75: envelopes and mounting interfaces only."""
from __future__ import annotations
import re
from dataclasses import dataclass

class CodeError(ValueError):
    """The ordering code is not valid; the message says why."""

class NotModelled(CodeError):
    """Valid HIWIN grammar that this prototype does not build."""

SIZES = ("17", "21", "27", "35", "50")
from pathlib import Path
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parent.parent / "data"
RAILS = {r["size"]: {k: (v if k in ("bolt", "S") else num(v)) for k,v in r.items() if k not in ("size", "source", "page", "status")} for r in read_csv(DATA / "rails.csv")}
_PARAMS = {r["name"]: r["value"] for r in read_csv(DATA / "params.csv")}
MAX_LEN = num(_PARAMS["max_len"])
MIN_LEN = num(_PARAMS["min_len"])
BLOCKS = {(kind, r["size"]): r for kind in "HW" for r in read_csv(DATA / ("we"+kind.lower()+".csv"))}
def block_dims(kind, size, load, mount):
    if (kind, size) not in BLOCKS or load != "C" or mount != ("A" if kind == "H" else "C"):
        raise CodeError("WE tables list WEH-CA and WEW-CC only")
    r = BLOCKS[kind,size]
    d = {k: num(r[k]) for k in ("H","H1","N","W","B","B1","C","L1","L","M_depth","extra")}
    d.update(M=r["M"], hole="thread")
    return d

# Ordering codes: section 2-3-3, printed p.62.
SET = re.compile(
    r"^WE(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<n>\d+)\s*"
    r"(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<preload>Z0|ZA|ZB)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?P<rails>I{1,4})?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
RAIL = re.compile(
    r"^WER\s*(?P<size>\d{2})\s*(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
BLOCK = re.compile(
    r"^WE(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<preload>Z0|ZA)?\s*"
    r"(?P<prec>[CHP])?\s*(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)

@dataclass
class WeSet:
    code: str
    kind: str                 # "set", "rail" or "block"
    series: str               # "WEH" / "WEW" (block) or "WER"
    size: str
    load: str | None
    mount: str | None         # block mounting A/B/C
    rail_mount: str | None    # R from the top (counterbore), T from the bottom (thread)
    n_blocks: int
    rail_length: float
    holes: int
    end_distance: float
    preload: str | None
    precision: str | None
    material: str
    options: str | None
    block: dict | None
    rail: dict | None
    notes: list

def holes_for(length: float, P: float, Es: float) -> tuple[int, float]:
    """L = (n-1)P + 2E (Eq. 2.1, p.72): standard E when it fits exactly, otherwise the most holes with Es <= E <= P/2
    (the catalogue recommends E no greater than P/2; Es is used as the smallest end distance)."""
    n = int((length - 2 * Es) // P) + 1
    E = (length - (n - 1) * P) / 2
    while E > P / 2 + 1e-9 and E - P / 2 >= Es:
        n += 1
        E = (length - (n - 1) * P) / 2
    if E < Es - 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, below the standard {Es:g} mm")
    if E > P / 2 + 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, above P/2 = {P / 2:g} mm (unstable rail end, p.72)")
    return n, E

def _rail_checks(size, length, stainless):
    if size not in RAILS:
        raise CodeError(f"WE size {size}: catalogue sizes are {', '.join(SIZES)}")
    lim = MAX_LEN
    if length > lim:
        raise CodeError(f"rail length {length:g} mm above the maximum {lim:g} mm")
    r = RAILS[size]
    if length < MIN_LEN:
        raise CodeError("WE rail minimum length is 100 mm (p.63)")
    if length < 2 * r["Es"]:
        raise CodeError(f"rail length {length:g} mm below 2 x Es = {2 * r['Es']:g} mm")

def _material(m, size, load):
    if not m:
        return "carbon steel"
    raise NotModelled("WE catalogue does not specify stainless material option M")

def parse(code: str) -> WeSet:
    c = code.strip()
    if "E" in c.upper()[2:]:
        raise NotModelled("Special E blocks and rails require dimensions not specified in the WE tables")
    if "+" in c:
        raise NotModelled("Dust protection and reinforced caps are not yet modelled; use standard protection")
    m = RAIL.match(c)
    if m:
        size = m["size"]; length = float(m["length"]); rm = m["rm"].upper()
        mat = _material(m["mat"], size, None)
        _rail_checks(size, length, mat == "stainless steel")
        r = RAILS[size]
        n, E = holes_for(length, r["P"], r["Es"])
        notes = ["E: special rail (non-standard), modelled as standard"] if m["erail"] else []
        return WeSet(code=code, kind="rail", series="WER", size=size, load=None, mount=None, rail_mount=rm, n_blocks=0,
                     rail_length=length, holes=n, end_distance=E, preload=None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=None, rail=r, notes=notes)
    m = SET.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError(f"WE size {size}: catalogue sizes are {', '.join(SIZES)}")
        b = block_dims(m["kind"].upper(), size, m["load"].upper(), m["mount"].upper())
        length = float(m["length"]); rm = m["rm"].upper()
        mat = _material(m["mat"], size, m["load"].upper())
        _rail_checks(size, length, mat == "stainless steel")
        r = RAILS[size]
        n, E = holes_for(length, r["P"], r["Es"])
        nb = int(m["n"])
        if nb < 1:
            raise CodeError("a set has at least one block (the digit before R is the number of blocks per rail)")
        if nb * b["L"] + (nb - 1) * BLOCK_GAP > length:
            raise CodeError(f"{nb} blocks of {b['L']:g} mm with {BLOCK_GAP:g} mm gaps do not fit on a {length:g} mm rail")
        notes = []
        if m["erail"]: notes.append("E: special rail (non-standard), modelled as standard")
        if m["eblock"]: notes.append("E: special block, modelled as standard")
        return WeSet(code=code, kind="set", series="WE" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=rm, n_blocks=nb, rail_length=length, holes=n, end_distance=E,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=r, notes=notes)
    m = BLOCK.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError(f"WE size {size}: catalogue sizes are {', '.join(SIZES)}")
        b = block_dims(m["kind"].upper(), size, m["load"].upper(), m["mount"].upper())
        mat = _material(m["mat"], size, m["load"].upper())
        notes = ["E: special block, modelled as standard"] if m["eblock"] else []
        return WeSet(code=code, kind="block", series="WE" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=None, n_blocks=1, rail_length=0.0, holes=0, end_distance=0.0,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=RAILS[size], notes=notes)
    raise CodeError(f"{code!r}: expected a set WE<H|W><size><C><A|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. WEH27CA2R1000ZAH, "
                    "a rail WER<size>R<length>, e.g. WER27R1600, or a block WEW27CC")

BLOCK_GAP = 10.0    # mm between neighbouring blocks on one rail: an illustration choice, not a catalogue value

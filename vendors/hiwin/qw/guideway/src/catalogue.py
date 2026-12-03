"""HIWIN QW catalogue-driven catalogue. Source S7, printed pp.120-130.
Rail and block envelopes only; unprinted details are appearance, approximate.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

class CodeError(ValueError):
    """The ordering code is not valid; the message says why."""

class NotModelled(CodeError):
    """Valid HIWIN grammar that this prototype does not build."""

from pathlib import Path
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parent.parent / "data"
SIZES = ("17", "21", "27", "35")
RAILS = {r["size"]: {k: (v if k == "bolt" else num(v)) for k,v in r.items() if k not in ("size","source","page","status")} for r in read_csv(DATA / "rails.csv")}
_PARAMS = {r["name"]: num(r["value"]) for r in read_csv(DATA / "params.csv")}
MAX_LEN = _PARAMS["max_len"]
MIN_LEN = _PARAMS["min_len"]
def block_dims(kind, size, load, mount):
    if load != "C" or mount != {"H":"A", "W":"C"}.get(kind):
        raise CodeError("only QWH-CA and QWW-CC blocks are catalogued")
    for r in read_csv(DATA / ("qw" + kind.lower() + ".csv")):
        if r["size"] == size:
            d = {k: num(v) for k,v in r.items() if k not in ("size","M","source","page","status")}
            d.update(M=r["M"], hole="thread")
            return d
    raise CodeError("unsupported QW size")

# Model number, section 2-7-3, p.120 (spaces optional).
SET = re.compile(
    r"^QW(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<n>\d+)\s*"
    r"(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<preload>Z0|ZA|ZB)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?P<rails>I{1,4})?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
RAIL = re.compile(
    r"^QWR\s*(?P<size>\d{2})\s*(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
BLOCK = re.compile(
    r"^QW(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<preload>Z0|ZA)?\s*"
    r"(?P<prec>[CHP])?\s*(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)

@dataclass
class QwSet:
    code: str
    kind: str                 # "set", "rail" or "block"
    series: str               # "QWH" / "QWW" (block) or "QWR"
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
    """L = (n-1)P + 2E (Eq. 2.3, p.128): standard E when it fits exactly, otherwise the most holes with Es <= E <= P/2
    (the catalogue recommends E no greater than P/2; Es is used as the smallest end distance)."""
    n = int((length - 2 * Es) // P) + 1
    E = (length - (n - 1) * P) / 2
    while E > P / 2 + 1e-9 and E - P / 2 >= Es:
        n += 1
        E = (length - (n - 1) * P) / 2
    if E < Es - 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, below the standard {Es:g} mm")
    if E > P / 2 + 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, above P/2 = {P / 2:g} mm (unstable rail end, p.128)")
    return n, E

def _rail_checks(size, length, stainless):
    if size not in RAILS: raise CodeError("unsupported QW size")
    if not MIN_LEN <= length <= MAX_LEN: raise CodeError("rail length must be 100..4000 mm")
def _material(m, size, load):
    if m: raise NotModelled("M material option is not catalogued for QW")
    return "carbon steel"

def parse(code: str) -> QwSet:
    c = code.strip()
    if c.upper().startswith("WER"): c = "QWR" + c[3:]
    if re.search(r"E|\+", c, re.I):
        raise NotModelled("special E parts and dust/RC equipment are unsupported; only standard geometry is modelled")
    if re.search(r"T(?=\d)", c, re.I):
        raise NotModelled("bottom-mounted rail dimensions are not published in the QW chapter")
    m = RAIL.match(c)
    if m:
        if (m["prec"] or "").upper() in ("SP", "UP"):
            raise CodeError("interchangeable rail precision must be C, H or P (S7 p.120)")
        size = m["size"]; length = float(m["length"]); rm = m["rm"].upper()
        mat = _material(m["mat"], size, None)
        _rail_checks(size, length, mat == "stainless steel")
        r = RAILS[size]
        n, E = holes_for(length, r["P"], r["Es"])
        notes = ["E: special rail (non-standard), modelled as standard"] if m["erail"] else []
        return QwSet(code=code, kind="rail", series="QWR", size=size, load=None, mount=None, rail_mount=rm, n_blocks=0,
                     rail_length=length, holes=n, end_distance=E, preload=None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=None, rail=r, notes=notes)
    m = SET.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError("unsupported QW size")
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
        return QwSet(code=code, kind="set", series="QW" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=rm, n_blocks=nb, rail_length=length, holes=n, end_distance=E,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=r, notes=notes)
    m = BLOCK.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError("unsupported QW size")
        b = block_dims(m["kind"].upper(), size, m["load"].upper(), m["mount"].upper())
        mat = _material(m["mat"], size, m["load"].upper())
        notes = ["E: special block, modelled as standard"] if m["eblock"] else []
        return QwSet(code=code, kind="block", series="QW" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=None, n_blocks=1, rail_length=0.0, holes=0, end_distance=0.0,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=RAILS[size], notes=notes)
    raise CodeError(f"{code!r}: expected a set QW<H|W><size><C|H><A|B|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. QWH20CA2R1000ZAH, "
                    "a rail QWR<size>R<length>, e.g. QWR25R1600, or a block QWW25CC")

BLOCK_GAP = 10.0    # mm between neighbouring blocks on one rail: an illustration choice, not a catalogue value

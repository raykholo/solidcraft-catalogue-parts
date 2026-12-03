"""CG catalogue tables, printed pages 133 and 144-149. No vendor CAD."""
from __future__ import annotations
import re
from dataclasses import dataclass

class CodeError(ValueError):
    """The ordering code is not valid; the message says why."""

class NotModelled(CodeError):
    """Valid HIWIN grammar that this prototype does not build."""

SIZES = ("15", "20", "25", "30", "35", "45")
from pathlib import Path
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parent.parent / "data"
RAILS = {r["size"]: {k: num(v) if k not in ("S", "bolt", "size", "source", "page", "status") else v for k,v in r.items()} for r in read_csv(DATA / "rails.csv")}
BLOCKS = {r["model"]: r for r in read_csv(DATA / "blocks.csv")}
MAX_LEN = num(read_csv(DATA / "params.csv")[0]["value"])
DUST = {r["size_load"]: r for r in read_csv(DATA / "dust.csv")}
COVER = {r["size"]: r for r in read_csv(DATA / "cover.csv") if r["kind"] == "plastic"}
MAX_LEN_STAINLESS = MAX_LEN

def block_dims(kind, size, load, mount):
    model = f"CG{kind}{size}{load}{mount}"
    if model not in BLOCKS:
        raise CodeError(f"{model} is not in the catalogue dimension tables")
    r = BLOCKS[model]
    return {k: num(v) if k not in ("model", "size", "M", "hole", "source", "page", "status") else v for k,v in r.items()}

# Model number, section 2-1-3: CG W 25 C A E 2 R 1600 E ZA P M II + DD/E2+RC  (spaces optional).
SET = re.compile(
    r"^CG(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<n>\d+)\s*"
    r"(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<preload>Z0|ZA|ZB)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?P<rails>I{1,4})?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
RAIL = re.compile(
    r"^CGR\s*(?P<size>\d{2})\s*(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<prec>[CHP])?\s*"
    r"(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
BLOCK = re.compile(
    r"^CG(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<preload>Z0|ZA)?\s*"
    r"(?P<prec>[CHP])?\s*(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)

@dataclass
class CgSet:
    code: str
    kind: str                 # "set", "rail" or "block"
    series: str               # "CGH" / "CGW" (block) or "CGR"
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
    """L = (n-1)P + 2E (Eq. 2.1, p.144): standard E when it fits exactly, otherwise the most holes with Es <= E <= P/2
    (the catalogue recommends E no greater than P/2; Es is used as the smallest end distance)."""
    n = int((length - 2 * Es) // P) + 1
    E = (length - (n - 1) * P) / 2
    while E > P / 2 + 1e-9 and E - P / 2 >= Es:
        n += 1
        E = (length - (n - 1) * P) / 2
    if E < Es - 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, below the standard {Es:g} mm")
    if E > P / 2 + 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, above P/2 = {P / 2:g} mm (unstable rail end, p.144)")
    return n, E

def _rail_checks(size, length, stainless):
    if size not in RAILS:
        raise CodeError(f"CG size {size}: catalogue sizes are {', '.join(SIZES)}")
    lim = MAX_LEN_STAINLESS if stainless else MAX_LEN
    if length > lim:
        raise CodeError(f"rail length {length:g} mm above the maximum {lim:g} mm" + (" for stainless CGR15/20/25 (Table 2-1-27 note 4)" if stainless else ""))
    r = RAILS[size]
    if length < 2 * r["Es"]:
        raise CodeError(f"rail length {length:g} mm below 2 x Es = {2 * r['Es']:g} mm")

def _material(m, size, load):
    if m:
        raise NotModelled("M material option is not listed for CG")
    return "carbon steel"

def _parse(code: str) -> CgSet:
    c = code.strip()
    match = SET.match(c) or RAIL.match(c) or BLOCK.match(c)
    if match:
        if match.groupdict().get("eblock") or match.groupdict().get("erail"):
            raise NotModelled("E special parts require dimensions supplied by HIWIN")
        opt = match.groupdict().get("opt")
        if opt is not None and opt.upper() not in ("CS", "DD", "DD+CS", "DD/CS"):
            raise NotModelled("Supported accessories are DD and CS; RC and unknown options are not modelled")
        if opt and "CS" in opt.upper() and match.re is BLOCK:
            raise CodeError("CS is a rail accessory")
    m = RAIL.match(c)
    if m:
        size = m["size"]; length = float(m["length"]); rm = m["rm"].upper()
        mat = _material(m["mat"], size, None)
        _rail_checks(size, length, mat == "stainless steel")
        r = RAILS[size]
        n, E = holes_for(length, r["P"], r["Es"])
        notes = ["E: special rail (non-standard), modelled as standard"] if m["erail"] else []
        return CgSet(code=code, kind="rail", series="CGR", size=size, load=None, mount=None, rail_mount=rm, n_blocks=0,
                     rail_length=length, holes=n, end_distance=E, preload=None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=None, rail=r, notes=notes)
    m = SET.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError(f"CG size {size}: catalogue sizes are {', '.join(SIZES)}")
        b = block_dims(m["kind"].upper(), size, m["load"].upper(), m["mount"].upper())
        b = dust_dims(b, size, m["load"].upper(), m["opt"])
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
        return CgSet(code=code, kind="set", series="CG" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=rm, n_blocks=nb, rail_length=length, holes=n, end_distance=E,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=r, notes=notes)
    m = BLOCK.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError(f"CG size {size}: catalogue sizes are {', '.join(SIZES)}")
        b = block_dims(m["kind"].upper(), size, m["load"].upper(), m["mount"].upper())
        b = dust_dims(b, size, m["load"].upper(), m["opt"])
        mat = _material(m["mat"], size, m["load"].upper())
        notes = ["E: special block, modelled as standard"] if m["eblock"] else []
        return CgSet(code=code, kind="block", series="CG" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=None, n_blocks=1, rail_length=0.0, holes=0, end_distance=0.0,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=RAILS[size], notes=notes)
    raise CodeError(f"{code!r}: expected a set CG<H|W><size><C|H><A|B|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. CGH20CA2R1000ZAH, "
                    "a rail CGR<size>R<length>, e.g. CGR25R1600, or a block CGW25CC")

BLOCK_GAP = 10.0    # mm between neighbouring blocks on one rail: an illustration choice, not a catalogue value


def dust_dims(b, size, load, options):
    if options and "DD" in options.upper():
        b = dict(b)
        b["L"] = num(DUST[size + load]["DD_CS" if "CS" in options.upper() else "DD"])
    return b

def parse(code):
    s = _parse(code)
    if s.kind == "rail" and s.options and "DD" in s.options.upper():
        raise CodeError("DD requires a block")
    return s

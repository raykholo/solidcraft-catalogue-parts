"""CRG catalogue dimensions and grammar: S210, printed pp.173-185."""
from __future__ import annotations
import re
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num

class CodeError(ValueError):
    """The ordering code is not valid; the message says why."""

class NotModelled(CodeError):
    """Valid HIWIN grammar that this generator does not build."""

SIZES = ("15", "20", "25", "30", "35", "45", "55", "65")
DATA = Path(__file__).resolve().parent.parent / "data"

def _cls(r, k):
    """(C, L1, L) of the heavy (ca / cc, load C) or super heavy (ha / hc, load H) block of one size; None when the row is absent."""
    L1 = num(r["L1_" + k])
    if L1 is None:
        return None
    return (num(r["C_" + k]) if "C_" + k in r else num(r["C"]), L1, num(r["L_" + k]))

_CRGH = {_r["size"]: _r for _r in read_csv(DATA / "crgh.csv")}
_CRGL = {_r["size"]: _r for _r in read_csv(DATA / "crgl.csv")}
_CRGW = {_r["size"]: _r for _r in read_csv(DATA / "crgw.csv")}
RAILS = {}
for _r in read_csv(DATA / "rails.csv"):
    RAILS[_r["size"]] = dict(WR=num(_r["WR"]), HR=num(_r["HR"]), D=num(_r["D"]), h=num(_r["h"]), d=num(_r["d"]), P=num(_r["P"]),
                             Es=num(_r["Es"]), bolt=_r["bolt"])
_PARAMS = {_r["name"]: _r["value"] for _r in read_csv(DATA / "params.csv")}
MAX_LEN = num(_PARAMS["max_len"])      # Table 2-10-1
MIN_LEN = num(_PARAMS["min_len"])      # Table 2-10-1: rail length 100 ~ 4000
DUST = {_r["size_load"]: {k: num(_r[k]) for k in ("SS", "ZZ", "DD", "KK")} for _r in read_csv(DATA / "dust.csv")}   # Table 2-10-17

def block_dims(kind: str, size: str, load: str, mount: str) -> dict:
    """kind H (square) or W (flange); load C (heavy) or H (super heavy); mount A or C. Raises CodeError / NotModelled."""
    if kind in ("H", "L") and mount != "A":
        raise CodeError(f"CRGH is mounted from the top only: CRGH{size}{load}A (the catalogue lists CRGH-CA / CRGH-HA)")
    if kind == "W" and mount != "C":
        raise CodeError(f"CRGW has mounting code C (top or bottom): CRGW{size}{load}C (the catalogue lists CRGW-CC / CRGW-HC)")
    row = (_CRGH if kind == "H" else _CRGL if kind == "L" else _CRGW).get(size)
    if row is None:
        raise CodeError("CRGL65 is not in the catalogue table")
    cl = _cls(row, ("ca" if kind in ("H", "L") else "cc") if load == "C" else ("ha" if kind in ("H", "L") else "hc"))
    if cl is None:
        raise CodeError(f"CRG{kind}{size}{load}{mount} is not in the catalogue table (no row for it: the CRG15 tables list the heavy load C block only)")
    C, L1, L = cl
    d = dict(H=num(row["H"]), H1=num(row["H1"]), N=num(row["N"]), W=num(row["W"]), B=num(row["B"]), B1=num(row["B1"]),
             C=C, L1=L1, L=L, n_holes=num(row["n_holes"]))
    if kind in ("H", "L"):
        d.update(M=row["M"], M_depth=num(row["l"]), hole="thread")        # Mxl (e.g. M4x8): depth l
        d.update(C1=None)                                                 # three rows at the same C: B apart and one on the rail axis
    else:
        d.update(M=row["M"], M_depth=num(row["T"]), hole="thread", C1=num(row["C1"]))   # table (3) M and T
    return d

# Model number, section 2-10-3: CRG W 35 C C E 2 R 1640 E ZA P II + KK+CS  (spaces optional). Rail mounting R: from the top, T: from the bottom.
SET = re.compile(
    r"^CRG(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[AC])\s*(?P<eblock>E)?\s*(?P<n>\d+)\s*"
    r"(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<preload>Z0|ZA|ZB)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<rails>I{1,4})?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
RAIL = re.compile(
    r"^CRGR\s*(?P<size>\d{2})\s*(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?:\+\s*(?P<opt>.*))?$", re.I)
BLOCK = re.compile(
    r"^CRG(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[AC])\s*(?P<eblock>E)?\s*(?P<preload>Z0|ZA|ZB)?\s*"
    r"(?P<prec>SP|UP|[CHP])?\s*(?:\+\s*(?P<opt>.*))?$", re.I)

@dataclass
class RgSet:
    code: str
    kind: str                 # "set", "rail" or "block"
    series: str               # "CRGH" / "CRGW" (block) or "CRGR"
    size: str
    load: str | None
    mount: str | None         # block mounting A/C
    rail_mount: str | None    # R from the top (counterbore); bottom mounting T is refused
    n_blocks: int
    rail_length: float
    holes: int
    end_distance: float
    preload: str | None
    precision: str | None
    dust: str | None          # None (standard end seal + bottom seal), "ZZ", "DD" or "KK"
    options: str | None
    block: dict | None
    rail: dict | None
    notes: list
    material: str = "carbon steel"      # the CRG chapter prints no stainless option

def end_range(P: float, Es: float) -> tuple[float, float]:
    """Inherited symmetric-drilling convention (appearance layout restriction)."""
    return min(Es, P / 2), P / 2

def holes_for(length: float, P: float, Es: float) -> tuple[int, float]:
    """L = (n-1)P + 2E (p.183-185): the most holes whose end distance E is the standard Es or lies within end_range."""
    lo, hi = end_range(P, Es)
    n = int((length - 2 * lo + 1e-9) // P) + 1
    E = (length - (n - 1) * P) / 2
    if n < 2 or E < lo - 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, below the smallest end distance {lo:g} mm (p.183-185)")
    if abs(E - Es) > 1e-9 and E > hi + 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, above P/2 = {hi:g} mm and not the standard "
                        f"Es = {Es:g} mm (an unstable rail end, p.183-185)")
    return n, E

def _size(size):
    if size not in RAILS:
        raise CodeError(f"CRG size {size}: catalogue sizes are {', '.join(SIZES)}")

def _rail_mount(rm):
    if rm.upper() == "T":
        raise NotModelled("CRGR rail mounted from the bottom (T) is unsupported: the CRG model number lists top mounting R only; no tapped-hole "
                          "dimensions for it (the rail columns on p.183-185 are the top-mounted R rail), so it is not drawn")
    return "R"

def _rail_checks(size, length):
    _size(size)
    if length > MAX_LEN:
        raise CodeError(f"rail length {length:g} mm above the maximum {MAX_LEN:g} mm (Table 2-10-1)")
    if length < MIN_LEN:
        raise CodeError(f"rail length {length:g} mm below the catalogue minimum {MIN_LEN:g} mm (Table 2-10-1)")

def _options(opt):
    """Options after '+': ('ZZ' | 'DD' | 'KK' | None, rest). The dust-protection code gives the block length of Table 2-10-17; the
    cover strip is appearance geometry; other accessories are refused."""
    if not opt:
        return None, opt
    m = re.search(r"(?<![A-Z0-9])(ZZ|DD|KK)(?![A-Z0-9])", opt.upper())
    return (m.group(1) if m else None), opt

def _block(m, size):
    """Block dimensions for a parsed set / block code, with the preload and accuracy validity of the model number."""
    kind, load, mount = m["kind"].upper(), m["load"].upper(), m["mount"].upper()
    b = block_dims(kind, size, load, mount)
    dust, _ = _options(m["opt"])
    if dust:
        b = dict(b, L=DUST[f"{size}{load}"][dust])
    return b, dust

def _precision(prec, allowed, what):
    p = (prec or "").upper() or None
    if p and p not in allowed:
        raise CodeError(f"accuracy class {p} is not offered for {what}: the CRG series has {', '.join(allowed)} there (model number, p.173)")
    return p

def _supported(m):
    opt = (m["opt"] or "").upper()
    tokens = opt.split("+") if opt else []
    if any(x not in ("CS", "SS", "ZZ", "DD", "KK") for x in tokens) or sum(x != "CS" for x in tokens) > 1 or len(tokens) != len(set(tokens)):
        raise NotModelled("unsupported dust or accessory option; use one of SS, ZZ, DD, KK and optional CS")
    if "kind" not in m.groupdict() and any(x != "CS" for x in tokens):
        raise NotModelled("rail-only codes support CS only; dust codes require a block")
    if m.groupdict().get("eblock") or m.groupdict().get("erail"):
        raise NotModelled("special E blocks and rails require dimensions not supplied by this generator")

def parse(code: str) -> RgSet:
    c = code.strip()
    m = RAIL.match(c)
    if m:
        _supported(m)
        size = m["size"]; length = float(m["length"]); rm = _rail_mount(m["rm"])
        _size(size)
        _rail_checks(size, length)
        prec = _precision(m["prec"], ("H", "P"), "a rail ordered alone (interchangeable rail)")
        r = RAILS[size]
        n, E = holes_for(length, r["P"], r["Es"])
        notes = ["E: special rail (non-standard), modelled as standard"] if m["erail"] else []
        return RgSet(code=code, kind="rail", series="CRGR", size=size, load=None, mount=None, rail_mount=rm, n_blocks=0,
                     rail_length=length, holes=n, end_distance=E, preload=None, precision=prec, dust=None,
                     options=m["opt"], block=None, rail=r, notes=notes)
    m = SET.match(c)
    if m:
        _supported(m)
        size = m["size"]
        _size(size)
        b, dust = _block(m, size)
        length = float(m["length"]); rm = _rail_mount(m["rm"])
        _rail_checks(size, length)
        prec = _precision(m["prec"], ("H", "P", "SP", "UP"), "a rail with blocks (non-interchangeable set)")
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
        return RgSet(code=code, kind="set", series="CRG" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=rm, n_blocks=nb, rail_length=length, holes=n, end_distance=E,
                     preload=(m["preload"] or "").upper() or None, precision=prec, dust=dust,
                     options=m["opt"], block=b, rail=r, notes=notes)
    m = BLOCK.match(c)
    if m:
        _supported(m)
        size = m["size"]
        _size(size)
        b, dust = _block(m, size)
        pre = (m["preload"] or "").upper() or None
        if pre == "ZB":
            raise CodeError("the interchangeable block form has preload Z0 or ZA only (model number, p.173); ZB belongs to a set "
                            "(non-interchangeable)")
        prec = _precision(m["prec"], ("H", "P"), "an interchangeable block")
        notes = ["E: special block, modelled as standard"] if m["eblock"] else []
        return RgSet(code=code, kind="block", series="CRG" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=None, n_blocks=1, rail_length=0.0, holes=0, end_distance=0.0,
                     preload=pre, precision=prec, dust=dust, options=m["opt"], block=b, rail=RAILS[size], notes=notes)
    raise CodeError(f"{code!r}: expected a set CRG<H|L|W><size><C|H><A|C><n>R<length>[Z0|ZA|ZB][H|P|SP|UP], e.g. CRGH20CA2R1000ZAH, "
                    "a rail CRGR<size>R<length>, e.g. CRGR25R1240, or a block CRGW25CC")

BLOCK_GAP = 10.0    # mm between neighbouring blocks on one rail: an illustration choice, not a catalogue value

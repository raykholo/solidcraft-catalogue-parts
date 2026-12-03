"""HIWIN QH guideway catalogue; dimensions from G99TE24-2410 pp.103-106 (S24)."""
from __future__ import annotations
import re
from dataclasses import dataclass

class CodeError(ValueError):
    """The ordering code is not valid; the message says why."""

class NotModelled(CodeError):
    """Valid HIWIN grammar that this prototype does not build."""

SIZES = ("15", "20", "25", "30", "35", "45")

# Tables live in data/*.csv (every row cites sources.toml): block dimensions per size and load class for QHH (table (1)) and QHW
# (tables (2)-(4)), rail dimensions (tables (1)-(4)) and length limits (params.csv).
from pathlib import Path
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parent.parent / "data"

def _cls(r, k):
    c = num(r["C_" + k])
    return None if c is None else (c, num(r["L1_" + k]), num(r["L_" + k]))

_QHH = {}   # H, H1, N, W, B, B1, (C, L1, L) CA, (C, L1, L) HA, thread, depth l
for _r in read_csv(DATA / "qhh.csv"):
    _QHH[_r["size"]] = (num(_r["H"]), num(_r["H1"]), num(_r["N"]), num(_r["W"]), num(_r["B"]), num(_r["B1"]),
                        _cls(_r, "ca"), _cls(_r, "ha"), _r["M"], num(_r["l"]))
_QHW = {}   # H, H1, N, W, B, B1, CA, HA, thread M, T (thread length), CB through-hole diameter
for _r in read_csv(DATA / "qhw.csv"):
    _QHW[_r["size"]] = (num(_r["H"]), num(_r["H1"]), num(_r["N"]), num(_r["W"]), num(_r["B"]), num(_r["B1"]),
                        _cls(_r, "ca"), _cls(_r, "ha"), _r["M"], num(_r["T"]), num(_r["hole_d_cb"]))
RAILS = {}
for _r in read_csv(DATA / "rails.csv"):
    RAILS[_r["size"]] = dict(WR=num(_r["WR"]), HR=num(_r["HR"]), D=num(_r["D"]), h=num(_r["h"]), d=num(_r["d"]), P=num(_r["P"]),
                             Es=num(_r["Es"]), bolt=_r["bolt"], S=_r["S"], hT=num(_r["hT"]))
_PARAMS = {_r["name"]: _r["value"] for _r in read_csv(DATA / "params.csv")}
MAX_LEN = num(_PARAMS["max_len"])
MIN_LEN = num(_PARAMS["min_len"])
MAX_LEN_STAINLESS = num(_PARAMS["max_len_stainless"])      # QH stainless option: QHR15/20/25 stainless
STAINLESS_OK = set(_PARAMS["stainless_sizes"].split("|"))   # model number note 4: QH15, QH20, QH25

def block_dims(kind: str, size: str, load: str, mount: str) -> dict:
    """kind H or W; load C or H; mount A, B, C. Raises CodeError / NotModelled."""
    if kind == "L":
        raise NotModelled("QHL (low square type) is valid HIWIN grammar; its table (2) is not drawn here")
    if kind == "H":
        if mount != "A":
            raise CodeError(f"QHH is mounted from the top only: QHH{size}{load}A (the catalogue lists QHH-CA / QHH-HA)")
        H, H1, N, W, B, B1, ca, ha, M, l = _QHH[size]
        cl = ca if load == "C" else ha
        if cl is None:
            raise CodeError(f"QHH{size}{load}A is not in the catalogue table (QH15 has the heavy load C block only)")
        C, L1, L = cl
        return dict(H=H, H1=H1, N=N, W=W, B=B, B1=B1, C=C, L1=L1, L=L, M=M, M_depth=l, hole="thread")
    H, H1, N, W, B, B1, ca, ha, M, T, dB = _QHW[size]
    cl = ca if load == "C" else ha
    if cl is None:
        raise CodeError(f"QHW{size}{load}{mount} is not in the catalogue table (QH15 has the heavy load C block only)")
    C, L1, L = cl
    d = dict(H=H, H1=H1, N=N, W=W, B=B, B1=B1, C=C, L1=L1, L=L)
    if mount == "B":
        d.update(M=f"O{dB:g}", M_depth=None, hole="through", hole_d=dB)
    else:
        d.update(M=M, M_depth=T, hole="thread")
    return d

# Model number, section 2-5-3: QH W 25 C A E 2 R 1600 E ZA P M II + DD/E2+RC  (spaces optional).
SET = re.compile(
    r"^QH(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<n>\d+)\s*"
    r"(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<preload>Z0|ZA|ZB)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?P<rails>I{1,4})?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
RAIL = re.compile(
    r"^HGR\s*(?P<size>\d{2})\s*(?P<rm>[RT])\s*(?P<length>\d+(?:\.\d+)?)\s*(?P<erail>E)?\s*(?P<prec>SP|UP|[CHP])?\s*"
    r"(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)
BLOCK = re.compile(
    r"^QH(?P<kind>[HWL])\s*(?P<size>\d{2})\s*(?P<load>[CH])\s*(?P<mount>[ABC])\s*(?P<eblock>E)?\s*(?P<preload>Z0|ZA)?\s*"
    r"(?P<prec>[CHP])?\s*(?P<mat>M)?\s*(?:\+\s*(?P<opt>.*))?$", re.I)

@dataclass
class QhSet:
    code: str
    kind: str                 # "set", "rail" or "block"
    series: str               # "QHH" / "QHW" (block) or "QHR"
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
    """L = (n-1)P + 2E (Eq. 2.1, p.103-106): standard E when it fits exactly, otherwise the most holes with Es <= E <= P/2
    (the catalogue recommends E no greater than P/2; Es is used as the smallest end distance)."""
    n = int((length - 2 * Es) // P) + 1
    E = (length - (n - 1) * P) / 2
    while E > P / 2 + 1e-9 and E - P / 2 >= Es:
        n += 1
        E = (length - (n - 1) * P) / 2
    if E < Es - 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, below the standard {Es:g} mm")
    if E > P / 2 + 1e-9:
        raise CodeError(f"rail length {length:g} leaves end distance {E:.2f} mm, above P/2 = {P / 2:g} mm (unstable rail end, p.103-106)")
    return n, E

def _rail_checks(size, length, stainless):
    if size not in RAILS:
        raise CodeError(f"QH size {size}: catalogue sizes are {', '.join(SIZES)}")
    lim = MAX_LEN_STAINLESS if stainless else MAX_LEN
    if length > lim:
        raise CodeError(f"rail length {length:g} mm above the maximum {lim:g} mm" + (" for stainless QHR15/20/25 (QH stainless option)" if stainless else ""))
    if length < MIN_LEN:
        raise CodeError(f"rail length {length:g} mm below the minimum {MIN_LEN:g} mm")
    r = RAILS[size]
    if length < 2 * r["Es"]:
        raise CodeError(f"rail length {length:g} mm below 2 x Es = {2 * r['Es']:g} mm")

def _material(m, size, load):
    if not m:
        return "carbon steel"
    if size not in STAINLESS_OK:
        raise CodeError("stainless steel (M) exists for QH15, QH20 and QH25 only (model number note 4, p.94)")
    return "stainless steel"

def parse(code: str) -> QhSet:
    upper = re.sub(r"\s+", "", code.upper())
    matched = RAIL.match(code.strip()) or SET.match(code.strip()) or BLOCK.match(code.strip())
    if matched and ("+" in upper or "E" in upper):
        raise NotModelled("special parts and dust, lubrication or cap accessories are not modelled")
    if matched and re.search(r"T[0-9]", upper):
        raise NotModelled("bottom rail mounting has no tapped-hole dimensions in the QH chapter")
    c = code.strip()
    m = RAIL.match(c)
    if m:
        size = m["size"]; length = float(m["length"]); rm = m["rm"].upper()
        mat = _material(m["mat"], size, None)
        _rail_checks(size, length, mat == "stainless steel")
        r = RAILS[size]
        n, E = holes_for(length, r["P"], r["Es"])
        notes = ["E: special rail (non-standard), modelled as standard"] if m["erail"] else []
        return QhSet(code=code, kind="rail", series="QHR", size=size, load=None, mount=None, rail_mount=rm, n_blocks=0,
                     rail_length=length, holes=n, end_distance=E, preload=None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=None, rail=r, notes=notes)
    m = SET.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError(f"QH size {size}: catalogue sizes are {', '.join(SIZES)}")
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
        return QhSet(code=code, kind="set", series="QH" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=rm, n_blocks=nb, rail_length=length, holes=n, end_distance=E,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=r, notes=notes)
    m = BLOCK.match(c)
    if m:
        size = m["size"]
        if size not in RAILS:
            raise CodeError(f"QH size {size}: catalogue sizes are {', '.join(SIZES)}")
        b = block_dims(m["kind"].upper(), size, m["load"].upper(), m["mount"].upper())
        mat = _material(m["mat"], size, m["load"].upper())
        notes = ["E: special block, modelled as standard"] if m["eblock"] else []
        return QhSet(code=code, kind="block", series="QH" + m["kind"].upper(), size=size, load=m["load"].upper(),
                     mount=m["mount"].upper(), rail_mount=None, n_blocks=1, rail_length=0.0, holes=0, end_distance=0.0,
                     preload=(m["preload"] or "").upper() or None, precision=(m["prec"] or "").upper() or None,
                     material=mat, options=m["opt"], block=b, rail=RAILS[size], notes=notes)
    raise CodeError(f"{code!r}: expected a set QH<H|W><size><C|H><A|B|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. QHH20CA2R1000ZAH, "
                    "a rail QHR<size>R<length>, e.g. QHR25R1600, or a block QHW25CC")

BLOCK_GAP = 10.0    # mm between neighbouring blocks on one rail: an illustration choice, not a catalogue value

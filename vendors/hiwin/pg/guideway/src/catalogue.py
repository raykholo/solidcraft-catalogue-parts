"""HIWIN PG tables (pp.227-232) and assembly ordering codes (pp.216-217).

Only top-mounted rails at the tabulated end distance are implemented. The 25 m
limit is the published measurement span, not a manufacturing-length guarantee.
"""
from dataclasses import dataclass
from pathlib import Path
import re

from runtime.table import read_csv, num


class CodeError(ValueError):
    """Invalid or unsupported catalogue order; the message explains the refusal."""


DATA = Path(__file__).resolve().parent.parent / "data"
SIZES = ("20", "25", "30", "35", "45", "55")
BLOCK_GAP = 10.0  # appearance, approximate: illustration spacing
PARAMS = {r["name"]: num(r["value"]) for r in read_csv(DATA / "params.csv")}
MAX_LEN = PARAMS["max_len"]
RAILS = {
    r["size"]: {k: v if k in ("size", "bolt", "source", "page", "status") else num(v)
                for k, v in r.items()}
    for r in read_csv(DATA / "rails.csv")
}
TABLES = {
    kind: {r["size"]: r for r in read_csv(DATA / f"pgh{kind.lower()}.csv")}
    for kind in "HWL"
}


def block_dims(kind, size, load, mount):
    """Return the selected published block row, with the mounting-hole meaning."""
    if (kind not in TABLES or size not in TABLES[kind] or load not in "CH"
            or mount not in ("ABC" if kind == "W" else "A")):
        raise CodeError("block type, size or mounting is not in PG dimension tables")
    row = TABLES[kind][size]
    if kind == "W" and mount in "BC":
        row = next(r for r in read_csv(DATA / f"pghw{mount.lower()}.csv") if r["size"] == size)
    column = "ca" if load == "C" else "ha"
    block = {k: num(row[k]) for k in ("H", "H1", "N", "W", "B", "B1", "W1", "L2")}
    block.update({k: num(row[f"{k}_{column}"]) for k in ("C", "L1", "L")})
    # Undimensioned read-head height: inset estimate, never dimension-checked.
    block.update(head_bottom_approx=block["H1"] + 0.5, head_top_approx=block["H"] - 0.5)
    block.update(M=row["M"], M_depth=num(row["l"]), hole="thread")
    if mount == "B":
        block.update(hole="through", hole_d=num(row["hole_d_cb"]), M_depth=None)
    return block


@dataclass
class PgSet:
    code: str
    kind: str
    series: str
    size: str
    load: str
    mount: str
    rail_mount: str
    n_blocks: int
    rail_length: float
    holes: int
    end_distance: float
    preload: str | None
    precision: str | None
    material: str
    options: str
    block: dict
    rail: dict
    notes: list
    sensors: int = 1


PATTERN = re.compile(
    r"^PGH(?P<kind>[HWL])(?P<size>\d{2})(?P<load>[CH])(?P<mount>[ABC])"
    r"(?P<special>E)?(?P<sensors>\d+)/(?P<n>\d+)(?P<rm>[RT])"
    r"(?P<length>\d+(?:\.\d+)?)(?P<erail>E)?(?P<preload>Z0|ZA|ZB)?"
    r"(?P<prec>SP|UP|C|H|P)?(?P<strips>I{1,4})?/(?P<rails>I{1,4})(?P<options>.*)$",
    re.I,
)
OPTION_ERROR = (
    "only standard S sensor with cable 01-25 m, connector 0-8 and cable type 10/11 is supported; "
    "external sensors, displays, translators and dust/lubrication options are not modelled"
)


def parse(code):
    """Read sensor-block / total-block and strip-rail / total-rail counts separately."""
    match = PATTERN.fullmatch(re.sub(r"\s+", "", code).upper())
    if not match:
        raise CodeError("unsupported PG ordering code or option")
    if match["special"] or match["erail"]:
        raise CodeError("special blocks and rails require unpublished custom dimensions")
    if match["size"] not in RAILS:
        raise CodeError("PG sizes are 20, 25, 30, 35, 45, 55")
    if match["rm"] != "R":
        raise CodeError("bottom-mounted T rail is not supported pending drawing verification")
    if match["strips"] is None:
        raise CodeError("specify the number of rails with magnetic strip")
    if len(match["strips"]) > len(match["rails"]):
        raise CodeError("magnetic-strip rails exceed rails per axis")
    options = match["options"]
    if options and not re.fullmatch(r"\+S\+(?:0[1-9]|1\d|2[0-5])[0-8](?:10|11)", options):
        raise CodeError(OPTION_ERROR)
    block = block_dims(match["kind"], match["size"], match["load"], match["mount"])
    rail = RAILS[match["size"]]
    count, sensors, length = int(match["n"]), int(match["sensors"]), float(match["length"])
    if count > 99:
        raise CodeError("at most 99 blocks are supported")
    if not 1 <= sensors <= count:
        raise CodeError("sensor block count must be between one and total block count")
    if not 2 * rail["Es"] <= length <= MAX_LEN:
        raise CodeError("rail length outside supported measurement span")
    holes = int((length - 2 * rail["Es"]) // rail["P"]) + 1
    end = (length - (holes - 1) * rail["P"]) / 2
    if abs(end - rail["Es"]) > 1e-6:
        raise CodeError("only standard end distance E is supported; length must equal (holes-1)P+2E")
    if count * block["L"] + (count - 1) * BLOCK_GAP > length:
        raise CodeError("blocks and illustration gaps do not fit on rail")
    return PgSet(
        code=code, kind="set", series="PGH" + match["kind"], size=match["size"],
        load=match["load"], mount=match["mount"], rail_mount="R", n_blocks=count,
        rail_length=length, holes=holes, end_distance=end, preload=match["preload"],
        precision=match["prec"], material="carbon steel", options=options,
        block=block, rail=rail, notes=[], sensors=sensors,
    )

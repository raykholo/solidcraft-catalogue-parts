"""Catalogue-backed RS/FS linear ball splines, HIWIN P99TE01-2204 p.5/25."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parents[1] / "data"
NUTS = {int(r["size"]): {k: num(v) for k, v in r.items()} for r in read_csv(DATA / "nuts.csv")}
SHAPE = "Expected SP-<size>-[<count>]RS|FS-<groove>-<length>-C|H|P-S; hollow shafts and special options are not modelled"
RX = re.compile(r"^SP-(\d{1,2})-(\d*)(RS|FS)-(\d+)-(\d+)-([CHP])(-S)?$")

@dataclass
class Spline:
    code: str
    size: int
    count: int
    kind: str
    groove: int
    length: int
    accuracy: str
    dims: dict

    @property
    def description(self):
        return (f"HIWIN linear ball spline {self.code}; {self.kind}, solid shaft, accuracy {self.accuracy}. "
                "Nominal shaft and nut envelopes; ball tracks, bore detail, nut placement and shaft ends (appearance, approximate). "
                "Lubrication holes, seals, balls and chamfers omitted. Source S1 p.5, p.25.")

    def nut_start(self, index):
        return (self.length - self.count * self.dims["L"]) / 2 + index * self.dims["L"]


def parse(code):
    raw = code.strip().upper()
    m = RX.fullmatch(raw)
    if not m:
        raise ValueError(SHAPE)
    size, count, kind, groove, length, accuracy, solid = m.groups()
    if not solid:
        raise ValueError("Hollow shaft bore dimensions are not published; select the solid shaft suffix -S")
    if size != str(int(size)) or (count and count != str(int(count))):
        raise ValueError("Size and nut count must not have leading zeros")
    size, count, groove, length = int(size), int(count or 1), int(groove), int(length)
    if size not in NUTS:
        raise ValueError("Catalogue sizes are 13, 16, 20, 25 and 32")
    if not 1 <= count <= 4:
        raise ValueError("This generator supports one to four nuts (implementation limit)")
    if not 0 < groove <= length:
        raise ValueError("Straight groove length must be positive and no greater than total shaft length")
    if groove < count * NUTS[size]["L"]:
        raise ValueError("Straight groove region must fit the selected nuts without overlap")
    return Spline(raw, size, count, kind, groove, length, accuracy, NUTS[size])


def nut_commands(kind, index, x, v):
    """Numeric or symbolic dimensions; each body owns its cuts explicitly."""
    if isinstance(x, (int, float)):
        x = f"{x:g}"
    v = dict(v)
    phase = v["hole_phase_deg"]
    if isinstance(phase, (int, float)) or str(phase).startswith("${"):
        v["hole_phase_deg"] = f"{phase} deg"
    c = []
    def add(cmd, **p): c.append({"command": cmd, "params": p})
    tag = f"{kind} {index + 1}"
    body = f"{kind} Nut {index + 1}"
    # Formula strings work for both numeric Python values and model parameters.
    e = lambda s: num(s.format(x=x, **v))
    pts = [[e("{x}"), e("{size}/2")], [e("{x}+{L}"), e("{size}/2")],
           [e("{x}+{L}"), e("{D}/2")]]
    if kind == "FS":
        pts += [[e("{x}+{Z1}"), e("{D}/2")], [e("{x}+{Z1}"), e("{F}/2")], [e("{x}"), e("{F}/2")]]
    else:
        pts += [[e("{x}"), e("{D}/2")]]
    add("sketch.create", plane="XY", name=f"Profile {tag}")
    add("sketch.line", points=pts, closed=True)
    add("sketch.finish")
    add("solid.revolve", axis="x", name=f"Nut {tag}", body_name=body)
    if kind == "RS":
        add("solid.box", length=e("{l0}"), width=e("{b}"), height=e("{t}+1"),
            corner=[e("{x}+({L}-{l0})/2"), e("-{b}/2"), e("{D}/2-{t}")],
            operation="cut", targets=[body], name=f"Keyway {tag} position (appearance, approximate)")
    else:
        for j, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            add("solid.hole", position=[e("{x}"), e(f"{sy}*{{W}}/2*cos({{hole_phase_deg}})"), e(f"{sz}*{{W}}/2*sin({{hole_phase_deg}})")],
                direction=[1, 0, 0], diameter=v["m1"], depth=v["Z1"], type="counterbore",
                cb_diameter=v["m2"], cb_depth=v["t1"], targets=[body], name=f"Mount {tag} {j + 1}")
    add("browser.visibility", items=[f"Profile {tag}"], visible=False)
    return c


def commands(s):
    c = [{"command": "component.create", "params": {"name": s.code}}]
    for i in range(s.count):
        c += nut_commands(s.kind, i, s.nut_start(i), s.dims)
    c += [{"command": "solid.cylinder", "params": {"diameter": s.size, "height": s.length,
           "base": [0, 0, 0], "axis": "X", "operation": "new", "name": "Shaft envelope; tracks (appearance, approximate)", "body_name": "Shaft"}},
          {"command": "component.metadata.set", "params": {"component": s.code, "part_number": s.code,
           "description": s.description, "material": "Unspecified"}},
          {"command": "document.metadata.set", "params": {"values": {"part_number": s.code, "description": s.description}}}]
    return c


def parse_build(code):
    s = parse(code)
    return s, commands(s)

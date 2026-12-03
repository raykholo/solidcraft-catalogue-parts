"""Offline PG catalogue coverage, ordering-code parity and round trips.

Run on a worker from the repository root, with RHAI_RUN pointing to the
copied Rhai host. No SolidCraft commands or capability probes are executed.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from vendors.hiwin.pg.guideway.src import catalogue as cat, build

SHARED = Path("vendors/hiwin/guideway-parametric").resolve()
sys.path.insert(0, str(SHARED))
import gw_model
import gw_package
from gw_stub import Package

GEN = Path("vendors/hiwin/pg/guideway")
from vendors.hiwin.pg.guideway.parametric.model import series as pg_series
series = pg_series()
blocks = gw_model.blocks_of(series)
assert sum(map(len, blocks.values())) == 58
pkgdir = gw_package.write(series, (GEN / "parametric").resolve())
package = Package(pkgdir)


def check(code, expected_valid=None):
    try:
        part, commands = build.parse_build(code, appearance=False)
    except cat.CodeError as error:
        message = str(error)
        assert message
        assert expected_valid is not True, (code, message)
        result = package.parse(code)
        assert not result["ok"] and result["message"] == message, (code, result, message)
        return False
    assert expected_valid is not False, code
    assert commands
    # The full builder must insert one independent standard part per rail hole.
    # The shared parametric steel model deliberately excludes these appearances.
    decorated = build.commands(part)
    screws = [c["params"] for c in decorated if c["command"] == "parts.insert"]
    assert len(screws) == part.holes, (code, len(screws), part.holes)
    assert len({p["name"] for p in screws}) == part.holes
    for j, screw in enumerate(screws):
        assert screw["at"] == [[part.end_distance + j * part.rail["P"] + part.rail["d"] / 2,
                                0, part.rail["HR"] - part.rail["h"] - 0.5]]
        assert any(c["command"] == "appearance.assign" and
                   c["params"].get("components") == [screw["name"]] for c in decorated)
    assert not any(c["command"] == "parts.insert" for c in commands)
    result = package.parse(code)
    assert result["ok"], (code, result)
    assert result["configuration"] == f"{part.series}-{part.load}{part.mount}-{part.size}"
    parameters = result["parameters"]
    assert float(parameters["length"].removesuffix(" mm")) == part.rail_length
    assert int(parameters["blocks"]) == part.n_blocks
    assert int(parameters["sensor_blocks"]) == part.sensors
    canonical = package.code(result["fields"], result["template"])
    again = package.parse(canonical)
    assert again["ok"] and again["fields"] == result["fields"], (code, canonical, again)
    assert result["provenance"] is not None
    return True


fixtures = 0
for line in (GEN / "codes.txt").read_text().splitlines():
    code = line.split("#", 1)[0].strip()
    if not code:
        continue
    valid = not code.startswith("!")
    check(code.lstrip("!"), valid)
    fixtures += 1
print(f"PG fixtures: {fixtures} passed", flush=True)

# Exercise every supported cable length, connector and protective cable type.
for cable in range(1, 26):
    for connector in range(9):
        for protection in (10, 11):
            check(f"PGHH20CA1/2R1000ZAHI/II+S+{cable:02}{connector}{protection}", True)
print("PG standard sensor cable selections: 450 passed", flush=True)

# Combined failures prove the refusal order agrees, not merely acceptance.
for code in (
    "PGHL20CB0/0T1II/I+KK", "PGHH99CA0/0R1I/I+KK",
    "PGHH20CAE0/0T1II/I+KK", "PGHH20CA0/0R1I/I",
    "PGHW35CB1/1R840I/I", "PGHL55HA1/1R1260ZBUPI/I",
    "PGHH20CA1/2R1000.0ZAHI/II", "pgh h 20 c a 1/2 r 1000 za h i/ii",
):
    check(code)
print("PG Python/Rhai ordering-code parity and round trips passed", flush=True)

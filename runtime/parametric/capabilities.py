"""Behavioral probes for optional modelling surfaces, independent of host versions.

Only call these while building or running a host harness; importing is offline.
"""
import sys
from functools import lru_cache
from runtime.parametric import cli


def _no(probe, why):
    # a probe that says "unsupported" must say why in the CI log, so a broken probe cannot hide a feature
    print(f"capability probe {probe}: unsupported: {str(why)[:400]}", file=sys.stderr)
    return False


def c(command, **params):
    return {"command": command, "params": params}


@lru_cache(maxsize=1)
def supports_thread_parameter():
    """Require a tapped hole's evaluated designation to follow a text edit."""
    results, error = cli([
        c("parameters.add", name="thread_size", expression="M5", unit="text"),
        c("solid.box", length=20, width=20, height=10),
        c("solid.hole", position=[10, 10, 10], thread="thread_size", depth=8),
        c("model.threads"),
        c("parameters.change", changes={"thread_size": "M6"}),
        c("model.threads"),
    ])
    if error or not results or len(results) != 6:
        return _no("thread_parameter (hole)", error or results)
    before, after = (results[i].get("threads", []) for i in (3, 5))
    if not (len(before) == len(after) == 1
            and before[0].get("designation") == "M5"
            and after[0].get("designation") == "M6"):
        return _no("thread_parameter (hole)", [before, after])
    results, error = cli([
        c("parameters.add", name="thread_size", expression="M5", unit="text"),
        c("parameters.add", name="shaft_d", expression="5 mm", unit="mm"),
        c("solid.cylinder", radius="shaft_d / 2", height=10),
        c("solid.thread", face=[2.5, 0, 5], designation="thread_size"),
        c("model.threads"),
        c("parameters.change", changes={"shaft_d": "6 mm", "thread_size": "M6"}),
        c("model.threads"),
    ])
    if error or not results or len(results) != 7:
        return _no("thread_parameter (thread)", error or results)
    before, after = (results[i].get("threads", []) for i in (4, 6))
    if not (len(before) == len(after) == 1
            and before[0].get("designation") == "M5"
            and after[0].get("designation") == "M6"):
        return _no("thread_parameter (thread)", [before, after])
    return True


@lru_cache(maxsize=1)
def supports_feature_pattern_names():
    """Require feature-copy names and cosmetic threads through shrink/regrow."""
    commands = [
        c("parameters.add", name="blocks", expression="3", unit=""),
        c("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, name="Profile"),
        c("sketch.line", points=[[0, 0], [20, 0], [20, 20], [0, 20]], closed=True),
        c("sketch.finish"),
        c("solid.extrude", distance=10, body_name="Block 1", name="Block", operation="new"),
        c("sketch.create", plane={"origin": [0, 0, 10], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, name="Holes"),
        c("sketch.point", point=[10, 10]),
        c("sketch.finish"),
        c("solid.hole", sketch="Holes", thread="M5", depth=8, name="Threads"),
        c("solid.pattern.rectangular", features=["Block", "Threads"], dir1=[1, 0, 0],
          spacing1=30, count1="blocks", body_name_template="Block {i}", body_name_start=2, name="Blocks"),
        c("inspect.measure"), c("model.threads"),
        c("parameters.change", changes={"blocks": "2"}),
        c("inspect.measure"), c("model.threads"),
        c("parameters.change", changes={"blocks": "4"}),
        c("inspect.measure"), c("model.threads"),
    ]
    results, error = cli(commands)
    if error or not results or len(results) != len(commands):
        return _no("feature_pattern_names", error or results)
    for index, count in ((10, 3), (13, 2), (16, 4)):
        expected = {f"Block {i}" for i in range(1, count + 1)}
        bodies = results[index].get("bodies", [])
        threads = results[index + 1].get("threads", [])
        names = [b.get("name") for b in bodies]
        owners = [t.get("body") for t in threads if t.get("designation") == "M5"]
        if len(names) != count or set(names) != expected or len(threads) != count or len(owners) != count or set(owners) != expected:
            return _no("feature_pattern_names", dict(count=count, names=names, threads=threads))
    return True


@lru_cache(maxsize=1)
def supports_thread_expression():
    """Require the tapped bore and designation to follow a length edit (the SFJ hole shape: no diameter)."""
    commands = [
        c("parameters.add", name="m_left", expression="5 mm", unit="mm"),
        c("solid.box", length=20, width=20, height=10),
        c("solid.hole", position=[10, 10, 10],
          thread="'M' + number(max(m_left, 2 mm) / (1 mm), 0)", depth=8),
        c("inspect.measure"), c("model.threads"),
        c("parameters.change", changes={"m_left": "4 mm"}),
        c("inspect.measure"), c("model.threads"),
    ]
    results, error = cli(commands)
    if error or not results or len(results) != len(commands):
        return _no("thread_expression", error or results)
    before, after = (results[i].get("threads", []) for i in (4, 7))
    volumes = [results[i].get("total", {}).get("volume_mm3", 0) for i in (3, 6)]
    if not (len(before) == len(after) == 1
            and before[0].get("designation") == "M5"
            and after[0].get("designation") == "M4"
            and 0 < volumes[0] < volumes[1]):
        return _no("thread_expression", [before, after, volumes])
    return True

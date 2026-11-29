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
def supports_body_name_template():
    """Require template names to survive both growing and shrinking a pattern."""
    results, error = cli([
        c("parameters.add", name="copies", expression="3", unit="none"),
        c("solid.box", length=1, width=1, height=1, body_name="Seed"),
        c("solid.pattern.rectangular", bodies=["Seed"], dir1=[1, 0, 0],
          spacing1=3, count1="copies", body_name_template="Copy {i}"),
        c("inspect.measure"),
        c("parameters.change", changes={"copies": "4"}),
        c("inspect.measure"),
        c("parameters.change", changes={"copies": "2"}),
        c("inspect.measure"),
    ])
    if error or not results or len(results) != 8:
        return _no("body_name_template", error or results)
    ok = all({b["name"] for b in results[i].get("bodies", [])}
               == {"Seed", *(f"Copy {j}" for j in range(1, count))}
               for i, count in ((3, 3), (5, 4), (7, 2)))
    return ok or _no("body_name_template", [results[i].get("bodies") for i in (3, 5, 7)])

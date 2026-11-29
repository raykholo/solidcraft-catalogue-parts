"""Collapse table-selected hole alternatives in a Spec on capable hosts."""
from copy import deepcopy
import json


def collapse_thread_units(spec):
    """Preserve row suppression and geometry; replace only equivalent hole units.

    This deliberately accepts only single-command temporary hole units and Specs
    without feature-id rules. Other builder styles need their own explicit mapping.
    """
    if spec.rules is not None:
        return spec
    spec = deepcopy(spec)
    groups = {}
    for unit in spec.units:
        if not unit.temp or len(unit.cmds) != 1 or len(unit.names) != 1:
            continue
        command = unit.cmds[0]
        p = command["params"]
        if command["command"] != "solid.hole" or "thread" not in p:
            continue
        key = json.dumps({k: v for k, v in p.items() if k not in {"name", "thread"}}, sort_keys=True)
        groups.setdefault(key, []).append(unit)
    for index, units in enumerate(groups.values(), 1):
        if len(units) < 2:
            continue
        names = {u.names[0] for u in units}
        selections = {}
        for key, row in spec.rows.items():
            live = [u for u in units if u.names[0] not in row.suppress]
            if len(live) > 1:
                raise ValueError(f"overlapping thread alternatives in {key}")
            selections[key] = live
        seed = units[0]
        parameter = f"thread_designation_{index}"
        default = seed.cmds[0]["params"]["thread"]
        spec.params.append((parameter, default, "text", "catalogue thread designation"))
        for key, row in spec.rows.items():
            live = selections[key]
            row.cells[parameter] = live[0].cmds[0]["params"]["thread"] if live else default
            row.suppress.difference_update(names)
            if not live:
                row.suppress.add(seed.names[0])
        seed.cmds[0]["params"]["thread"] = parameter
        removed = {id(u) for u in units[1:]}
        spec.units = [u for u in spec.units if id(u) not in removed]
    return spec

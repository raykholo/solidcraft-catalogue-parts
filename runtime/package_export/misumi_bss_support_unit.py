"""Export the catalogue support housings without changing their command order.

Rows sharing a command topology share one template. Scalar command arguments
are derived table columns, calculated by the table-driven Python builder.
"""
from collections import defaultdict
from runtime.table import read_csv, num
from . import table

def describe(gen):
    mod = gen.module("support")
    data = read_csv(gen.dir / "data/dims.csv")
    text_keys = {"code", "shape", "source", "page", "status"}
    dimensions = [k for k in data[0] if k not in text_keys]
    columns = {k: "text" if k in text_keys else "number" for k in data[0]}
    columns.update(layout="text", note="text")
    rows = {}
    groups = defaultdict(list)

    def structure(value):
        if isinstance(value, dict):
            return tuple((k, structure(v)) for k, v in value.items())
        if isinstance(value, list):
            return tuple(structure(v) for v in value)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return "number"
        return type(value).__name__

    for r in data:
        code = r["code"]
        _, commands = gen.build(code)
        commands = commands[1:]  # insert.component supplies component.create
        signature = tuple((c["command"], structure(c["params"])) for c in commands)
        groups[signature].append((code, commands))
        rows[code] = {k: v if k in text_keys else num(v) for k, v in r.items()}
        rows[code]["note"] = "Command argument columns are derived from this catalogue row by the Python housing builder."

    steps = []
    for group_index, members in enumerate(groups.values()):
        layout = str(group_index)
        for code, _ in members:
            rows[code]["layout"] = layout

        def argument(value, path, code):
            if isinstance(value, dict):
                return {k: argument(v, path + "_" + k, code) for k, v in value.items()}
            if isinstance(value, list):
                return [argument(v, path + "_" + str(i), code) for i, v in enumerate(value)]
            if isinstance(value, bool):
                return value
            columns[path] = "number" if isinstance(value, (int, float)) else "text"
            rows[code][path] = value
            return "${s." + path + "}"

        template = None
        for code, commands in members:
            derived = []
            for i, command in enumerate(commands):
                derived.append({"command": command["command"],
                                "when": f's.layout == "{layout}"',
                                "params": argument(command["params"], f"g{layout}_{i}", code)})
            if template is None:
                template = derived
            else:
                assert template == derived, "topology grouping changed parameter structure"
        steps.extend(template)

    # Keep every table within the format's 64-column limit. Every derived
    # row retains the catalogue citation, even when command columns are split.
    provenance = ["code", "source", "page", "status", "note"]
    payload = [k for k in columns if k not in provenance]
    tables, lookups, aliases = {}, [], {}
    for i, start in enumerate(range(0, len(payload), 59)):
        header = provenance + payload[start:start + 59]
        alias = "s" if i == 0 else f"s{i}"
        name = f"dims{i}"
        for key in header:
            aliases.setdefault(key, alias)
        values = [[r.get(k, 0 if columns[k] == "number" else "") for k in header]
                  for r in rows.values()]
        tables[name] = table({k: columns[k] for k in header}, ["code"], header, values)
        lookups.append({"table": name, "as": alias, "key": {"code": "code"}, "missing": mod.ERROR})

    def remap(value):
        if isinstance(value, dict):
            return {k: remap(v) for k, v in value.items()}
        if isinstance(value, list):
            return [remap(v) for v in value]
        if isinstance(value, str):
            import re
            return re.sub(r"\bs\.([A-Za-z0-9_]+)",
                          lambda m: aliases[m[1]] + "." + m[1], value)
        return value

    steps = remap(steps)
    package = {
        "grammar": {"alternatives": [[{"field": "code", "enum": list(rows)}]], "refuse": mod.ERROR},
        "tables": tables,
        "lookups": lookups,
        "vars": [{"name": k, "expr": aliases[k] + "." + k} for k in dimensions],
        "rules": [],
        "steps": steps,
        "insert": {"component": "${code}"},
    }
    return {"package": package, "dimension_vars": dimensions}

def sweep(rng, n):
    return ["C-TEK12-SET", "C-TFK12-P", "C-TFF8", "E-TLK8", "C-TBK6", "C-TEK012", "C-TEK12-"]

"""Data-only export description; publication still requires real spec checks."""
from runtime.table import read_csv, num
from . import table


def describe(gen):
    s = gen.module("spline")
    rows = read_csv(gen.dir / "data/nuts.csv")
    header = list(rows[0])
    columns = {k: "text" if k in ("size", "source", "page", "status") else "number" for k in header}
    data = [[r[k] if columns[k] == "text" else num(r[k]) for k in header] for r in rows]
    fields = [{"lit": "SP-"}, {"field": "size", "chars": "digits", "min_len": 1, "max_len": 2}, {"lit": "-"},
              {"field": "count", "chars": "digits", "min_len": 0, "max_len": 8}, {"field": "kind", "enum": ["RS", "FS"]},
              {"lit": "-"}, {"field": "groove", "int": {"min": 0, "max": 999999999999}}, {"lit": "-"},
              {"field": "length", "int": {"min": 0, "max": 999999999999}}, {"lit": "-"}, {"field": "accuracy", "enum": ["C", "H", "P"]},
              {"optional": [{"lit": "-"}, {"field": "solid", "enum": ["S"]}], "default": {"solid": ""}}]
    dims = {k: "${n." + k + "}" for k in header}
    steps = []
    for kind in ("RS", "FS"):
        for i in range(4):
            x = "${length/2-cnt.n*n.L/2+" + str(i) + "*n.L}"
            for cmd in s.nut_commands(kind, i, x, dims):
                steps.append(dict(cmd, when=f'kind == "{kind}" && cnt.n > {i}'))
    steps += [{"command": "solid.cylinder", "params": {"diameter": "${n.size}", "height": "${length}", "base": [0,0,0],
               "axis": "X", "operation": "new", "name": "Shaft envelope; tracks (appearance, approximate)", "body_name": "Shaft"}},
              {"command": "component.metadata.set", "params": {"component": "${code}", "part_number": "${code}", "description": "${desc}", "material": "Unspecified"}},
              {"command": "document.metadata.set", "params": {"values": {"part_number": "${code}", "description": "${desc}"}}}]
    # size is a text key; the cylinder diameter needs a numeric derived column.
    columns["shaft_d"] = "number"; header.append("shaft_d")
    for row in data:
        row.append(int(row[0]))
    steps[-3]["params"]["diameter"] = "${n.shaft_d}"
    # Numeric shaft size in the model's profile expressions too.
    for step in steps:
        def replace(x):
            if isinstance(x, str): return x.replace("${n.size}", "${n.shaft_d}")
            if isinstance(x, list): return [replace(v) for v in x]
            if isinstance(x, dict): return {k: replace(v) for k, v in x.items()}
            return x
        step["params"] = replace(step["params"])
    desc = ('concat("HIWIN linear ball spline ", code, "; ", kind, ", solid shaft, accuracy ", accuracy, ". ", '
            '"Nominal shaft and nut envelopes; ball tracks, bore detail, nut placement and shaft ends (appearance, approximate). ", '
            '"Lubrication holes, seals, balls and chamfers omitted. Source S1 p.5, p.25.")')
    return {"package": {
        "grammar": {"alternatives": [fields], "refuse": s.SHAPE},
        "tables": {"nuts": table(columns, ["size"], header, data),
                   "counts": table({"key": "text", "n": "number"}, ["key"], ["key", "n"], [["",1],["1",1],["2",2],["3",3],["4",4]])},
        "x-early-rules": [{"when": 'solid == ""', "refuse": "Hollow shaft bore dimensions are not published; select the solid shaft suffix -S"}],
        "lookups": [{"table": "nuts", "as": "n", "key": {"size": "size"}, "missing": "Catalogue sizes are 13, 16, 20, 25 and 32"},
                    {"table": "counts", "as": "cnt", "key": {"key": "count"}, "missing": "This generator supports one to four nuts (implementation limit)"}],
        "vars": [{"name": "code", "expr": "code_in"}, {"name": "desc", "expr": desc}],
        "rules": [{"when": "groove <= 0 || groove > length", "refuse": "Straight groove length must be positive and no greater than total shaft length"},
                  {"when": "groove < cnt.n*n.L", "refuse": "Straight groove region must fit the selected nuts without overlap"}],
        "steps": steps, "insert": {"component": "${code}"}}, "dimension_vars": ["length", "groove"]}


def sweep(rng, n):
    """Deterministic caller-supplied random sweep over supported and refused inputs."""
    return [f"SP-{rng.choice([12,13,16,20,25,32,40])}-{rng.choice(['','1','2','3','4','5'])}{rng.choice(['RS','FS','FSR'])}-{rng.choice([0,100,200,400,1000])}-{rng.choice([100,200,500,1000])}-{rng.choice(['C','H','P'])}-S" for _ in range(n)]

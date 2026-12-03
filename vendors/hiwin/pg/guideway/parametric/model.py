"""PG-only read-head envelope added to the unchanged guideway steel model."""
from runtime.parametric import limit_rules


def series():
    """Opt in to PG without changing the original guideway registry."""
    from gw_model import Series
    return Series("PGH", "pg", "hiwin.pg.guideway", "HWL", "CH",
                  {"H": "A", "W": "ABC", "L": "A"}, ("R",),
                  extra_columns=("W1", "L2", "head_bottom_approx", "head_top_approx"))


def extend(commands):
    def c(command, **params):
        return {"command": command, "params": params}

    native_names = any(
        x["command"] == "solid.extrude" and x["params"].get("body_name") == "Block 1"
        for x in commands
    )
    commands.insert(0, c("parameters.add", name="sensor_blocks", expression="1", unit=""))
    geometry = [
        c("parameters.comment", name="head_bottom_approx", comment="Appearance estimate; not a catalogue dimension or dimensional check"),
        c("parameters.comment", name="head_top_approx", comment="Appearance estimate; not a catalogue dimension or dimensional check"),
        c("solid.box", length="L2", width="W1", height="head_top_approx - head_bottom_approx",
          corner=["x0 + L1", "-W1 / 2", "head_bottom_approx"], operation="new",
          body_name="Read head 1", name="Read head envelope (appearance, approximate)"),
        c("solid.box", length="L2 + 2 mm", width="WR", height="HR - head_bottom_approx",
          corner=["x0 + L1 - 1 mm", "-WR / 2", "head_bottom_approx"], operation="cut",
          targets=["Read head 1"], name="Read head channel (appearance, approximate)"),
        c("solid.pattern.rectangular", features=["Read head envelope (appearance, approximate)", "Read head channel (appearance, approximate)"],
          dir1=[1, 0, 0], count1="sensor_blocks", spacing1="L + gap", name="Read heads",
          **({"body_name_template": "Read head {i}", "body_name_start": 2} if native_names else {})),
    ]
    at = next(i for i, x in enumerate(commands) if x["command"] == "config.configure")
    commands[at:at] = geometry
    for command in commands:
        params = command["params"]
        if command["command"] == "config.configure":
            params["params"].append("sensor_blocks")
        elif command["command"] == "config.rule":
            params["rules"].extend(limit_rules([{
                "id": "sensor-count", "name": "Sensor blocks belong to the rail's block count",
                "condition": {"type": "always"},
                "effect": {"type": "parameter_range", "parameter": "sensor_blocks",
                           "minimum": "1", "maximum": "blocks"},
            }]))
    return commands

"""Helpers shared by the parametric harnesses (vendors/<v>/<s>/<g>/parametric/run_codes.py): run solidcraft-cli on a command list,
call a generator package's Rhai through runtime/rhai-run, measure a design, and run a generator's own src/check.py against an inserted
part whose body has another name than the Python build's.

    cli(cmds, src=None, save=None) -> (results, error)
    rhai(pkg, fn, *args)           -> {"ok": ..., "value": ...} | {"ok": False, "reason", "message"}
    measure(sc, out_dir, tag)      -> {bodies, volume, area, faces, bbox, threads, names}
    spec_check(check_module, part, host_sc, out_dir, body_name, code) -> {rows, failed}
"""
from __future__ import annotations
import json, os, subprocess, tempfile
from pathlib import Path
from runtime import sc as scrun
from runtime.check import run_measure

ROOT = Path(__file__).resolve().parents[2]
RHAI = os.environ.get("RHAI_RUN", "rhai-run")

def _exit_text(tool, rc):
    """How a process ended when it printed no error: a signal (a memory cap or an OOM kill) is named, never left blank."""
    if rc < 0:
        return f"{tool} was killed by signal {-rc} (a memory cap or an out-of-memory kill)"
    if rc >= 128:
        return f"{tool} exited {rc} (killed by signal {rc - 128}: a memory cap or an out-of-memory kill)"
    return f"{tool} exited {rc} without an error message"

def cli(cmds, src=None, save=None, name="step", workdir=None, error_style="legacy"):
    d = Path(workdir or tempfile.mkdtemp())
    d.mkdir(parents=True, exist_ok=True)
    if (d / "r.json").exists(): (d / "r.json").unlink()
    (d / "s.json").write_text(json.dumps({"commands": cmds}))
    a = [scrun.CLI, "run", str(d / "s.json"), "--results", "--json-out", str(d / "r.json"), "--quiet"]
    if src: a += ["--in", str(src)]
    if save: a += ["--save", str(save)]
    r = subprocess.run(a, capture_output=True, text=True)
    out = json.loads((d / "r.json").read_text()) if (d / "r.json").exists() else {}
    err = out.get("error") if isinstance(out, dict) else None
    res = out.get("results") if isinstance(out, dict) else out
    if r.returncode and not err:
        # A failed run always carries an error: an empty one would read as success.
        err = (r.stderr.strip() or r.stdout.strip())[-1500:] or _exit_text("solidcraft-cli", r.returncode)
    return res, err

def rhai(pkg, fn, *args):
    env = dict(os.environ, FT_ROOT=str(ROOT))
    r = subprocess.run([RHAI, str(pkg), fn, *[json.dumps(a) for a in args]], capture_output=True, text=True, env=env)
    if r.stdout.strip():
        return json.loads(r.stdout)
    # No reply: the runner crashed or was killed. That is a failure with its cause, never a refusal with an empty message.
    return {"ok": False, "reason": "script_error", "message": r.stderr.strip()[-1500:] or _exit_text("rhai-run", r.returncode)}

def measure(sc_path, out_dir, tag, threads=True, include_threads=True):
    cmds = [{"command": "inspect.measure", "params": {}}] + ([{"command": "model.threads", "params": {}}] if threads else [])
    r = run_measure(sc_path, cmds, str(out_dir), tag)
    m = r[0]; b = m["bodies"]
    lo = [min(x["bbox"]["min"][i] for x in b) for i in range(3)]; hi = [max(x["bbox"]["max"][i] for x in b) for i in range(3)]
    th = sorted((round(t["start"], 3), round(t["end"], 3)) for t in (r[1]["threads"] if threads else []))
    return {"bodies": len(b), "volume": m["total"]["volume_mm3"], "area": m["total"]["area_mm2"], "faces": m["total"]["faces"],
            "bbox": [round(h - l, 4) for l, h in zip(lo, hi)], **({"threads": th} if include_threads else {}), "names": [x["name"] for x in b]}

def subst(o, old, new):
    """The spec check names the body after the code (the Python build does); the inserted body keeps the model's own name:
    rename the `body` references only."""
    if isinstance(o, dict): return {k: (new if k == "body" and v == old else subst(v, old, new)) for k, v in o.items()}
    if isinstance(o, list): return [subst(v, old, new) for v in o]
    return o

def spec_check(mod, part, host_sc, out, body, code):
    """Run `mod.check(part, host_sc, out)` with every body reference renamed from `code` to `body`."""
    orig = mod.run_measure
    mod.run_measure = lambda sc, cmds, o, name: orig(sc, subst(cmds, code, body), o, name)
    try:
        R = mod.check(part, host_sc, str(out))
    finally:
        mod.run_measure = orig
    bad = [r for r in R.rows if not r[0]]
    return {"rows": len(R.rows), "failed": [f"{r[1]}: spec {r[2]} got {r[3]}" for r in bad]}

from functools import lru_cache

@lru_cache(maxsize=1)
def supports_link_parameters():
    """Inspect the JSON command catalogue once per harness process."""
    r = subprocess.run([scrun.CLI, "commands"], capture_output=True, text=True, check=True)
    commands = json.loads(r.stdout)
    def contains(value):
        if isinstance(value, str): return value == "component.set_link_parameters"
        if isinstance(value, list): return any(contains(x) for x in value)
        if isinstance(value, dict): return any(contains(k) or contains(v) for k, v in value.items())
        return False
    return contains(commands)


def limit_rules(rules):
    """Enable edit enforcement only on hosts exposing the #23175 link surface."""
    if not any(r.get("effect", {}).get("type") in {"parameter_range", "allow_parameter_values"} for r in rules):
        return rules
    if not supports_link_parameters():
        return rules
    return [dict(r, enforce_on_edit=True) if r.get("effect", {}).get("type") in
            {"parameter_range", "allow_parameter_values"} else r for r in rules]

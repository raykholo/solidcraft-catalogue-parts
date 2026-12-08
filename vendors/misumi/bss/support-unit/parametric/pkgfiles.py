"""Generate the native package's catalogue tables and manifest."""
import json
import shutil
from pathlib import Path
from runtime.table import read_csv
from runtime.parametric.manifest import write_manifest

def write(pkg, folder):
    pkg = Path(pkg)
    data = Path(folder) / "data"
    (pkg / "tables").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(data / "dims.csv", pkg / "tables/dims.csv")
    rows = read_csv(data / "dims.csv")
    lines = [
        'format = "solidcraft-generator/2"',
        'id = "support-unit"',
        'name = "MISUMI Economy ball screw support housing"',
        'license = "CC0-1.0"',
        'model = "support-unit.sc"',
        '',
        '[parameters]',
        'code = { type = "choice", values = ' + json.dumps([r["code"] for r in rows]) + ' }',
        '',
        '[[template]]',
        'pattern = "{code}"',
        '',
        '[[template]]',
        'pattern = "{raw}"',
    ]
    for r in rows:
        lines.extend([
            '', '[rows.' + json.dumps(r["code"]) + ']',
            'source = ' + json.dumps(r["source"]),
            'page = ' + json.dumps(r["page"]),
            'status = "verified"',
        ])
    write_manifest(pkg / "generator.toml", "\n".join(lines) + "\n",
                   {"raw": {"type": "text", "min": 1, "max": 128, "escape": "[ -~]"}})

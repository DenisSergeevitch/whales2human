"""Post hoc fixed-design shifts of outcome magnitudes; not physical trajectories."""
import importlib.util
import json
from pathlib import Path
import sys
import types

spec = importlib.util.spec_from_file_location("frozen", Path(__file__).with_name("score.py"))
frozen = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = frozen
# The frozen module imports the RDA reader for decoding; this replay uses cases only.
sys.modules.setdefault("rdata", types.ModuleType("rdata"))
spec.loader.exec_module(frozen)
with open(sys.argv[1], encoding="utf-8") as f:
    rows = [r for r in json.load(f)["panels"]["pair_0"] if r["reason"] == "ok"]


def gain(delta, selected):
    modified = [dict(r, y=r["y"] + delta * int(j in selected)) for j, r in enumerate(rows)]
    result = frozen.losses(modified, ("D", "D+A"))["models"]
    return result["D"]["overall"] - result["D+A"]["overall"]


marks = {j for j, r in enumerate(rows) if r["mark"] == 1}
assert len(rows) == 224 and len(marks) == 45
for delta in (0, 5, 10, 15, 20, 23.13, 29.02, 40):
    print("all", delta, round(gain(delta, marks), 6), flush=True)
for group in ("241", "182"):
    selected = {j for j in marks if rows[j]["group"] != group}
    print("unchanged in", group, "marks shifted", len(selected),
          [(d, round(gain(d, selected), 6)) for d in (15, 20, 29.02, 40)], flush=True)

streams = {}
for j, r in enumerate(rows):
    streams.setdefault((r["session"], r["key"].split(":")[1]), []).append(j)
for stream in streams.values():
    stream.sort(key=lambda j: rows[j]["t"])
for step in (-1, 1):
    moved = set()
    for stream in streams.values():
        for pos, j in enumerate(stream):
            if j in marks:
                moved.add(stream[(pos + step) % len(stream)])
    print("placement", step, "marks", len(moved),
          [(d, round(gain(d, moved), 6)) for d in (15, 20, 40)], flush=True)

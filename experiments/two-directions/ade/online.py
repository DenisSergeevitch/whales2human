"""Rebuild chains without retrospective screens, within the same recordings."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from runpy import run_path

import numpy as np

sc = run_path(str(Path(__file__).with_name("predict.py")))
w = sc["win"]
track = w["read"]["tracks"]


def job(args):
    folder, events, (name, f, r) = args
    with np.load(folder / (name + ".npz")) as z:
        x = z["x"]
    a = track(x, True)
    for t in [120, int(float(f["seconds"]) // 40) * 20]:
        end = x[:, 0].searchsorted(t)
        b = track(x[:end], True)
        trimmed = [i[i < end] for i in a if len(i) >= 18 and i[17] < end]
        b = [i for i in b if len(i) >= 18]
        assert len(trimmed) == len(b) and all(np.array_equal(i, j) for i, j in zip(trimmed, b))
    h = {i[0]: x[i] for i in a if len(i) >= 22}
    return list(w["assemble"](name, f, r, folder, events, True, h))


def build(folder):
    events = w["event_ids"](folder)
    jobs = list(w["read"]["roster"](folder))
    with ProcessPoolExecutor(3) as pool:
        return [i for out in pool.map(job, [(folder, events, j) for j in jobs]) for i in out]


if __name__ == "__main__":
    rows = build(Path(sys.argv[1]))
    print("prefix checks passed twice in each file")
    w["support"](rows)
    for screened in [False, True]:
        v = [r for r in rows if r["c"] is not None and not (screened and r["risky"])]
        sc["report"]("available " + str(screened), [r for r in v if r["ok"]], True)
        sc["report"]("missing " + str(screened), v, missing=True)

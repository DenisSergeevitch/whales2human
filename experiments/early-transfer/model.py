"""Fit on S01 alone, before reading any transfer opportunities."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
import json
from math import isfinite, log
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
LABELS = ["1+1+3", "2+3", "5R1", "5R2"]
MIN = D(".015")
PINS = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def table(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[path.name]:
        raise ValueError(path.name)
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def catalogue(path):
    values, labels = [], []
    for r in table(path):
        if (r["Clan"] != "EC1" or r["nClicks"] != "5" or r["CodaType"] not in LABELS
                or not 2005 <= int(r["Date"][-4:]) <= 2012):
            continue
        g = [float(r[f"ICI{k}"]) for k in range(1, 10)]
        if all(isfinite(x) and x >= .015 for x in g[:4]) and not any(x > 0 for x in g[4:]):
            values.append(g[:4])
            labels.append(r["CodaType"])
    assert len(labels) == 2614
    x = np.log(values)
    return dict(centers=[x[np.array(labels) == k].mean(0).tolist() for k in LABELS],
                var=x.var(0).tolist())


def flags(reader, g):
    if not g or min(g) < MIN:
        return [0]*4
    k = len(g)
    delta = np.log(list(map(float, g))) - np.array(reader["centers"])[:, :k]
    dist = (delta**2 / reader["var"][:k]).sum(1)
    best = dist == dist.min()
    return best.astype(int).tolist() if sum(best) == 1 else [0]*4


class Call(NamedTuple):
    file: str
    line: int
    role: int
    t: tuple

    def before(self, cutoff):
        return [b-a for a, b in zip(self.t, self.t[1:5]) if b < cutoff]


def csv_calls(path, tag=None):
    calls = []
    for i, r in enumerate(table(path), 2):
        if tag and r["Tag"] != tag:
            continue
        gaps = [D(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
        assert all(g >= 0 for g in gaps)
        t = tuple(accumulate(gaps, initial=D(r["TsTo"])))
        calls.append(Call(r["REC"].split("_")[0], i, int(r["Whale"]), t))
    return calls


def select(calls, width, reader):
    w = D(width)/1000
    queue, issued = [], []
    flow = Counter()
    for y in sorted(calls, key=lambda c: (c.file, c.t[0], c.line)):
        t = y.t[0]
        queue = [h for h in queue if h.file == y.file and t-h.t[0] <= 20]
        a = queue[-1] if queue else None
        queue.append(y)
        if not a or a.role == y.role or not 0 < t-a.t[0] <= 5:
            flow["pair"] += 1
            continue
        if len(y.t) > 1 and y.t[1] <= t+D(".150"):
            flow["closed"] += 1
            continue
        g = a.before(t+w)
        if not g or min(g) < MIN or a.t[1] < t:
            flow["update"] += 1
            continue
        past = [h for h in queue if h.t[0] < a.t[0]]
        lag = t-a.t[0]
        x = [log(lag), int(a.role == 1), int(y.role == 1),
             len(past), sum(h.role == y.role for h in past)]
        for role in (a.role, y.role):
            h = next((h for h in reversed(past) if h.role == role), None)
            prefix = h.before(t) if h else []
            x += [int(bool(h)), float(t-h.t[0]) if h else 0, len(prefix)]
            x += [log(v) if v >= MIN else 0 for v in prefix] + [0]*(4-len(prefix))
            x += flags(reader, prefix)
        x += [0, len(g), float(lag), float(lag)**2]
        issued.append((a, y, lag, x, g[0]))
    assert len(issued)+sum(flow.values()) == len(calls)
    return issued, [len(calls), flow["pair"], flow["closed"], flow["update"], len(issued)]


def answer(y):
    return min(.5, float(y.t[1]-y.t[0])) if len(y.t) > 1 else .5


def features(x, g, reader):
    return [x, x+flags(reader, [g]), x+[log(g)]]


def fit(rows, reader):
    y = np.array([answer(row[1]) for row in rows])
    models = []
    for col in zip(*(features(x, g, reader) for _, _, _, x, g in rows)):
        x = np.asarray(col)
        scale = x.std(0)
        scale[scale < 1e-10] = 1
        z = (x-x.mean(0))/scale
        beta = np.linalg.solve(z.T@z+20*np.eye(z.shape[1]), z.T@(y-y.mean()))/scale
        models.append([float(y.mean()-x.mean(0)@beta), *beta.tolist()])
    return models


def train(root):
    reader = catalogue(root/"DominicaCodas.csv")
    calls = csv_calls(root/"sperm-whale-dialogues.csv")
    result = {"reader": reader}
    for width, n in [(50, 49), (125, 125)]:
        rows, flow = select(calls, width, reader)
        assert len(rows) == n
        print(width, *flow)
        result[str(width)] = fit(rows, reader)
    return result


def signature(state):
    # Check coefficients to eight decimals without shipping a fitted model.
    numbers = [*state["reader"]["var"], *sum(state["reader"]["centers"], []),
               *sum(state["50"], []), *sum(state["125"], [])]
    return sha256(",".join(f"{round(float(t), 8)+0:.8f}" for t in numbers).encode()).hexdigest()


def load(root):
    state = json.loads((root/"fixed.json").read_text())
    if signature(state) != EXPECTED:
        raise ValueError("Check frozen training results")
    return state


EXPECTED = "3de47f4b61ca0b4ba07017f1b6e40472cee7f861affc9b0f39d33047960febc8"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    v = train(root)
    if signature(v) != EXPECTED:
        raise ValueError("S01 fits changed")
    path = root/"fixed.json"
    if not path.exists():
        path.write_text(json.dumps(v, indent=2, allow_nan=False)+"\n")
    load(root)
    print("S01 fits match", EXPECTED)

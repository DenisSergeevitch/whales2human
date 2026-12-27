"""Shared by tags.py, birth.py and made_up.py. Rules are in plan.md, in words. NumPy, SciPy, xlrd."""
import collections
import csv
import hashlib
import pathlib

import numpy as np

SHA = {k: v for v, k in (line.split() for line in pathlib.Path(__file__).resolve().with_name("data.sha256").read_text().splitlines() if line.strip())}
FAST = 0.5      # s, first to fifth click, the published line of W02
EVEN = 2.5      # longest gap over shortest gap of a quick even five
LINE = 0.05     # share of calls that decides
GUARD = 0.3     # s around a call in which no click of another call may fall
BLOCK = 300.0   # s, the piece of a recording that is drawn as a whole


def check(path):
    path = pathlib.Path(path)
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    assert SHA[path.name] == got, f"{path.name}: another version"
    return path


def quick_opening(gaps):
    """W02: five clicks or more, first to fifth in under 0.5 s"""
    return len(gaps) >= 4 and sum(gaps[:4]) < FAST


def quick_five(gaps):
    """like 5R1: exactly five clicks in under 0.5 s, gaps fairly even"""
    return len(gaps) == 4 and sum(gaps) < FAST and max(gaps) <= EVEN * min(gaps)


def alone(calls):
    """calls: list of (start, gaps) of one recording. True where no click of another call falls from GUARD before the first to GUARD after the last click."""
    marks = sorted((t, i) for i, (s, g) in enumerate(calls) for t in s + np.r_[0, np.cumsum(g)])
    T, I = np.array([m[0] for m in marks]), np.array([m[1] for m in marks])
    out = []
    for i, (s, g) in enumerate(calls):
        a, b = np.searchsorted(T, s - GUARD), np.searchsorted(T, s + sum(g) + GUARD)
        out.append(bool((I[a:b] == i).all()))
    return out


def share(y, block, rng, draws=2000):
    """share of true in y with a 95% range from drawing whole blocks"""
    y, (_, b) = np.asarray(y, float), np.unique(block, return_inverse=True)
    k, n = np.bincount(b, y), np.bincount(b)
    w = rng.multinomial(len(n), np.full(len(n), 1 / len(n)), size=draws)
    r = (w @ k) / np.maximum(w @ n, 1)
    return y.mean(), *np.quantile(r, [.025, .975])


def rows_of(recs, test):
    """recs: {recording: [(start, gaps), ...]}. Rows (hit, block, recording, alone) for calls of five clicks or more."""
    out = []
    for name, calls in recs.items():
        for (s, g), a in zip(calls, alone(calls)):
            if len(g) >= 4:
                out.append((test(g), f"{name}/{int(s // BLOCK)}", name, a))
    return out


def reading(rows, rng):
    """ABOVE: the whole range lies above LINE for all calls and for calls alone. BELOW: it lies below LINE for all calls.
    Either way no single recording may turn the side. Otherwise UNDECIDED."""
    shown = []
    for only in (False, True):
        v = [r for r in rows if r[3] or not only]
        shown.append((len(v), sum(r[0] for r in v), *share([r[0] for r in v], [r[1] for r in v], rng)))
    without = [np.mean([r[0] for r in rows if r[2] != name]) for name in {r[2] for r in rows}]
    if min(shown[0][3], shown[1][3]) > LINE and min(without) > LINE:
        return "ABOVE", shown
    if shown[0][4] < LINE and max(without) < LINE:
        return "BELOW", shown
    return "UNDECIDED", shown


def birth(path):
    """the Haifa table of 8 July 2023. Gaps are read up to the first empty or zero field; a later gap makes the row broken."""
    recs, broken = collections.defaultdict(list), 0
    for r in csv.DictReader(open(check(path))):
        g = []
        for k in range(1, 40):
            x = r.get(f"ICI{k}") or "0"
            g.append(0.0 if x == "NaN" else float(x))
        n = next((i for i, x in enumerate(g) if x <= 0), len(g))
        if any(x != 0 for x in g[n:]):
            broken += 1
            continue
        recs[int(r["Recording"][-3:])].append((float(r["TfS"]), g[:n]))
    return {k: sorted(v, key=lambda c: c[0]) for k, v in sorted(recs.items())}, broken


def boats(folder, names):
    """Haifa sheets of single boat recordings: one row per call, click times in seconds"""
    import xlrd
    recs = {}
    for name in names:
        s = xlrd.open_workbook(str(check(pathlib.Path(folder) / f"{name}.xls"))).sheet_by_index(0)
        calls = []
        for i in range(s.nrows):
            t = [x for x in s.row_values(i) if isinstance(x, float)] or []
            if not t:
                t = [float(x) for x in s.row_values(i) if str(x).replace(".", "", 1).isdigit()]
            t = sorted(set(t))
            if len(t) >= 2:
                calls.append((t[0], list(np.diff(t))))
        recs[name] = sorted(calls, key=lambda c: c[0])
    return recs


SURFACE = (277, 278, 279, 280, 281, 282, 283, 285, 286)      # ends at least 20 min before the first feeding dive
UNSEEN = (277, 278, 281, 285, 286)                           # not among the forecasts printed by T-237
AFTER = (290, 291, 292, 293, 294)                            # begins after the first feeding dive
UNIT_A = {"CETI23-070": "03-01", "CETI23-086": "03-02", "CETI23-104": "03-03", "CETI23-109": "03-04", "CETI23-116": "03-04",
          "CETI23-131": "03-05", "CETI23-157": "03-07", "CETI23-184": "03-10", "CETI23-192": "03-10"}

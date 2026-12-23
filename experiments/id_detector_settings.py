"""Exploratory T-1477 sensitivity. Keep the original detector module intact."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt
import xlrd


def stricter(x):
    z = sosfiltfilt(d["SOS"], x)
    scale = []
    for i in range(0, len(z), 9600):
        b = z[i:i+9600]
        scale.append(max(1e-12, np.median(abs(b-np.median(b)))/.67448975))
    a = abs(z)
    peaks = np.flatnonzero((a[1:-1] > a[:-2]) & (a[1:-1] >= a[2:])) + 1
    peaks = peaks[a[peaks] >= 24*np.asarray(scale)[peaks//9600]]
    blocked = np.zeros(len(x), bool)
    kept = []
    for k in peaks[np.argsort(-a[peaks], kind="stable")]:
        if not blocked[k]:
            kept.append(k)
            blocked[max(0, k-960):k+961] = True
    return np.array(sorted(kept), dtype=int)


def match(path, peaks, ms):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    rows = {}
    for i in range(sheet.nrows):
        seq = tuple(round(v*96000) for v in sheet.row_values(i) if isinstance(v, (int, float)))
        if seq:
            rows.setdefault(seq, i)
    marks = sorted((t, i, j) for seq, i in rows.items() for j, t in enumerate(seq))
    edges = []
    for j, (t, _, _) in enumerate(marks):
        low, high = np.searchsorted(peaks, [t-96*ms, t+96*ms+1])
        edges.extend((abs(t-peaks[k]), k, j) for k in range(low, high))
    used, found = set(), {}
    for _, k, j in sorted(edges):
        if k not in used and j not in found:
            used.add(k)
            found[j] = k
    if ms == 2:
        assert found == d["align"](path, peaks)[2]
    return len(marks), found


def score(files, peaks, query, tls, ref, groups, ms):
    links = {}
    marks = 0
    for name in files:
        count, links[name] = match(files[name][".xls"], peaks[name], ms)
        marks += count
    alerts = Counter(r["name"] for r, y in zip(query, tls) if y)
    labels = {(r["name"], r["k"]): y for r, y in zip(query, tls)}
    total, intact, hits, losses = Counter(), Counter(), Counter(), Counter()
    for r in ref:
        if not r["y"]:
            continue
        name = r["name"]
        total[name] += 1
        seq = [links[name].get(r["k"]+i) for i in range(4)]
        if None in seq:
            losses["missing"] += 1
        elif seq != list(range(seq[0], seq[0]+4)):
            losses["interrupted"] += 1
        elif (name, seq[0]) not in labels:
            losses["ineligible"] += 1
        else:
            intact[name] += 1
            y = labels[name, seq[0]]
            if y == r["y"]:
                hits[name] += 1
            else:
                losses["wrong" if y else "withheld"] += 1
    n, m, c = sum(total.values()), sum(alerts.values()), sum(hits.values())
    assert marks == 5820 and n == 592 == c + sum(losses.values())
    print("ms", ms, "missed marks", marks-sum(map(len, links.values())),
          "intact", sum(intact.values()), losses, "hits/alerts", c, m,
          "P R F1", c/m, c/n, 2*c/(n+m))
    for label, ct in (("positive", total), ("intact", intact), ("hit", hits)):
        print(label, "files", len(ct), "groups", len({groups[name] for name in ct}))
    if ms == 2:
        for name in sorted(files):
            print("file", name, groups[name], total[name], intact[name], hits[name], alerts[name])
        for g in sorted(set(groups.values())):
            print("group", g, *[sum(ct[f] for f in files if groups[f] == g)
                                for ct in (total, intact, hits, alerts)])


if __name__ == "__main__":
    root, helper = map(Path, sys.argv[1:])
    original = Path(__file__).with_name("id_detector.py")
    assert sha256(original.read_bytes()).hexdigest() == "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59"
    assert sha256(helper.read_bytes()).hexdigest() == "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9"
    d = runpy.run_path(str(original))
    h = runpy.run_path(str(helper))
    train, _, audio, cuts, _ = h["load"](root, False)
    ref, blocks, other, signals, lost = h["load"](root, True)
    assert not (audio & other or cuts & signals or lost)
    groups = {name: min(block) for name, block in blocks.items()}
    for detector in (d["detect"], stricter):
        print("setting", detector.__name__)
        # Replace only the callable in the private runpy namespace.
        d["proposals"].__globals__["detect"] = detector
        files, detected, query, lengths = d["proposals"](root, h, cuts)
        tls = h["predict"](train, query)[:, 2]
        print("detections", sum(map(len, detected.values())), "queries", len(query))
        for tolerance in (1, 2, 4):
            score(files, detected, query, tls, ref, groups, tolerance)

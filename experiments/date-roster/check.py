"""Conditional date shifts with a common identity roster."""
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d


def links(d, samples, lib):
    # Follow T-1011 in using strict peaks to propose offsets. Compare all channels.
    index = defaultdict(list)
    catalogue = {}
    duplicates = set()
    parents = {}

    def find(x):
        while x != parents[x]:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    for _, r, *_ in samples:
        clip, line = int(r["clip"]), r["line"]
        parents[clip] = clip
        parents[find(clip)] = find(catalogue.setdefault(line, clip))
        pcm, rate = lib["read_pcm"](str(d/f"{clip}.wav"))
        a = abs(pcm[:, 0].astype(np.int32))
        width = int(np.ceil(.001*rate))
        maxima = maximum_filter1d(a, 2*width+1)
        hits = np.flatnonzero((a == maxima) & (a > 0))
        checked = set()
        total = 0
        for i in hits[np.argsort(-a[hits], kind="stable")[:3000]]:
            if i < 8 or i+8 >= len(a) or (a[max(0, i-width):i+width+1] == a[i]).sum() != 1:
                continue
            key = rate, pcm.shape[1], pcm[i-8:i+8].tobytes()
            for other, j in index[key]:
                delta = i-j
                if other == clip or (other, delta) in checked:
                    continue
                checked.add((other, delta))
                x, _ = lib["read_pcm"](str(d/f"{other}.wav"))
                left, right = max(0, -delta), min(len(pcm)-delta, len(x))
                equal = (x[left:right] == pcm[left+delta:right+delta]).all(axis=1)
                breaks = np.r_[-1, np.flatnonzero(~equal), len(equal)]
                spans = np.flatnonzero(np.diff(breaks)-1 >= .05*rate)
                if any(len(np.unique(x[left+breaks[k]+1:left+breaks[k+1], 0])) >= 16 for k in spans):
                    parents[find(other)] = find(clip)
                    duplicates.add((other, clip))
            index[key].append((clip, int(i)))
            total += 1
            if total == 300:
                break
    components = defaultdict(list)
    for record in samples:
        components[find(int(record[1]["clip"]))].append(record)
    print("audio edges, components, cross-date components", len(duplicates), len(components),
          sum(len({s[1]["date"] for s in block}) > 1 for block in components.values()))
    return [min(block, key=lambda s: int(s[1]["clip"])) for block in components.values()
            if len({s[1]["date"] for s in block}) == 1]


def report(tag, rows):
    print(tag, "n dates names", len(rows), len({r["date"] for r in rows}),
          len({r["id"] for r in rows}))


def roster(rows, keep_format):
    fields = ["kind", "n"] + (["fmt"] if keep_format else [])
    same = defaultdict(list)
    across = defaultdict(list)
    for r in sorted(rows, key=lambda x: x["clip"]):
        key = tuple(r[k] for k in fields)
        same[(r["date"], key), r["id"]].append(r)
        across[key, r["id"]].append(r)
    groups = defaultdict(list)
    for (cell, ident), inside in same.items():
        day, key = cell
        others = [r for r in across[key, ident] if r["date"] != day]
        if len(inside) >= 2 and others:
            groups[cell].append([inside[0], inside[1], others[0]])
    keep = {c: sorted(v, key=lambda x: x[0]["id"]) for c, v in groups.items() if len(v) >= 2}
    eligible = [t[0] for cell in keep.values() for t in cell]
    # Independently count files giving the required within/outside support.
    verified = set()
    for r in rows:
        peers = [s for s in rows if s["id"] == r["id"]
                 and all(s[k] == r[k] for k in fields)]
        count = sum(s["date"] == r["date"] for s in peers)
        if len(peers) > count >= 2:
            verified.add((r["date"], tuple(r[k] for k in fields), r["id"]))
    assert len(verified) == sum(map(len, groups.values()))
    print("roster with format", keep_format, "eligible names before pairing", len(verified),
          "cells before after", len(groups), len(keep))
    report("queries", eligible)
    return keep

def evaluate(cells):
    daily = defaultdict(list)
    for (date, key), triples in sorted(cells.items()):
        results = []
        for field in ("ici", "joint", "back"):
            q = np.array([t[0][field] for t in triples])
            for arm in (1, 2):
                x = np.array([t[arm][field] for t in triples])
                sd = x.std(axis=0)
                sd[sd == 0] = 1.
                distances = np.sum(((q[:, None, :] - x)/sd)**2, axis=2)
                winner = np.argmin(distances, axis=1)
                for j, item in enumerate(q):
                    manual = [sum(((a-b)/s)**2 for a, b, s in zip(item, row, sd)) for row in x]
                    np.testing.assert_allclose(manual, distances[j], atol=1e-9, rtol=1e-9)
                    assert np.isclose(min(manual), manual[winner[j]])
                results.append(np.mean(winner == np.arange(len(q))))
        daily[date].append(results)
    if not daily:
        print("No matched comparisons")
        return
    print("columns intervals, joint, background each same date, other date, loss")
    def show(label, values):
        a = np.mean(values, axis=0).reshape(-1, 2)
        row = np.column_stack([a, a[:, 0]-a[:, 1]])
        print(label, *(f"{z:.6f}" for z in row.ravel()))
    for day, values in daily.items():
        show(day, values)
    means = {d: np.mean(v, axis=0) for d, v in daily.items()}
    show("overall", list(means.values()))
    if len(daily) > 1:
        for omit in daily:
            show("omit-"+omit, [v for d, v in means.items() if d != omit])


def run(d, repo, path):
    check = hashlib.sha256(path.read_text(encoding="utf8").encode()).hexdigest()
    if check != "400c4f6939162208c5d04fe594c5d8089a98e653a2e29da910b99b40b40e3126":
        raise ValueError("Use the pinned background-unit helper")
    collect = runpy.run_path(str(path))["collect"]
    lib = runpy.run_path(str(repo/"experiments/s07-join-audit/common.py"))
    dc = lib["load_dc"](d/"DominicaCodas.csv")
    with (d/"DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        table = dict(enumerate(csv.DictReader(f), 2))
    samples = collect(d, repo)
    rows = []
    for _, r, _, resampled, *_ in links(d, samples, lib):
        line = int(r["line"])
        ident = table[line]["IDN"].strip()
        if not (ident.isdigit() and int(ident) > 0 and r["kind"].strip()):
            continue
        ici = np.asarray(dc[line]["ici"])
        rows.append(dict(clip=int(r["clip"]), date=r["date"], id=int(ident), kind=r["kind"],
                         n=len(ici)+1, fmt=r["fmt"], ici=ici,
                         joint=np.r_[ici, resampled[0][0]], back=resampled[0][1]))
    report("named", rows)
    for fields in (("id",), ("id", "kind", "n"), ("id", "kind", "n", "fmt")):
        supported = [r for r in rows if any(r["date"] != s["date"] and
                     all(r[k] == s[k] for k in fields) for s in rows)]
        report("eligible-"+"-".join(fields), supported)
    cells = roster(rows, True)
    roster(rows, False)
    evaluate(cells)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

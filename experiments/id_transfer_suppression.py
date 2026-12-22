"""Post hoc #1508 directional suppression. Arguments as in id_transfer.py."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf
import xlrd

a = runpy.run_path(str(Path(__file__).with_name("id_transfer.py")))
m = a["m"]
ARMS = ("original", "forward", "reverse")


def thin(p):
    def greedy(seq):
        out = []
        for t in seq:
            if not out or abs(t-out[-1]) > 960:
                out.append(t)
        return np.array(out, dtype=int)

    early, late = greedy(p), greedy(p[::-1])[::-1]
    # Both greedy orders solve maximum cardinality for equal-length intervals.
    assert len(early) == len(late)
    assert np.all(np.diff(early) > 960) and np.all(np.diff(late) > 960)
    return p, early, late


def align(p, t):
    edges = []
    for j, b in enumerate(t):
        lo, hi = np.searchsorted(p, [b-192, b+193])
        edges.extend((abs(b-p[k]), k, j) for k in range(lo, hi))
    links, used = {}, set()
    for _, k, j in sorted(edges):
        if k not in links and j not in used:
            links[k] = j
            used.add(j)
    return links


def collect(results, query, corpus, group, name, x, marks, p, h, protected, seen):
    t = np.array([b for b, _, _ in marks], dtype=int)
    reference = {}
    for row in a["windows"](x, t, name, h, protected, seen):
        k = row["k"]
        reference[k] = h["label"]([i for _, i, _ in marks[k:k+4]])
    matched = set()
    for arm, peaks in zip(ARMS, thin(p)):
        links = align(peaks, t)
        if arm == "original":
            matched = set(links.values())
        assert set(links.values()) <= matched
        stats = results[corpus, group, arm]
        stats.update(peaks=len(peaks), matched=len(links), lost=len(matched)-len(links),
                     positive=sum(v > 0 for v in reference.values()))
        for r in a["windows"](x, peaks, name, h, protected, seen):
            seq = [links.get(i, -1) for i in range(r["k"], r["k"]+4)]
            j = seq[0]
            y = reference.get(j, -1) if seq == list(range(j, j+4)) else -1
            stats.update(windows=1, reachable=int(y > 0))
            query.append((corpus, group, arm, (name, j), y, r["x"][:15]))


def report(results, query, predictions, minutes):
    hits = defaultdict(set)
    for (corpus, g, arm, key, y, _), pred in zip(query, predictions, strict=True):
        if pred:
            k = corpus, g, arm
            results[k]["alerts"] += 1
            if y == pred:
                assert key not in hits[k]
                hits[k].add(key)
                results[k]["hits"] += 1

    def f1(r):
        return 2*r["hits"]/(r["positive"]+r["alerts"])

    for corpus, duration in minutes.items():
        groups = sorted({g for s, g, _ in results if s == corpus})
        assert len(groups) == (6 if corpus == "S07" else 14)
        print(corpus, duration, "minutes")
        pooled = []
        base = set().union(*(hits[corpus, g, "original"] for g in groups))
        for arm in ARMS:
            r = sum((results[corpus, g, arm] for g in groups), Counter())
            pooled.append(r)
            selected = set().union(*(hits[corpus, g, arm] for g in groups))
            assert len(selected) == r["hits"]
            print(arm, r, "gained lost", len(selected-base), len(base-selected),
                  "precision recall F1 nonmatches/min", r["hits"]/r["alerts"],
                  r["hits"]/r["positive"], f1(r), (r["alerts"]-r["hits"])/duration)
        expected = (116, 10, 9, 321) if corpus == "S07" else (592, 248, 131, 426)
        assert tuple(pooled[0][i] for i in ("positive", "reachable", "hits", "alerts")) == expected
        print("group positives original forward reverse omitted F1 differences vs original, reverse")
        for g in groups:
            rows = [results[corpus, g, arm] for arm in ARMS]
            b, f, r = [f1(total-part) for total, part in zip(pooled, rows)]
            print(g, rows[0]["positive"], *(f"{v['hits']}/{v['alerts']}" for v in rows),
                  f"{f-b:+.6f} {f-r:+.6f}")


def main(root, first, second, third, fourth):
    if sha256(fourth.read_bytes()).hexdigest() != "68c8f2f38d6310201e8bce04a5abb6cfdca1bdba6e0984b613b8c01c013b3768":
        raise ValueError("Use #1486 at afc03b405")
    w = runpy.run_path(str(fourth))
    h = w["pinned"](first, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    d = w["pinned"](second, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
    c = w["pinned"](third, "1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7")
    m["verify"](root)
    rows = m["load_rows"](root/m["S19A_NAME"])
    m["clusters"](rows)
    parts = a["segments"](root, rows)
    files, group, data, _, duration, train, protected = w["prepare"](root, h, d, c)
    assert len(train) == 2062
    results, query, seen = defaultdict(Counter), [], {}
    for g in sorted(set(group.values())):
        score, cutoff = w["event_fit"](data, sorted(n for n in group if group[n] != g))
        for n in sorted(n for n in group if group[n] == g):
            raw, features = data[n][:2]
            p = raw[score(features) >= cutoff]
            sheet = xlrd.open_workbook(str(files[n][".xls"])).sheet_by_index(0)
            seqs = {}
            for i in range(sheet.nrows):
                seq = tuple(round(v*96000) for v in sheet.row_values(i)
                            if isinstance(v, (int, float)))
                if seq:
                    seqs.setdefault(seq, i+1)
            marks = sorted((t, i, j) for seq, i in seqs.items() for j, t in enumerate(seq))
            x = sf.read(files[n][".wav"], always_2d=True)[0][:, 0].copy()
            collect(results, query, "Remote", g, n, x, marks, p, h, protected, seen)
    score, cutoff = w["event_fit"](data, sorted(data))
    allmarks = sorted((t, r["line"], k) for r in rows for k, t in enumerate(r["t"]))
    for n, seg in enumerate(parts):
        marks = [(round((t-seg["s"]/120000)*96000), i, j) for t, i, j in allmarks
                 if seg["s"] <= t*120000 < seg["end"]]
        x = seg["x"]
        times = d["detect"](x)
        z = score(c["describe"](x, times, d["SOS"])[0]) if len(times) else np.array([])
        collect(results, query, "S07", seg["cluster"], n, x, marks,
                times[z >= cutoff], h, protected, seen)
    prob = w["softmax"](np.stack([r["x"][:15] for r in train]),
                        np.array([r["y"] for r in train]), np.stack([r[-1] for r in query]))
    minutes = sum(r["end"]-r["s"] for r in parts)/(60*120000)
    report(results, query, w["decisions"](prob, True), {"S07": minutes, "Remote": duration})


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

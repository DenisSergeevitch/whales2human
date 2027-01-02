"""Post hoc influence of one disputed gap, using the original T-138 scorer."""
import runpy
from collections import Counter
import sys
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from audit import D, Hit, TAGS, calls, exclusive, report, span

parent = runpy.run_path(str(here.parent / "reply_gap_anchor.py"))
dates = {**parent["DEV"], **parent["LATER"]}


def replay(rows, label):
    records = {}
    groups = {}
    for c in rows:
        if c.tag in TAGS:
            key = dates[c.tag], c.rec
            start = float(c.start)
            end = start + sum(map(float, c.gaps))
            records.setdefault(key, []).append((c.line, c.role, start, end))
            groups.setdefault(key, []).append(c)
    data = parent["prepare"](records, [])
    m = parent["coda_median"](data)
    print(label, "records", len(data), "median", m)
    parent["report"](label, parent["score"](data, m))
    ref = median(c.duration for key in data for c in groups[key])
    hits = []
    for key in data:
        for a in groups[key]:
            for b in groups[key]:
                if a.role != b.role:
                    t = b.start - a.start
                    kind = exclusive(t, a.duration, ref)
                    if kind != "-":
                        hits.append(Hit(a, b, kind, t - a.duration))
    report(label, hits)
    wait = max(max(x.a.gaps) for x in hits)
    print("late by window", dict(Counter(x.kind for x in hits if x.h <= wait)))
    report(label + " clean", [x for x in hits if x.a.clean() and x.b.clean()])
    # Directly enumerate the changed row under every shift in decimal seconds.
    rec = groups["20140429", "sw119b001_1020"]
    a = next(c for c in rec if c.line == 3514)
    origin, length = span(rec)
    total = [0, 0]
    for b in rec:
        if b.role == a.role:
            continue
        for k in range(200):
            delta = 5 + k * (length - 10) / 200
            t = origin + (b.start - origin + delta) % length - a.start
            kind = exclusive(t, a.duration, ref)
            if kind != "-":
                total[kind == "S"] += 1
    print("line 3514", origin, length, "E and S expected", [v / 200 for v in total])


if __name__ == "__main__":
    rows = list(calls(sys.argv[1]))
    replay(rows, "original")
    i = next(i for i, a in enumerate(rows) if a.line == 3514)
    assert rows[i].gaps[-1] == D("6.95")
    rows[i] = rows[i]._replace(gaps=rows[i].gaps[:-1])
    replay(rows, "five")

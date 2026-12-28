"""Audit arrival order after re-matching paired opportunities for each screen."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
A = runpy.run_path(str(ROOT / "peak-restarts" / "audit.py"))
MODES = ("M", "S", "N", "B", "BL", "F")


def collect():
    export = A["Exports"](None, None)
    minutes, _ = A["load"](ROOT / "who-clicks", export)
    first = {line: local[0] for group in minutes.values() for line, local, _, _ in group}
    data = defaultdict(list)
    for t, site, key, targets in A["opportunities"](minutes, export):
        a, b, i, j = key
        x, y = first[a][i-1], first[b][j-1]
        assert x != y
        for mode in MODES:
            if mode == "BL" and site == "B" and t < A["MOVED"]:
                continue
            rows = list(A["coverage"](t, mode[0], targets))
            if len({r[1] for r in rows}) < 2:
                continue
            for receiver, arm, h, k in rows:
                u, v = targets[receiver]
                assert u.time != v.time
                n = int(h > 0) + int(k > 0)
                data[mode, arm].append((A["evening"](t), key, n,
                                        int((u.time < v.time) == bool(h)),
                                        int((x < y) == bool(h))))
    return data


def metrics(values):
    if not values:
        return [""] * 3
    drop = [(sum(values)-v)/(len(values)-1) for v in values] if len(values)>1 else []
    return [f"{mean(values):.6f}"] + ([f"{min(drop):.6f}", f"{max(drop):.6f}"] if drop else ["", ""])


def report(out, mode, arm, rows):
    events = defaultdict(list)
    for night, key, n, remote, local in rows:
        if n == 1:
            events[night, key].append((remote, local))
    days = defaultdict(list)
    for (night, _), hits in events.items():
        days[night].append(tuple(map(mean, zip(*hits))))
    for limit in (1, 10):
        keep = {d for d in days if len(days[d]) >= limit}
        sample = rows if limit == 1 else [r for r in rows if r[0] in keep]
        singleton = [r for r in sample if r[2] == 1]
        per_day = [tuple(map(mean, zip(*days[d]))) for d in sorted(keep)]
        out.writerow([mode, arm, limit, len(keep), len({r[1] for r in sample}),
                      sum(len(days[d]) for d in keep),
                      *(sum(r[2] == n for r in sample) for n in range(3)),
                      *(sum(r[i] for r in singleton) for i in (3, 4)),
                      *metrics([x for x,y in per_day]), *metrics([y for x,y in per_day]),
                      *metrics([x-y for x,y in per_day])])


if __name__ == "__main__":
    with redirect_stdout(io.StringIO()):
        data = collect()
    assert [len(data["M", arm]) for arm in "CW"] == [270, 301]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("mode arm min_events evenings matched_events singleton_events zero one two remote_hits local_hits remote remote_min remote_max local local_min local_max difference diff_min diff_max".split())
    for mode in MODES:
        for arm in "CW":
            report(out, mode, arm, data[mode, arm])

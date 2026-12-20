"""Can two strong earlier routes have separate peaks and distinguishable delay patterns?"""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import blind
import prior
from returntime import analysis
from tally import key, records


def apart(a, b):
    return min(abs(u - v) for u in a for v in b) > 100


def distinct(model, a, b, aa, bb):
    primary = apart(a, b) and blind.dsep(aa.primary, bb.primary, (a[-1] + b[-1]) / 200000) >= 6
    raw = {}
    groups = []
    for routes in (aa, bb):
        accepted = []
        for r in routes.routes:
            if not r.strong:
                continue
            for t in r.times:
                if t not in raw:
                    i = model.pp.searchsorted(t - 28)
                    assert abs(model.pp[i] - t) <= 28
                    raw[t] = int(model.pp[i])
            accepted.append((r, {raw[t] for t in r.times}))
        groups.append(accepted)
    separate = False
    for left, x in groups[0]:
        for right, y in groups[1]:
            if x & y:
                continue
            separate = True
            if primary and apart(left.times, right.times):
                mid = (left.times[-1] + right.times[-1]) / 200000
                if blind.dsep(left.d, right.d, mid) >= 6:
                    return "unique" if aa.unique and bb.unique else "apart"
    return "peaks" if separate else "shared"


def replay(root, folder, view):
    bands = {}
    for line in (prior.HERE / "prior-spacing.txt").read_text().splitlines():
        stem, *pairs = line.split()
        bands[stem] = [tuple(map(int, p.split("="))) for p in pairs]
    tests = defaultdict(list)
    for r in records(folder / f"earlier-{view}.csv"):
        if r["all_50"]:
            tests[key(r)].append(r)
    prev = ""
    for (name, b_marks, a_marks), rows in tests.items():
        if prev != name:
            print(name, flush=True)
            prev = name
        stem = name[:-6]
        a, b = (tuple(map(int, t.split())) for t in (a_marks, b_marks))
        cut = (4 * b[3] + 3 * median([b[j + 1] - b[j] for j in range(3)])) // 200000 * 50000
        companion = "B" if view == "C" else "A" if name.startswith("2023-12-01") else "C"
        left = blind.source(root / name)[:, :cut]
        right = blind.source(root / f"{stem}_{companion}.f32")[:, :cut]
        model = blind.Find(left, right, set(a[:3] + b[:3]), 100000)
        for r in rows:
            groups = []
            for label, ticks in (("a", a[:3]), ("b", b[:3])):
                model.clear()
                model.limit = (
                    100000
                    if r["band"] == "fixed"
                    else max(prior.gate(prior.ranges(bands[stem], t)[1]) for t in ticks)
                )
                route = model.paths(ticks, int(r["shift"]))
                assert len(route.routes) == int(r[label + "_broad"])
                assert sum(z.strong for z in route.routes) == int(r[label + "_strong"]) > 0
                groups.append(route)
            result = distinct(model, a[:3], b[:3], *groups)
            yield {k: r[k] for k in ("file", "b", "a", "day", "shift", "band", "early", "all_50", "two_50")} | {
                "pair": result
            }
        model.clear()


def count(rows, joined):
    print("strong / early / past half / past .75 / scored / positive 50 / positive 0")
    for band in ("track", "fixed"):
        for kind in ("real", "paired", "shifted"):
            group = []
            for r in rows:
                if r["band"] != band:
                    continue
                delta = int(r["shift"])
                alt = (0,) if not delta else (delta,)
                if kind == "real" and delta or kind == "paired" and delta or kind == "shifted" and not delta:
                    continue
                if kind == "paired":
                    alt = prior.SHIFTS[1:]
                for d in alt:
                    if kind != "real" and any(
                        joined[band, s, key(r)]["coverage"] != "full" or joined[band, s, key(r)]["crowded"]
                        for s in [d, 0]
                    ):
                        continue
                    group.append((r, joined[band, delta, key(r)]))
            print(band, kind, Counter(r["pair"] for r, _ in group))
            for keep in (
                ("shared", "peaks", "apart", "unique"),
                ("peaks", "apart", "unique"),
                ("apart", "unique"),
                ("unique",),
            ):
                sample = [(r, t) for r, t in group if r["pair"] in keep]
                early = [r for r, _ in sample if int(r["early"])]
                print(
                    keep[0],
                    len(sample),
                    len(early),
                    sum(float(r["all_50"]) > 0.5 for r in early),
                    sum(float(r["all_50"]) > 0.75 for r, _ in sample),
                    sum(t["scored"] for _, t in sample),
                    *(sum((t[rule] or 0) > 1e-6 for _, t in sample) for rule in ("all_50", "all_0")),
                )


if __name__ == "__main__":
    root, folder, letter = Path(sys.argv[1]) / "S09", Path(sys.argv[2]), sys.argv[3]
    rows = list(replay(root, folder, letter))
    with (folder / f"separate-{letter}.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    count(rows, analysis(folder, letter))

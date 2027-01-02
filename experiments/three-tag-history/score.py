"""One three-tag audit. Run from repository root with DATA as sole argument."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import accumulate, combinations, product
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06

OFF = {"a": 0, "b": 1224.22, "c": 2466.84}
TAGS = "abc"
LINKS = Path("tools/coda-pairs.csv")
IDS = {5151: "a", 5133: "b", 6070: "c"}


def inputs(folder):
    paths = [folder / "photos.xlsx", folder / "retagged.csv", LINKS]
    paths.extend(folder / "S06" / f"sw15_078{k}prh10.mat" for k in TAGS)
    plan = Path(__file__).with_name("plan.md").read_text()
    for path in paths:
        if hashlib.sha256(path.read_bytes()).hexdigest() not in plan:
            raise ValueError(f"Unrecognized input {path.name}")
    return paths


def history(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    by_meeting = defaultdict(lambda: defaultdict(set))
    for row in book["Pix"].iter_rows(min_row=2, values_only=True):
        ident, encounter, cluster = row[20], row[1], row[2]
        if ident not in IDS or row[19] != "DAL":
            continue
        if not all(isinstance(x, int) and x > 0 for x in (encounter, cluster)):
            continue
        day = date(*row[10:13])
        if date(2005, 1, 1) <= day < date(2015, 3, 19) and day != date(2010, 3, 5):
            by_meeting[day, encounter][IDS[ident]].add(cluster)
    book.close()
    triples = {k: v for k, v in by_meeting.items() if len(v) == 3}
    for x, y in combinations(TAGS, 2):
        pairs = [v for v in by_meeting.values() if x in v and y in v]
        print(x+y, "shared cluster / meetings, pair then trio",
              sum(bool(v[x] & v[y]) for v in pairs), len(pairs),
              sum(bool(v[x] & v[y]) for v in triples.values()), len(triples))
    result = {}
    days = {day for day, _ in triples}
    print("trio dates", len(days))
    for b in TAGS:
        x, y = TAGS.replace(b, "")
        delta = [sum(int(bool(v[x] & v[b])) - int(bool(v[y] & v[b]))
                     for (day, _), v in triples.items() if day != omit)
                 for omit in [None, *sorted(days)]]
        if min(delta) > 0 or max(delta) < 0:
            result[b] = x if delta[0] > 0 else y
        print("B", b, "margin", x, "minus", y, delta[0], "deletion range",
              (min(delta[1:]), max(delta[1:])) if days else None)
    return result


def events(path):
    rows = {}
    with path.open(encoding="utf-8-sig") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            if not row["Tag"].startswith("sw078"):
                continue
            tag = row["Tag"][-1]
            gaps = [float(row[f"ICI{k}"]) for k in range(1, int(float(row["nClicks"])))]
            ticks = list(accumulate(gaps, initial=float(row["TsTo"]) + OFF[tag]))
            rows[i] = tag, row["Focal"] == "1.0", ticks, gaps
    groups = {i: {i} for i in rows}
    with LINKS.open() as src:
        for link in csv.DictReader(src):
            if link["table"] == "S19A" and link["tag"].startswith("sw078"):
                joined = groups[int(link["line"])] | groups[int(link["other_line"])]
                for i in joined:
                    groups[i] = joined
    kept, excluded = {}, Counter()
    for i, group in groups.items():
        if i != min(group):
            continue
        seq = [rows[j] for j in sorted(group)]
        starts = [t[0] for _, _, t, _ in seq]
        if not all(2498 <= t < 18800 for t in starts):
            reason = "outside"
        elif len({r[0] for r in seq}) != len(seq):
            reason = "repeat"
        elif max(starts) - min(starts) > .2:
            reason = "spread"
        elif any(len(g) < 2 or not all(math.isfinite(x) and x >= .015 for x in g)
                 for _, _, _, g in seq):
            reason = "gaps"
        else:
            kept[i] = {r[0]: r for r in seq}
            continue
        excluded[reason, "components"] += 1
        excluded[reason, "rows"] += len(seq)
    print("rows", len(rows), "clicks", sum(len(t) for _, _, t, _ in rows.values()),
          "excluded", dict(excluded))
    print("kept", len(kept), "patterns", dict(sorted(Counter(
        ''.join(sorted(v)) for v in kept.values()).items())))
    print("number of focal credits", dict(Counter(sum(r[1] for r in v.values())
                                                   for v in kept.values())))
    return rows, kept


def pressure(paths, groups):
    data = {k: s06.loadmat(p, repair=["faults", "end"], variable_names=["p", "fs"],
                           squeeze_me=True) for k, p in zip(TAGS, paths, strict=True)}

    def at(k, t):
        m = data[k]
        return m["p"][math.floor((t - OFF[k]) * m["fs"])]
    for r in (2, 30):
        bounds = []
        for group in groups.values():
            if set(group) != {"b"}:
                continue
            t = group["b"][2][0]
            series = []
            for k, m in data.items():
                lo = math.ceil((t - OFF[k] - r)*m["fs"])
                hi = math.floor((t - OFF[k] + r)*m["fs"])
                series.append(m["p"][lo:hi+1])
            gap = min(series[0].min(), series[2].min()) - series[1].max()
            bounds.append(round(float((gap-20)/1550 - 10/1450 - .010), 4))
        print("  pressure delay bounds", r, bounds)
    return at


def third(rows, kept, depth):
    for z in TAGS:
        x, y = TAGS.replace(z, "")
        other = [t for k, _, times, _ in rows.values() if k != z for t in times]
        lone = [v[z][2] for v in kept.values() if set(v) == {z}]
        wet = [ts for ts in lone if min(depth(k, ts[0]) for k in (x, y)) >= 2]
        print(x+y, "both, first only, second only, neither",
              [sum((x in v, y in v) == p for v in kept.values())
               for p in [(1, 1), (1, 0), (0, 1), (0, 0)]])
        for name, calls in (("third", lone), ("both >=2m", wet)):
            print(z, name, len(calls), "clear (.2 .5 -30 +30)",
                  [sum(all(abs(t + shift - u) > tol for t in ts for u in other)
                       for ts in calls) for tol, shift in ((.2, 0), (.5, 0), (.2, -30), (.2, 30))])


def close(t, u):
    return 5 < abs(t[2] - u[2]) <= 180 and all(
        abs((t[i] - t[i-1]) - (u[i] - u[i-1])) <= .05 for i in (1, 2))


def support(b, kept):
    options = defaultdict(list)
    for i, v in kept.items():
        focal = [k for k in v if v[k][1]]
        if b in focal or len(focal) > 1:
            continue
        for a in focal or sorted(set(TAGS) - set(v) - {b}):
            times = v[b if b in v else a if a in v else min(v)][2]
            missing = "".join(name for k, name in [(a, "A"), (b, "B")] if k not in v)
            options[i].append((a, times, missing))
    print("B", b, "links by missing view", dict(Counter(
        (a, m or "-") for group in options.values() for a, _, m in group)))
    for allowed in [("",), ("", "B"), ("", "B", "A"), ("", "B", "A", "AB")]:
        counts = Counter()
        for i, j in combinations(options, 2):
            pairs = [(len(m+n), a, c, t, u, m, n)
                     for a, t, m in options[i] for c, u, n in options[j]
                     if a != c and m in allowed and n in allowed]
            if pairs:
                counts["any"] += 1
            near = [p for p in pairs if close(p[3], p[4])]
            if near:
                cost, _, _, _, _, m, n = min(near)
                counts[cost, *sorted([m or "-", n or "-"])] += 1
        print("  through", allowed[-1] or "observed", dict(counts))
    observed = [(i, a, t) for i in options for a, t, m in options[i] if not m]
    guesses = [(i, a, t) for i in options for a, t, m in options[i] if m == "A"]
    return observed, guesses


def assignments(guesses, edges, marks):
    choices = {i: sorted(a for j, a, _ in guesses if i == j) for i in sorted(marks)}
    print("  guessed endpoints, allowed tags and marked target",
          [(i, "".join(tags), marks[i]) for i, tags in choices.items()])
    print("  pairs", edges)
    scores = defaultdict(list)
    for labels in product(*choices.values()):
        label = dict(zip(choices, labels))
        diff = [marks[i]-marks[j] if label[i]=="b" else marks[j]-marks[i]
                for i, j in edges if label[i] != label[j]]
        scores[len(diff)].append(sum(diff))
    n = max(scores)
    print("  simultaneous pairs: assignments", {k: len(v) for k,v in sorted(scores.items())})
    print("  maximum roster b minus c, numerator range", min(scores[n]), max(scores[n]), "of", n)


def forecast(b, cues, rows, depths, leader, guesses):
    local = [(i, f, t) for i, (k, f, t, _) in rows.items() if k == b]
    rows_b = [v for _, f, v in local if f]
    roster, tally = [], Counter()
    for i, a, t in cues + guesses:
        if any(u is not t and any(t[0] - .002 <= s <= t[2] for s in u)
               for _, _, u in local):
            tally["overlap"] += 1
            continue
        prior = [(t[0]-u[0], j, u[-1]) for j, f, u in local if f and u[0] < t[0]]
        if not prior or not (1 <= min(prior)[0] <= 30 and min(prior)[2] < t[0]-.002):
            tally["history"] += 1
            continue
        d = depths(b, t[0])
        change = d - depths(b, t[0]-5)
        roster.append((i, a, t, min(prior)[0], d, int(change > 0)-int(change < 0)))
        tally["retained "+a] += 1
    print("  decisions including guesses" if guesses else "  decisions", dict(tally))
    scores = []
    observed = {i for i, _, _ in cues}
    possible = set()
    marks, edges = {}, []
    screened = Counter()
    for (i, a, t, age, d, move), (j, c, u, age2, e, move2) in combinations(roster, 2):
        if a == c or not close(t, u):
            continue
        key = tuple(sorted((i, j)))
        if key in possible:
            continue
        cost = int(i not in observed) + int(j not in observed)
        possible.add(key)
        screened[cost, "prior"] += 1
        if abs(age-age2) > 2:
            continue
        screened[cost, "age"] += 1
        if abs(d-e) > 5 or move != move2:
            continue
        screened[cost, "depth and motion"] += 1
        if cost == 2:
            edges.append(key)
            for component, times in ((i, t), (j, u)):
                marks[component] = int(any(times[2] < v[0] <= times[2]+5 for v in rows_b))
        if cost:
            if cost == 1:
                print("  observed vs guessed", i, j,
                      [any(x[2] < v[0] <= x[2]+5 for v in rows_b) for x in (t, u)])
            continue
        print("  matched", i, j)
        if leader:
            hits = [any(f and x[2] < v[0] <= x[2]+5 for _, f, v in local) for x in (t, u)]
            scores.append(hits if leader == a else hits[::-1])
    if guesses:
        print("  pairs by guesses after B checks", dict(screened))
    if edges:
        assignments(guesses, edges, marks)
    if scores:
        l, r = map(sum, zip(*scores))
        print("  lead, other, n, gain, reverse", l, r, len(scores),
              (l-r)/len(scores), (r-l)/len(scores))
    else:
        print("  abstain")


if __name__ == "__main__":
    photos, audio, _, *mats = inputs(Path(sys.argv[1]))
    ranks = history(photos)
    data, groups = events(audio)
    p = pressure(mats, groups)
    third(data, groups, p)
    for recipient in TAGS:
        observed, guesses = support(recipient, groups)
        forecast(recipient, observed, data, p, ranks.get(recipient), [])
        forecast(recipient, observed, data, p, ranks.get(recipient), guesses)

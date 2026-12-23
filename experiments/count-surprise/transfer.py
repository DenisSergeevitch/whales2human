"""T-1741 transfer. Train only on the seven original dates. See transfer-plan.md."""
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import log
from pathlib import Path

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as base

SEC = base.SEC
TEST = {
    "2015-04-01": ("091a", None, "091b"),
    "2015-04-07": ("097a", None),
    "2015-04-10": ("100b", None, "100a"),
    "2016-04-12": ("103a", None),
    "2016-04-24": ("115b", None),
    "2016-05-13": ("134a", None),
}
OTHER = {"2015-04-01": ("091b", None, "091a"), "2015-04-10": ("100a", None, "100b")}
CLOCK = {"2016-05-12": ("133a", None, "133b")}
OUTSIDE = {"2015-04-07", "2016-04-12", "2016-04-24", "2018-05-23"}
MAY = {"140a": [2, 3, 15, 16], "140b": [11, 12, 13, 14, 25],
       "143a": [1, 2, 3, 4, 5, 6, 7, 9]}


def later(s01, sensors, s19):
    for line in Path(__file__).parents[1].joinpath("recipient-pace.sha256").read_text().splitlines():
        h, key = line.split()
        base.HASHES[key] = h
    keep = {tag for group in (TEST | CLOCK).values() for tag in group if tag and tag != "103a"}
    tags = base.annotations(s01, keep)
    tags.update(base.annotations(s19, {"103a"}, "S14/dswp-2014-2016-retagged-maor-2025.csv"))
    tags["133a"] = [c._replace(t=tuple(t-74_463_355_000 for t in c.t)) for c in tags["133a"]]
    return [list(base.views(tags, sensors, days)) for days in (TEST, OTHER, CLOCK)]


def worksheets(folder):
    sheets = {}
    files = {k.split("/")[1]: v for k, v in base.HASHES.items() if k.startswith("S04/")}
    for line in Path(__file__).parents[1].joinpath("sensor-shape.sha256").read_text().splitlines():
        h, name = line.split()
        if name.endswith(".xls"):
            files[name] = h
    assert len(files) == 30
    for name in sorted(files):
        path = folder / name
        base.HASHES["S04/"+name] = files[name]
        base.verify(path, "S04/"+name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        tag, num = name[2:6], int(path.stem.split("_")[-1])
        seq = []
        usable = num in MAY[tag]
        for j in range(1, sheet.nrows):
            row = sheet.row_values(j)
            times = tuple(round(v*SEC) for v in row[4:] if v != "")
            if len(times) != row[0] or len(times) < 2 or any(x >= y for x, y in zip(times, times[1:])):
                usable = False
                continue
            if row[1] not in (0, 1):
                usable = False
            seq.append(base.Call(j+1, path.stem, 1 if row[1] == 1 else 2, times))
        print("sheet", tag, num, sheet.nrows-1, "valid", len(seq), "usable", usable)
        sheets[tag, num] = sorted(seq, key=lambda c: (c.start, c.row)), usable
    for (tag, num), (seq, usable) in sheets.items():
        if not usable:
            continue
        others = [c for (alt, _), (rr, _) in sheets.items()
                  if alt[:3] == tag[:3] and tag != alt for c in rr if c.role == 1]
        disputed = {c.row for c in seq if c.role == 1 and
                    any(len(c.t) == len(d.t) and max(abs(np.diff(c.t)-np.diff(d.t))) <= base.TOL
                        for d in others)}
        date = "2018-05-20" if tag.startswith("140") else "2018-05-23"
        print("usable", seq[0].rec, len(seq), sum(len(c.t) for c in seq),
              seq[0].start/SEC, max(c.t[-1] for c in seq)/SEC, "disputed", len(disputed))
        yield tag, (date, seq, None, float("inf"), disputed)


def collect(records, trace=False, **kwargs):
    cases, by_day = [], defaultdict(Counter)
    for view in records:
        counts = by_day[view[0]]
        for reason, case in base.select(view, details=trace, **kwargs):
            counts[reason] += 1
            if case:
                cases.append(case)
    if trace:
        for day in sorted(by_day):
            print("flow", day, dict(by_day[day]))
        print("all", dict(sum(by_day.values(), Counter())))
    return cases


def features(cases, sound, rotate=False):
    a = np.array([log(c.a.gap/SEC) for c in cases])
    if rotate:
        groups = defaultdict(list)
        for i, c in enumerate(cases):
            groups[c.a.rec].append(i)
        for g in groups.values():
            a[g] = np.roll(a[g], 1)
        print("movable", sum(len(g) for g in groups.values() if len(g) > 1))
    context = np.array([c.context[:7] if sound else c.context for c in cases])
    return np.column_stack((context, a, abs(a-context[:, 2])))


def fit(training, sound):
    x = features(training, sound)
    y = np.array([1-c.change for c in training])
    models = [base.fit(x[:, :n], y) for n in (-2, -1, None)]
    print("repeat fit", "audio" if sound else "full", len(y), sum(y), "slope", models[-1][1])

    def predict(cases, rotate, neutral=False):
        z = features(cases, sound, rotate)
        if neutral:
            z[:, -1] = x[:, -1].mean()
        return np.column_stack([np.ones(len(z)), np.full(len(z), y.mean())] +
                               [model(z[:, :n]) for (model, _), n in zip(models, (-2, -1, None))])
    return predict


def ratio(c):
    return Fraction(max(c.a.gap, c.b.gap), min(c.a.gap, c.b.gap))


def matches(cases):
    groups = defaultdict(list)
    for c in cases:
        groups[c.a.rec, len(c.b.t)].append(c)
    points = []
    for group in groups.values():
        for r, s in product(group, repeat=2):
            if not r.change and s.change:
                points.append(1 if ratio(r) > ratio(s) else .5 if ratio(r) == ratio(s) else 0)
    return sum(points), len(points)


def report(name, cases, predict, details=False, rotate=False):
    if not cases:
        print(name, "no estimate")
        return
    p = predict(cases, rotate)
    truth = np.array([1-c.change for c in cases])
    loss = (p-truth[:, None])**2
    means, paired = [], []
    for day in sorted({c.day for c in cases}):
        idx = [j for j, c in enumerate(cases) if c.day == day]
        per_day = loss[idx].mean(axis=0)
        means.append(per_day)
        if details:
            wins, n = matches([cases[j] for j in idx])
            if n:
                paired.append(wins/n)
            print("date", day, sum(truth[idx]), len(idx), *per_day.round(7), "matches", wins, n)
            for j in idx:
                c = cases[j]
                print("case", day, c.a.rec, c.b.row, c.a.row, c.y.row, truth[j],
                      *(f"{v:.9f}" for v in p[j, -2:]), "ratio", round(float(ratio(c)), 5))
    avg = np.mean(means, axis=0)
    print(name, sum(truth), len(truth), len(means), *avg.round(8), "gain", round(avg[-2]-avg[-1], 8))
    if details:
        print("matched average", np.mean(paired) if paired else "none")
        print("groups (far, repeat)", dict(Counter((ratio(c) >= Fraction(5, 4), int(y))
                                                  for c, y in zip(cases, truth))))
        if len(means) > 1:
            gains = np.array([v[-2]-v[-1] for v in means])
            print("omit one, chronological", ((gains.sum()-gains)/(len(gains)-1)).round(8))


def challenge(cases, predict):
    """Post hoc. Which associations within the same recording and count matter?"""
    p = predict(cases, False)[:, -2:]
    y = np.array([1-c.change for c in cases])
    dates = np.array([c.day for c in cases])
    recs = np.array([c.a.rec for c in cases])
    day_list = sorted(set(dates))
    ablated = predict(cases, False, neutral=True)[:, -1]
    gains = (p[:, 0]-y)**2 - (p[:, 1]-y)**2
    for date in day_list:
        i = dates == date
        print("neutral", date, round(np.mean((ablated[i]-y[i])**2), 8))
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.a.rec, len(c.b.t)].append(i)
    totals = np.array([0.])
    movable = 0
    for group in groups.values():
        hits = int(y[group].sum())
        if 0 < hits < len(group):
            movable += len(group)
        weight = 1/(len(day_list)*sum(dates == dates[group[0]]))
        values = []
        for pos in combinations(range(len(group)), hits):
            truth = np.zeros(len(group))
            truth[list(pos)] = 1
            base_loss, full_loss = ((p[group].T-truth)**2).sum(axis=1)
            values.append(weight*(base_loss-full_loss))
        totals = np.add.outer(totals, values).ravel()
    actual = np.mean([gains[dates == day].mean() for day in day_list])
    print("placements", movable, sum(totals >= actual-1e-12), len(totals),
          "min/mean/max", totals.min(), totals.mean(), totals.max())
    for rec in sorted(set(recs)):
        keep = recs != rec
        ds = sorted(set(dates[keep]))
        if ds:
            delta = np.mean([gains[keep & (dates == d)].mean() for d in ds])
            print("omit REC", rec, len(ds), round(delta, 8))
    j = gains.argmin()
    c = cases[j]
    print("largest loss", c.a.rec, c.a.row, len(c.b.t), len(c.y.t), p[j])


def main(s01, sensors, s19, may):
    train = collect(base.views(base.annotations(s01), sensors))
    assert len(train) == 116 and sum(c.change for c in train) == 16
    full, sound = fit(train, False), fit(train, True)
    main_views, alt, disputed_clock = later(s01, sensors, s19)
    sheets = list(worksheets(may))
    for title, views, model in [("full", main_views, full),
                                ("audio", [v for tag, v in sheets if tag != "140a"], sound)]:
        print("sample", title)
        cases = collect(views, trace=True)
        report(title, cases, model, details=True)
        if cases:
            challenge(cases, model)
        report("outside paired audit", [c for c in cases if c.day in OUTSIDE], model)
        report("rotate", cases, model, rotate=True)
        report("500ms", collect(views, guard=SEC//2), model)
        report("separate", collect(views, separate=True), model)
    for shift in (-SEC, SEC//2):
        report(f"shift {shift/SEC}", collect(main_views, shift=shift), full)
    trimmed = [(d, s, m, end-30*SEC, credit) for d, s, m, end, credit in main_views]
    report("shorter", collect(trimmed), full)
    report("swap tags", collect([v for v in main_views if v[0] not in OTHER]+alt), full)
    report("add 133a", collect(main_views+disputed_clock), full)
    report("swap May", collect([v for tag, v in sheets if tag != "140b"]), sound)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

"""Recount first choices from wearer rows and separate the sample restrictions."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from itertools import product
from math import log10
from pathlib import Path
from statistics import median

import numpy as np
from scipy.special import expit


def inputs(root, recover=False):
    with (root/"DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        dates = {r["codaNUM2018"]: datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y")
                 .strftime("%Y%m%d") for r in csv.DictReader(f)}
    rows, by_tag, recs, votes = {}, defaultdict(list), defaultdict(list), defaultdict(Counter)
    errors, values = defaultdict(list), defaultdict(list)
    with (root/"dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"]
            day = dates.get(r["codaNUM2018"])
            if day:
                votes[tag][day] += 1
            by_tag[tag].append(i)
            recs[tag, r["REC"]].append(i)
            gaps = [float(r.get(f"ICI{j}") or 0) for j in range(1, int(r["nClicks"]))]
            if recover:
                valid = [Decimal(r[f"ICI{j}"]) for j in range(1, 41)
                         if Decimal(r[f"ICI{j}"]) > 0][:len(gaps)]
                assert abs(sum(valid)-Decimal(r["Duration"])) < Decimal("1e-7")
                if len(valid) == len(gaps):
                    gaps = list(map(float, valid))
            ipi = [float(r[f"IPI{j}"] or 0) for j in range(1, 41)]
            good = [v for v in ipi if np.isfinite(v) and v > 0 and v != 65535]
            exact = [Decimal(r[f"IPI{j}"]) for j in range(1, 41)
                     if ipi[j-1] in good]
            q = 125 if tag in {"sw115b", "sw133b", "sw134a"} else 120
            values[tag].extend(exact)
            ticks = [Fraction(round(x*q), q) for x in exact]
            errors[q].extend(abs(120*x-round(x*120)) for x in exact)
            assert all(abs(q*x-round(x*q)) <= Decimal(".0004") for x in exact)
            start = float(r["TsTo"])
            rows[i] = dict(start=start, end=start+sum(gaps), gaps=gaps,
                           voice=median(good) if len(good) >= 3 else None,
                           exact=median(exact) if len(exact) >= 3 else None,
                           ticks=median(ticks) if len(ticks) >= 3 else None,
                           bad=not gaps or min(gaps) <= 0, length=float(r["Duration"]),
                           role=r["Focal"])
    day = {k: max(v, key=v.get) for k, v in votes.items()}
    duplicates = set()
    for a, b in product(by_tag, repeat=2):
        if a == b or day[a] != day[b]:
            continue
        for i in by_tag[a]:
            if rows[i]["role"] != "1.0":
                continue
            g = rows[i]["gaps"]
            for j in by_tag[b]:
                h = rows[j]["gaps"]
                if len(g) == len(h) and all(abs(u-v) <= .002000001 for u, v in zip(g, h)):
                    duplicates.update([i, j])
    for tag, v in sorted(values.items()):
        rates = [k for k in range(1, 201) if all(abs(x*k-round(x*k)) <= Decimal(".0004")
                                              for x in v)]
        assert rates == ([125] if tag in {"sw115b", "sw133b", "sw134a"} else [120])
        print("tag, grid, values", tag, rates[0], len(v))
    for q, residuals in sorted(errors.items()):
        print("grid, values, off 120, max error on 120", q, len(residuals),
              sum(e > Decimal(".0004") for e in residuals), max(residuals))
    return rows, recs, day, duplicates


def choices(data, first, clean, coverage=False, bands="planned"):
    small, large = {"planned": (.050000001, .100000001), "binary": (.05, .1),
                    "ticks": (Fraction(1, 20), Fraction(1, 10)),
                    "exact": (Decimal(".05"), Decimal(".10"))}[bands]
    field = bands if bands in ("exact", "ticks") else "voice"
    r, records, days, flags = data
    def start(i):
        return r[i]["start"]
    def end(i):
        return r[i]["end"]
    result = []
    for (tag, rec), ix in records.items():
        bad = [i for i in ix if r[i]["bad"]]
        if bad and clean in ("whole", "primary"):
            continue
        wear = sorted((i for i in ix if r[i]["role"] == "1.0"), key=lambda i: (end(i), i))
        other = sorted((i for i in ix if r[i]["role"] == "0.0"), key=lambda i: (end(i), i))
        for w in wear:
            prior = [i for i in other if start(w)-10 <= end(i) <= start(w)]
            if not prior:
                continue
            a = prior[-1]
            candidates = [i for i in other if start(i) >= end(w) and end(i) <= end(w)+30]
            for c in candidates[:1] if first else candidates:
                t = end(c)
                if [j for j in wear if end(j) <= t][-1] != w:
                    continue
                if any(start(c) <= start(i) <= t for i in wear):
                    continue
                if clean == "primary" and any(start(i) <= t < end(i) for i in wear):
                    continue
                x, v, z = [r[i][field] for i in (a, w, c)]
                if None in (x, v, z) or min(abs(x-v), abs(z-v)) <= large:
                    continue
                if small < abs(x-z) <= large:
                    continue
                lo = min(start(a), t-30)
                if any(start(i) <= t+3 and end(i) >= lo for i in flags.intersection(ix)):
                    continue
                if clean == "local" and any(start(i) <= t+3 and
                        max(start(i)+r[i]["length"], end(i)) >= lo for i in bad):
                    continue
                hit = min((i for i in wear if t < start(i) <= t+3), key=lambda i: (start(i), i),
                          default=0)
                if not hit and not any(t+3 < start(i) <= (t+30 if coverage else np.inf) for i in ix):
                    continue
                context = [log10(t-end(w)), log10(max(start(c)-end(w), .001)),
                           sum(t-30 <= end(i) <= t for i in wear),
                           sum(t-30 <= end(i) <= t for i in other), log10(len(r[c]["gaps"])+1)]
                result.append((days[tag], a, w, c, int(abs(x-z) > large), hit, context, rec))
    return sorted(result)


def compare(rows, later, check=None):
    date, _, _, _, different, reply, xx, _ = zip(*rows)
    date, x = np.asarray(date), np.asarray(xx)
    d, y = np.array(different), (np.array(reply) > 0).astype(float)
    dev = date < "20150401"
    test = ~dev if later else dev
    scores, mh = [], [0., 0.]
    p = np.zeros(len(rows))
    for day in sorted(set(date[test])):
        tr, use = dev & (date != day), date == day
        sd = x[tr].std(0)
        z = np.c_[np.ones(len(rows)), (x-x[tr].mean(0))/np.where(sd > 0, sd, 1)]
        m = z[tr]
        beta = np.zeros(6)
        pen = np.diag([0, 1, 1, 1, 1, 1])
        for _ in range(80):
            prior = expit(m@beta)
            step = np.linalg.solve((m.T*(prior*(1-prior)))@m+pen, m.T@(prior-y[tr])+pen@beta)
            beta -= step
            if abs(step).max() < 1e-10:
                break
        assert abs(step).max() < 1e-8
        p[use] = expit(z[use]@beta)
        preds = [p, p+.1*(2*d-1), p-.1, p+.1, np.full(len(p), .5), .5+.1*(2*d-1)]
        scores.append([np.mean((np.clip(v[use], 0, 1)-y[use])**2) for v in preds])
        zero, one = y[use & (d == 0)], y[use & (d == 1)]
        mh[0] += (len(zero)*one.sum()-len(one)*zero.sum())/use.sum()
        mh[1] += len(zero)*len(one)/use.sum()
    if check:
        saved = {}
        for line in check.read_text().splitlines():
            if line.startswith("trial "):
                _, day, a, w, c, new, target, prob = line.split()
                saved[day, int(a), int(w), int(c), int(new), int(target)] = float(prob)
        assert len(saved) == sum(test)
        delta = max(abs(p[i]-saved[rows[i][:6]]) for i in np.flatnonzero(test))
        assert delta < 1e-6
        print("verified", len(saved), "probability max error", delta)
    z, o = y[test & (d == 0)], y[test & (d == 1)]
    print(int(z.sum()), len(z), int(o.sum()), len(o),
          round(mh[0]/mh[1], 6) if mh[1] else None, np.round(np.mean(scores, axis=0), 6))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("dev", type=Path)
    ap.add_argument("later", type=Path)
    ap.add_argument("--recover", action="store_true")
    args = ap.parse_args()
    data = inputs(args.folder, args.recover)
    if args.recover:
        r, recs, *_ = data
        assert [i for i in r if r[i]["bad"]] == [396, 1637, 1802]
        print("retained as incomplete", 396, 1637, 1802)
        print("excluded nonwearers", sum(r[i]["role"] == "0.0" for ix in recs.values()
                                         if any(r[j]["bad"] for j in ix) for i in ix))
        main = choices(data, True, "primary")
        compare(main, False, args.dev)
        compare(main, True, args.later)
        later = [v for v in main if v[0] >= "20150401"]
        print("later mixed recordings", sum(len({v[4] for v in later if v[-1] == rec}) > 1
                                             for rec in {r[-1] for r in later}))
        raise SystemExit
    for first, clean in product((False, True), ("parent", "whole", "local")):
        print("first, mask", first, clean)
        items = choices(data, first, clean)
        compare(items, False)
        if clean == "local":
            print("local + coverage")
            compare(choices(data, first, clean, True), False)
        if not first and clean == "parent":
            for k in (2, 5):
                counts = Counter(v[k] for v in items if v[0] < "20150401" and v[k])
                print("multiplicity", k, dict(Counter(counts.values())))
            r, recs, _, _ = data
            nested = {c for ix in recs.values() for c in ix if r[c]["role"] == "0.0"
                      and any(r[j]["role"] == "1.0" and r[j]["start"] < r[c]["start"]
                              and r[c]["end"] < r[j]["end"] for j in ix)}
            for later in (False, True):
                print("full parent nested", sorted(v[3] for v in items
                      if (v[0] >= "20150401") == later and v[3] in nested))
                compare([v for v in items if v[3] not in nested], later)
            w = r[396]
            ix, = [a for a in recs.values() if 396 in a]
            recent = {i for i in ix if w["start"] <= r[i]["end"] <= w["end"]+40}
            revised = [v for v in items if v[3] not in nested | recent]
            print("revised parent, extra removal", sorted(v[3] for v in items if v[3] in recent))
            compare(revised, False)
    main = choices(data, True, "primary")
    for mode in ("binary", "exact", "ticks"):
        alternative = [v for v in choices(data, False, "parent", bands=mode)
                       if v[3] not in nested | recent]
        print(mode, "parent change", sorted({(x[3], x[4]) for x in alternative}
                                           ^ {(x[3], x[4]) for x in revised}))
        compare(alternative, False)
        other = choices(data, True, "primary", bands=mode)
        print(mode, "changed (cue, different)", sorted({(x[3], x[4]) for x in other}
                                                      ^ {(x[3], x[4]) for x in main}))
        compare(other, False)
        compare(other, True)
    r, records, *_ = data
    bad_records = [ix for ix in records.values() if any(r[i]["bad"] for i in ix)]
    excluded = set().union(*bad_records)
    assert not any(excluded.intersection(v[1:4]) for v in main)
    ix, = [ix for ix in bad_records if 396 in ix]
    assert len(r[396]["gaps"]) == 53 and sum(g > 0 for g in r[396]["gaps"]) == 39
    print("line 396 required and positive gaps, excluded rows and nonwearers",
          53, 39, len(ix), sum(r[i]["role"] == "0.0" for i in ix))
    print("first with active-wearer screen")
    compare(main, False, args.dev)
    omitted = {v[3] for v in choices(data, True, "whole")} - {v[3] for v in main}
    print("overlapping cues", sorted(omitted))
    assert {40, 240, 242, 245, 247, 3251, 2949, 3142} == omitted
    print("no April 24")
    compare([v for v in main if v[0] != "20140424"], False)
    print("later")
    compare(main, True, args.later)
    print("later mixed recordings", sum(len({v[4] for v in main if v[-1] == rec}) > 1
                                        for rec in {r[-1] for r in main if r[0] >= "20150401"}))

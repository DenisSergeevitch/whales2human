"""Independent all-tag recount and NumPy ridge verification; imports no scorer."""
import argparse
import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

DAYS = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114a", "sw114b"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}
TAG_DAY = {tag: day for day, tags in DAYS.items() for tag in tags}


def read_events(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == \
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    recs, strata, all_by_tag = defaultdict(list), defaultdict(lambda: defaultdict(list)), defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec, tag = row["REC"], row["REC"][:6]
            if tag not in TAG_DAY:
                continue
            n, role, start = int(row["nClicks"]), int(row["Whale"]), float(row["TsTo"])
            gaps = np.array([float(row[f"ICI{k}"]) for k in range(1, n)])
            assert np.isfinite(start) and role > 0 and 1 <= n <= 29
            assert np.all(np.isfinite(gaps)) and np.all(gaps > 0)
            span = float(gaps[:4].sum())
            regular = n >= 5 and max(gaps[:4]) <= 1.5*min(gaps[:4])
            recs[rec].append(dict(i=i, t=start, role=role, n=n, span=span,
                                  end=start+gaps.sum(), regular=int(regular)))
            all_by_tag[tag].append((start, rec))
            if role == 1 and n >= 2:
                strata[TAG_DAY[tag], n][tag].append((i, gaps))
    pairs = set()
    for by_tag in strata.values():
        for a, b in itertools.combinations(by_tag, 2):
            ix, g = zip(*by_tag[a])
            jx, h = zip(*by_tag[b])
            ds = np.max(np.abs(np.array(g)[:, None, :] - np.array(h)[None, :, :]), axis=2)
            for i, j in np.argwhere(ds < .002):
                pairs.add(tuple(sorted((ix[i], jx[j]))))
    disputed = {i for pair in pairs for i in pair}
    assert (len(pairs), len(disputed)) == (47, 90)
    conflicts = set()
    for starts in all_by_tag.values():
        for (t, a), (u, b) in itertools.combinations(starts, 2):
            if a != b and abs(t-u) <= .002:
                conflicts.update((a, b))
    selected, rejected = [], []
    for rec, seq in sorted(recs.items()):
        if rec in conflicts:
            continue
        seq.sort(key=lambda c:(c["t"], c["i"]))
        starts = Counter(c["t"] for c in seq)
        # Walk from the incoming cue, not from the wearer target.
        for i, a in enumerate(seq[:-1]):
            b = seq[i+1]
            if (a["role"], b["role"]) != (2, 1) or min(a["n"], b["n"]) < 5:
                continue
            t5 = a["t"] + a["span"]
            margin = b["t"]-t5
            if not .25 <= margin <= 10 or starts[a["t"]] != 1 or starts[b["t"]] != 1:
                continue
            prior = seq[:i]
            own = [c for c in reversed(prior) if c["role"] == 1][:2]
            others = [c for c in reversed(prior) if c["role"] == 2][:1]
            if len(own) != 2 or not others:
                continue
            old, last, other = own[1], own[0], others[0]
            hist = (old, last, other)
            if any(c["n"] < 5 or c["end"] >= a["t"] or
                   not 0 < a["t"]-c["t"] <= 60 or
                   sum(h["t"] == c["t"] for h in prior) != 1 for c in hist):
                continue
            if any(c["t"] <= t5 <= c["end"] for c in prior):
                continue
            if any(c["i"] in disputed for c in (old, last, b)):
                rejected.append((rec, a["i"], b["i"]))
                continue
            x = np.r_[np.log([last["span"], old["span"], other["span"]]),
                      np.log1p([t5-last["t"], last["t"]-old["t"], t5-other["t"],
                                sum(a["t"]-30 <= c["t"] < a["t"] for c in prior)])]
            x = np.r_[x, np.log(a["span"])]
            shape = np.r_[x[:-1], [c["regular"] for c in (*hist, a)], x[-1]]
            selected.append(dict(date=TAG_DAY[rec[:6]], rec=rec, cue=a["i"],
                                 target=b["i"], prior0=old["i"], prior1=last["i"],
                                 prior_other=other["i"], start=a["t"], margin=margin,
                                 primary=x, shape=shape, y=np.log(b["span"])))
    print("Independent focal pairs/rows/rejected:", len(pairs), len(disputed), len(rejected))
    print("Independent cross-REC conflict groups:", sorted(conflicts))
    return selected


def independent_fit(train_x, train_y):
    mu, sd = train_x.mean(axis=0), train_x.std(axis=0)
    sd[sd == 0] = 1
    z = (train_x-mu)/sd
    k = z.shape[1]
    coef = np.linalg.lstsq(np.vstack([z, np.identity(k)]),
                           np.r_[train_y-train_y.mean(), np.zeros(k)], rcond=None)[0]
    return lambda x: train_y.mean()+((x-mu)/sd)@coef, coef


def score(events, model):
    days = np.array([e["date"] for e in events])
    y = np.array([e["y"] for e in events])
    x = np.array([e[model] for e in events])
    unique, counts = np.unique(days, return_counts=True)
    b, c, d = (np.full(len(y), np.nan) for _ in range(3))
    slopes = []
    for day in unique:
        train, test = days != day, days == day
        p0, _ = independent_fit(x[train, :-1], y[train])
        p1, coef = independent_fit(x[train], y[train])
        slopes.append(coef[-1])
        b[test], c[test] = p0(x[test, :-1]), p1(x[test])
        groups = defaultdict(list)
        for i in np.flatnonzero(test):
            e = events[i]
            key = (e["rec"], x[i, -2]) if model == "shape" else e["rec"]
            groups[key].append(i)
        for ix in groups.values():
            if len(ix) < 2:
                continue
            ix.sort(key=lambda i: events[i]["start"])
            rotated = x[ix].copy()
            rotated[:, -1] = np.roll(rotated[:, -1], -1)
            d[ix] = p1(rotated)
    assert np.all(np.isfinite(b)) and np.all(np.isfinite(c))
    def mse_per_day(pred, mask):
        return np.array([np.mean((pred[mask & (days == day)]-y[mask & (days == day)])**2)
                         for day in np.unique(days[mask])])
    def rmse(pred, mask):
        return float(np.sqrt(np.mean(mse_per_day(pred, mask)))) if mask.any() else None
    all_mask = np.ones(len(y), dtype=bool)
    a, e, p = [rmse(pred, all_mask) for pred in (b, c, x[:, 0])]
    gains = mse_per_day(b, all_mask)-mse_per_day(c, all_mask)
    flip = np.array(list(itertools.product([-1, 1], repeat=len(unique)))) @ gains / len(unique)
    sign = np.mean(flip >= gains.mean()-1e-12)
    om = days != unique[np.argmax(counts)]
    strict = np.array([item["margin"] >= 1 for item in events])
    rotation = np.isfinite(d)
    row = dict(n=len(y), dates=len(unique), baseline=a, enhanced=e, persistence=p,
               relative_gain=1-e/a, positive_slopes=sum(v > 0 for v in slopes),
               improving_dates=sum(gains > 0), signflip_p=sign, omission_n=sum(om),
               omission_baseline=rmse(b, om), omission_enhanced=rmse(c, om),
               strict_n=sum(strict), strict_baseline=rmse(b, strict),
               strict_enhanced=rmse(c, strict), rotation_n=sum(rotation),
               rotation_actual=rmse(c, rotation), rotation_decoy=rmse(d, rotation))
    if len(unique) < 4:
        verdict = "inconclusive"
    elif (row["relative_gain"] < .05 or row["positive_slopes"] <= len(unique)/2
          or row["improving_dates"] <= len(unique)/2 or sign > .05):
        verdict = "failed"
    elif not strict.any() or not rotation.any():
        verdict = "inconclusive"
    elif (row["strict_enhanced"] >= row["strict_baseline"]
          or row["rotation_actual"] >= row["rotation_decoy"]
          or (model == "shape" and (e >= p or row["omission_enhanced"] >= row["omission_baseline"]))):
        verdict = "failed"
    else:
        verdict = "candidate"
    row["verdict"] = verdict
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", required=True, type=Path)
    parser.add_argument("--table", required=True, type=Path)
    parser.add_argument("--event-audit", required=True, type=Path)
    args = parser.parse_args()
    events = read_events(args.dialogues)
    fields = ("date", "rec", "cue", "target", "prior0", "prior1", "prior_other")
    with args.event_audit.open(newline="") as f:
        ref = {tuple(r[k] for k in fields) for r in csv.DictReader(f)}
    actual = {tuple(str(r[k]) for k in fields) for r in events}
    assert len(events) == len(ref) and actual == ref
    print("Exact independent event tuples:", len(events))
    with args.table.open(newline="") as f:
        rows = list(csv.DictReader(f))
    lookup = {(tuple(r["tags"].split(";")), r["model"]):r for r in rows}
    choices = list(itertools.product(*(DAYS[d] for d in sorted(DAYS))))
    assert len(lookup) == len(rows) == 2*len(choices) == 96
    for choice in choices:
        subset = [e for e in events if e["rec"][:6] in choice]
        for model in ("primary", "shape"):
            r, expected = score(subset, model), lookup[(choice, model)]
            for key, value in r.items():
                target = expected[key]
                if value is None:
                    assert target == "", (choice, model, key, value, target)
                elif isinstance(value, str):
                    assert target == value, (choice, model, key, value, target)
                else:
                    assert abs(value-float(target)) < 1e-9, (choice, model, key, value, target)
    print("Verified 48 tag selections × 2 models, all aggregate metrics, rotations and verdicts to 1e-9.")
    print("The 48 choices overlap; do not treat them as independent observations.")


if __name__ == "__main__":
    main()

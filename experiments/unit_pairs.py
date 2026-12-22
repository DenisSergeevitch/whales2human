"""Pairwise unit-day classification. See unit-pairs-plan.md. No input downloads."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from itertools import chain, combinations, islice, product
from pathlib import Path
from typing import NamedTuple

import numpy as np
import openpyxl
from scipy.sparse import csr_matrix
from scipy.spatial.distance import cdist

HASH = {
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "Results.xlsx": "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
}
UNITS = "ADFJNRTUV"
MAIN = ("count", "type", "timing")
EPS = 1e-12


class Call(NamedTuple):
    key: int
    day: tuple
    rec: str
    n: int
    gaps: tuple
    label: str
    alt: str
    idn: str


def load(folder):
    for name, digest in HASH.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Wrong version of " + name)
    book = openpyxl.load_workbook(folder / "Results.xlsx", read_only=True, data_only=True)
    rows = book["allcodas"].values
    header = next(rows)
    out, nested = [], {}
    with (folder / "DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        for i, row in enumerate(islice(csv.DictReader(f), 4930), 1):
            r = dict(zip(header, next(rows)))
            d = datetime.strptime(row["Date"], "%d/%m/%Y").date()
            u, n, rec = row["Unit"], int(row["nClicks"]), r["REC"]
            assert int(row["codaNUM2018"]) == r["codaNUM2018"] == i and rec
            assert (d, u, n, row["IDN"]) == (r["Date"].date(), r["Unit"], r["nClicks"], str(r["IDN"]))
            assert nested.setdefault(rec, (u, d)) == (u, d)
            assert (u in UNITS) == (row["Clan"] == "EC1")
            gaps = tuple(float(row[f"ICI{j}"] or 0) for j in range(1, 10))
            assert all(abs(gaps[j-1] - r[f"ICI{j}"]) < 1e-6 for j in range(1, n))
            if u not in UNITS:
                continue
            assert 2005 <= d.year <= 2010 and 3 <= n <= 10
            assert np.isfinite(gaps).all() and min(gaps[:n-1]) > 0 and not any(gaps[n-1:])
            assert abs(sum(gaps) - float(row["Duration"])) < 1e-6
            label = row["CodaType"].strip()
            alt = " ".join(str(r["ELKI2name"] or "").upper().split())
            out.append(Call(i, (u, d), rec, n, gaps[:n-1], label, alt, row["IDN"]))
    book.close()
    assert i == 4930 and len(out) == 4116 and len({c.rec for c in out}) == 164
    assert len({c.day for c in out}) == 87 and len({c.day[1] for c in out}) == 78
    return out


def typed(s):
    return bool(s) and "NOISE" not in s.upper()


def match(x, y):
    """Exact-year maximum matching, same dates first. Small enough to enumerate."""
    out = []
    for year in sorted({d.year for d in x} & {d.year for d in y}):
        a, b = ({d for d in days if d.year == year} for days in (x, y))
        shared = a & b
        out.extend((d, d) for d in shared)
        a, b = sorted(a - shared), sorted(b - shared)
        k = min(len(a), len(b))
        candidates = (tuple(zip(s, t)) for s in combinations(a, k) for t in combinations(b, k))
        out.extend(min(candidates, key=lambda z: (sum(abs((d-e).days) for d, e in z), z)))
    assert len(set(chain.from_iterable(out))) == sum(1 + (d != e) for d, e in out)
    return sorted(out)


def align(a, b, calls, key=lambda c: c.n):
    selected = [[], []]
    for n in sorted({key(calls[i]) for i in a} & {key(calls[i]) for i in b}):
        groups = [[i for i in bag if key(calls[i]) == n] for bag in (a, b)]
        m = min(map(len, groups))
        for side, group in enumerate(groups):
            selected[side].extend(group[(2*i+1)*len(group)//(2*m)] for i in range(m))
    return selected


def design(calls):
    days = defaultdict(list)
    for i, c in enumerate(calls):
        days[c.day].append(i)
    assert len(days) == 87 and len({c.rec for c in calls}) == 164
    dates = {u: sorted(d for v, d in days if u == v) for u in UNITS}
    bags = {}

    def bag(indices):
        key = tuple(sorted(indices))
        assert len(key) == len(set(key))
        return bags.setdefault(key, len(bags)) if key else -1

    plans = {}
    for u, v in combinations(UNITS, 2):
        all_days = [(w, d) for w in (u, v) for d in dates[w]]
        blocks = match(dates[u], dates[v])
        selected = []
        for d, e in blocks:
            a, b = days[u, d], days[v, e]
            left, right = align(a, b, calls)
            for day, own, common, other in [((u, d), a, left, right), ((v, e), b, right, left)]:
                swapped = (set(own) - set(common)) | set(other)
                assert Counter(calls[i].n for i in own) == Counter(calls[i].n for i in swapped)
                seen, unique = set(), []
                for i in own:
                    if calls[i].gaps not in seen:
                        seen.add(calls[i].gaps)
                        unique.append(i)
                joint = [i for i in own if typed(calls[i].alt)]
                selected.append((day, bag(own), bag(swapped), bag(common), bag(unique), bag(joint)))
        plans[u+v] = (all_days, [bag(days[day]) for day in all_days], selected)
    return plans, list(bags)


def gram(calls, bags, review=False):
    """Mean embedding inner products. Compute once for every distinct day bag."""
    rows = [j for j, bag in enumerate(bags) for _ in bag]
    cols = list(chain.from_iterable(bags))
    weights = np.repeat([1/len(bag) for bag in bags], list(map(len, bags)))
    W = csr_matrix((weights, (rows, cols)), shape=(len(bags), len(calls)))
    result = defaultdict(lambda: np.zeros((len(bags), len(bags))))
    similarities = defaultdict(list)
    for n in sorted({c.n for c in calls}):
        ix = [i for i, c in enumerate(calls) if c.n == n]
        w = W[:, ix]
        mass = w.sum(axis=1).A1
        result["count"] += np.outer(mass, mass)

        def add(name, k):
            result[name] += w @ (w @ k).T

        for key, field in (("type", "label"), ("alt", "alt")):
            t = [getattr(calls[i], field) for i in ix]
            add(key, np.equal.outer(t, t).astype(float))
        gaps = np.array([calls[i].gaps for i in ix])
        duration = gaps.sum(1, keepdims=True)
        shape = gaps / duration
        s = cdist(shape, shape, "sqeuclidean") / 0.10**2
        t = cdist(duration, duration, "sqeuclidean") / 0.20**2
        add("shape", np.exp(-s/2))
        add("duration", np.exp(-t/2))
        for name, scale in (("timing", 1), ("narrow", 0.5), ("wide", 2)):
            add(name, np.exp(-(s+t)/(2*scale**2)))
        if review:
            # Post hoc. Only shape changes, from 0.10 to 0.05.
            add("timing_005", np.exp(-(4*s+t)/2))
            upper = np.triu_indices(len(ix), 1)
            for label, distances in (("shape", s), ("duration", t)):
                similarities[label].append(distances[upper])
    if review:
        for key, parts in similarities.items():
            d = np.concatenate(parts)
            print(key, "same-count pairs", len(d), "median similarity", np.median(np.exp(-d/2)))
            if key == "shape":
                print("shape 0.05 median similarity", np.median(np.exp(-2*d)))
    return dict(result)


def classify(G, ids, y, fold):
    """Compute correct decisions for one or many assignments."""
    ids, y = np.asarray(ids), np.asarray(y)
    assert np.min(ids) >= 0
    K = G[ids[..., :, None], ids[..., None, :]]
    train = np.not_equal.outer(fold, fold)
    dist = []
    for side in (0, 1):
        mask = train & (y == side)
        assert mask.any(axis=1).all()
        w = mask / mask.sum(axis=1, keepdims=True)
        # Test norm cancels between the two distances.
        dist.append(np.sum(w * (w @ K - 2*K), axis=-1))
    margin = (dist[1] - dist[0]) * (1 - 2*y)
    correct = (margin > EPS) + 0.5*(np.abs(margin) <= EPS)
    ba = sum(correct[..., y == i].mean(axis=-1) for i in (0, 1)) / 2
    return ba, correct


def matched(G, ids):
    B = np.shape(ids)[-1] // 2
    return classify(G, ids, np.tile([0, 1], B), np.repeat(np.arange(B), 2))


def category(passed):
    return ("neither", "type_only", "timing_only", "both")[passed[0] + 2*passed[1]]


def record_predictions(out, stage, pair, days, folds, ids, bags, calls, decisions):
    for i, ((u, d), fold, idx) in enumerate(zip(days, folds, ids)):
        row = dict(stage=stage, pair=pair, fold=fold, unit=u, date=d, codas=len(bags[idx]),
                   files=len({calls[j].rec for j in bags[idx]}))
        for name, scores in decisions.items():
            row[name] = {1: u, 0: pair[1-pair.index(u)], 0.5: "tie"}[scores[i]]
        out.append(row)


def agreement(pair, pred, variant):
    """Label agreement and hits on identical folds, after review.

    With two fixed alternatives, equal credits (0, 1/2 or 1) on one
    held sample mean equal predicted labels, including the tie category.
    """
    timing = pred["timing"]
    duration, shape = pred["duration"], pred["shape"]
    changed = pred["count"] != timing
    assert all(not np.any(x == 0.5) for x in (pred["count"], timing, duration, shape, variant))
    return dict(pair=pair, decisions=len(timing),
                count_agree=np.count_nonzero(~changed),
                duration_agree=np.count_nonzero(duration == timing),
                shape_agree=np.count_nonzero(shape == timing),
                count_diff=np.count_nonzero(changed),
                duration_on_diff=np.count_nonzero(changed & (duration == timing)),
                shape_on_diff=np.count_nonzero(changed & (shape == timing)),
                timing_correct=int(timing.sum()), duration_correct=int(duration.sum()),
                timing_005_correct=int(variant.sum()),
                timing_005_duration_agree=np.count_nonzero(variant == duration),
                timing_005_changed=np.count_nonzero(variant != timing))


def analyze(calls, tables):
    plans, bags = design(calls)
    G = gram(calls, bags, review=True)
    for p, (days, ids, selected) in plans.items():
        folds = [d for u, d in days]
        y = [int(u == p[1]) for u, d in days]
        B = len(selected)//2
        primary = [r[1] for r in selected]
        aligned = [r[3] for r in selected]
        common = sum(len(bags[j]) for j in aligned if j >= 0)
        row = dict(pair=p, all_unit_days=len(days), all_codas=sum(len(bags[j]) for j in ids),
                   years=" ".join(map(str, sorted({r[0][1].year for r in selected}))),
                   blocks=B, dates=len({r[0][1] for r in selected}),
                   matched_codas=sum(len(bags[j]) for j in primary), aligned_codas=common,
                   swappable_blocks=sum(j >= 0 for j in aligned[::2]))
        tables["pairs"].append(row)
        pred = {}
        for k in MAIN:
            row["raw_"+k], pred[k] = classify(G[k], ids, y, folds)
        record_predictions(tables["predictions"], "raw", p, days, folds, ids, bags, calls, pred)
        for j in range(B):
            a, b = selected[2*j:2*j+2]
            d, e = a[0][1], b[0][1]
            tables["matches"].append(dict(pair=p, block=j+1, date_a=d, date_b=e,
                gap_days=abs((d-e).days), n_a=len(bags[a[1]]), n_b=len(bags[b[1]]),
                aligned_each=len(bags[a[3]]) if a[3] >= 0 else 0))
        if B < 2:
            row["screen"] = row["strong"] = "no_year_overlap" if not B else "one_block"
            continue
        primary = np.array(primary)
        pred = {}
        for k in MAIN:
            row[k], pred[k] = matched(G[k], primary)
        for tag, col, models in [
            ("features", 1, ("shape", "duration", "narrow", "wide")),
            ("unique", 4, MAIN), ("aligned", 3, MAIN), ("joint", 5, MAIN + ("alt",))]:
            idx = np.array([r[col] for r in selected]).reshape(B, 2)
            keep = (idx >= 0).all(axis=1)
            subset = idx[keep].ravel()
            info = dict(pair=p, check=tag, blocks=sum(keep), codas=sum(len(bags[j]) for j in subset))
            if sum(keep) >= 2:
                for k in models:
                    info[k], decisions = matched(G[k], subset)
                    if tag == "features":
                        pred[k] = decisions
                if tag == "aligned":
                    assert info["count"] == 0.5
            tables["sensitivity"].append(info)
        record_predictions(tables["predictions"], "matched", p, [r[0] for r in selected],
                           np.repeat(np.arange(1, B+1), 2), primary, bags, calls, pred)
        if B >= 4:
            _, variant = matched(G["timing_005"], primary)
            tables["agreement"].append(agreement(p, pred, variant))
        challenge(row, tables, selected, primary, G)
    adjust(tables)


def challenge(row, tables, selected, primary, G):
    # Switch every common sub-bag in a block together, in train AND test.
    p, B = row["pair"], row["blocks"]
    swapped = np.array([r[2] for r in selected])
    masks = np.array(list(product([False, True], repeat=B)))
    perm = np.where(masks.repeat(2, axis=1), swapped, primary)
    assert np.all(matched(G["count"], perm)[0] == row["count"])
    drops = []
    if B >= 3:
        for j in range(B):
            keep = np.delete(primary, [2*j, 2*j+1])
            deletion = dict(pair=p, omit=j+1, **{k: matched(G[k], keep)[0] for k in MAIN})
            tables["deletions"].append(deletion)
            drops.append(deletion)
    screen, strong = [], []
    for k in MAIN[1:]:
        null = matched(G[k], perm)[0]
        assert abs(null[0]-row[k]) < EPS
        row[k+"_gain"] = row[k] - row["count"]
        row[k+"_null"] = null.mean()
        row[k+"_tail"] = np.mean(null >= row[k]-EPS)
        for value, freq in sorted(Counter(null.round(10)).items()):
            tables["control"].append(dict(pair=p, view=k, BA=value, masks=freq,
                                          total=2**B, at_least=int(value >= round(row[k], 10))))
        if drops:
            diffs = [r[k]-r["count"] for r in drops]
            row[k+"_min_gain"] = min(diffs)
            row[k+"_max_gain"] = max(diffs)
        ok = B >= 4 and row[k] >= 0.70-EPS and row[k+"_gain"] >= 0.10-EPS
        screen.append(int(ok))
        strong.append(int(ok and row[k+"_tail"] <= 0.05 and row[k+"_min_gain"] > EPS))
    row["screen"] = category(screen) if B >= 4 else "few_blocks"
    row["strong"] = category(strong) if B >= 4 else "few_blocks"


def adjust(tables):
    tests = [(r[k+"_tail"] if r["blocks"] >= 4 else 1., i, k)
             for i, r in enumerate(tables["pairs"]) for k in MAIN[1:]]
    adj = 0
    for j, (tail, i, k) in enumerate(sorted(tests)):
        adj = min(1, max(adj, (len(tests)-j)*tail))
        tables["pairs"][i][k+"_holm"] = adj
    for omit in ["all"] + list(UNITS):
        rows = [r for r in tables["pairs"] if r["blocks"] >= 4 and omit not in r["pair"]]
        tables["influence"].append(dict(omit_unit=omit, pairs=len(rows),
              both=sum(r["screen"] == "both" for r in rows),
              **{k: np.mean([r[k] for r in rows]) for k in MAIN}))


def duration_bin(c):
    return (c.n, round(sum(c.gaps)*1_000_000)//50_000)


def extra_checks(total, calls, tables):
    """Descriptive checks decided only after the primary result (e9b3f2c)."""
    joint = [c for c in calls if typed(c.alt)]

    def co_memberships(key):
        return sum(n*(n-1)//2 for n in Counter(map(key, joint)).values())

    agree = co_memberships(lambda c: (c.n, c.label, c.alt))
    tables["annotation"].append(dict(
        both_typed=len(joint), only_S01=len(calls)-len(joint),
        only_S82R=sum(typed(c.alt) for c in total)-len(joint),
        neither=sum(not typed(c.alt) and not typed(c.label) for c in total),
        pairs=len(joint)*(len(joint)-1)//2,
        split_from_S01=co_memberships(lambda c: (c.n, c.label))-agree,
        merged_from_S01=co_memberships(lambda c: (c.n, c.alt))-agree))

    days = defaultdict(list)
    for i, c in enumerate(total):
        days[c.day].append(i)
    plans, bags = {}, []
    for row in tables["pairs"]:
        if row["blocks"] < 4:
            continue
        p = row["pair"]
        blocks, ids = [], defaultdict(list)
        for pair in tables["matches"]:
            if pair["pair"] != p:
                continue
            keys = [(p[0], pair["date_a"]), (p[1], pair["date_b"])]
            blocks += keys
            for day in keys:
                ids["restored"].append(len(bags))
                bags.append(days[day])
                ids["year"].append(len(bags))
                bags.append([i for i in days[day] if typed(total[i].label)])
            a, b = (bags[i] for i in ids["year"][-2:])
            left, right = align(a, b, total, duration_bin)
            if left:
                assert [duration_bin(total[i]) for i in left] == [duration_bin(total[i]) for i in right]
                ids["pace"].extend([len(bags), len(bags)+1])
                bags.extend([left, right])
            ids["pace_days"].extend(keys if left else [])
        plans[p] = (blocks, ids)
    G = gram(total, bags)
    for p, (blocks, variants) in plans.items():
        for tag in ("year", "pace", "restored"):
            days_used = variants["pace_days"] if tag == "pace" else blocks
            ids = variants[tag]
            fold = ([d.year for u, d in days_used] if tag == "year" else
                    [i//2+1 for i in range(len(ids))])
            y = [i % 2 for i in range(len(ids))]
            row = dict(pair=p, check=tag, blocks=len(ids)//2, folds=len(set(fold)),
                       codas=sum(len(bags[j]) for j in ids))
            tables["challenge"].append(row)
            if len(set(fold)) < 2:
                continue
            row["min_train_blocks"] = (len(ids)-max(Counter(fold).values()))//2
            if tag == "pace":
                # Absolute residuals for aligned calls within each duration bin.
                delta = [abs(sum(total[l].gaps)-sum(total[r].gaps))*1e3
                         for a, b in zip(ids[::2], ids[1::2]) for l, r in zip(bags[a], bags[b])]
                row["mean_gap_ms"], row["max_gap_ms"] = np.mean(delta), max(delta)
            pred = {}
            for k in ("count", "type", "timing", "shape", "duration"):
                if tag == "restored" and k == "type":
                    continue
                row[k], pred[k] = classify(G[k], ids, y, fold)
            if tag == "pace":
                assert row["count"] == 0.5
            row["changed_vs_duration"] = sum(pred["duration"] != pred["timing"])
            record_predictions(tables["challenge_predictions"], tag, p, days_used, fold,
                               ids, bags, total, pred)


def write(path, rows):
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, cols, lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in r.items()})


def run(folder, output):
    if not __debug__:
        raise RuntimeError("Assertions required")
    tables = defaultdict(list)
    total = load(folder)
    calls = [c for c in total if typed(c.label)]
    assert len(calls) == 3845
    for unit in ["all"] + list(UNITS):
        data = [c for c in total if unit == "all" or c.day[0] == unit]
        keep = [c for c in data if typed(c.label)]
        tables["support"].append(dict(unit=unit, calls=len(data), clicks=sum(c.n for c in data),
            excluded=len(data)-len(keep), typed=len(keep), typed_clicks=sum(c.n for c in keep),
            files=len({c.rec for c in keep}), dates=len({c.day[1] for c in keep}),
            unit_days=len({c.day for c in keep}), years=" ".join(map(str, sorted({c.day[1].year for c in keep}))),
            distinct_types=len({c.label for c in keep}), jointly_typed=sum(typed(c.alt) for c in keep),
            repeated=len(keep)-len({(c.day[1], c.gaps) for c in keep}), zero_id=sum(c.idn=="0" for c in keep)))
    analyze(calls, tables)
    extra_checks(total, calls, tables)
    output.mkdir(parents=True, exist_ok=True)
    for key, rows in tables.items():
        write(output / (key + ".csv"), rows)
    for key in ("screen", "strong"):
        print(key, dict(Counter(r[key] for r in tables["pairs"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.inputs, args.output)

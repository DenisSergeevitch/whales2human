"""Held-date onset prediction in annotated dialogues. See onset-plan.md."""

import argparse
import csv
import hashlib
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
import xlrd
from scipy.optimize import minimize
from scipy.special import expit

DEV = ["106a", "114b", "119b", "061b", "078a", "085a", "090b"]
LATER = ["103a", "140", "143"]
HISTORICAL = ["091b", "097a", "100b", "115b", "133b", "134a"]
ALTERNATE = ["091a", "097a", "100a", "115b", "133a", "134a"]
EXTRA = list(dict.fromkeys(HISTORICAL + ALTERNATE))
S = 1000000
EDGES = [200000, 500000, S, 1500000, 2500000, 3500000, 5 * S]
MANIFEST = Path(__file__).with_name("inputs.sha256")


def us(s):
    return round(float(s) * S)


def check(p, sha):
    if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
        raise ValueError(p)
    return p


def challenge_data(d, sets):
    """Compare tag IDs. For S05 generate B from overlap without using voice numbers."""
    wearers = defaultdict(set)
    with check(
        d / "roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ).open(newline="") as src:
        for r in csv.DictReader(src):
            if r["Focal"] in {"1", "1.0"} and r["IDN"] not in {"", "9999"}:
                wearers[r["Tag"][2:]].add(r["IDN"])
    known = set().union(*(wearers[t] for t in DEV))
    distinct = [t for t in HISTORICAL if len(wearers[t]) == 1 and not wearers[t] & known]
    print(
        "known ID outside training",
        distinct,
        "unresolved",
        [t for t in HISTORICAL if not wearers[t]],
    )

    path = check(
        d / "birth.csv", "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
    )
    by_rec = defaultdict(list)
    with path.open(newline="") as src:
        for n, r in enumerate(csv.DictReader(src), 2):
            gaps = [Decimal(r[f"ICI{k}"] or "0") for k in range(1, 40)]
            while gaps and not gaps[-1]:
                gaps.pop()
            start = Decimal(r["TfS"])
            clicks = np.cumsum([us(start), *map(us, gaps)]).tolist()
            by_rec[r["Recording"]].append(
                (start, n, start + sum(gaps), clicks, r["SegmentWhale"] == "1")
            )
    matches = 0
    for rec, events in by_rec.items():
        until = -1
        for start, n, end, clicks, published in sorted(events):
            focal = round(start, 6) > until
            until = max(until, round(end, 6))
            matches += focal == published
            sets["birth", rec].append((clicks[0], n, focal, clicks))
    total = sum(map(len, by_rec.values()))
    print("timing-only binary matches", matches, "of", total)
    assert matches == total
    return distinct


def read(d, transfer, challenge=False):
    selected = DEV + (EXTRA if challenge else [])
    sets, peer, block = defaultdict(list), defaultdict(list), set()
    for name, sha in [
        ("dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
        ("roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    ]:
        if not transfer and name == "roles.csv":
            continue
        with check(d / name, sha).open(newline="") as src:
            for n, r in enumerate(csv.DictReader(src), 2):
                tag = r["REC"][2:6]
                if name == "roles.csv":
                    if r["Tag"] != "sw103a":
                        continue
                    tag = "103a"
                    b = float(r["Focal"]) == 1
                else:
                    if tag[:3] not in {v[:3] for v in selected}:
                        continue
                    b = float(r["Whale"]) == 1
                gaps = [us(r[f"ICI{k}"]) for k in range(1, int(float(r["nClicks"])))]
                if b and gaps and name == "dialogues.csv":
                    others = peer[tag[:3], len(gaps)]
                    for a, j, other in others:
                        if tag != a and all(abs(x - y) <= 2000 for x, y in zip(gaps, other)):
                            block.update([n, j])
                    others.append((tag, n, gaps))
                if tag in selected + ["103a"]:
                    clicks = np.cumsum([us(r["TsTo"]), *gaps]).tolist()
                    sets[tag, r["REC"]].append((clicks[0], n, b, clicks))
    print("S01 blocked across views", len(block))
    if transfer:
        for line in MANIFEST.read_text().splitlines():
            sha, name = line.split()
            if not name.startswith("S04/"):
                continue
            p = check(d / name, sha)
            tab = xlrd.open_workbook(str(p)).sheet_by_index(0)
            if not set(tab.col_values(1)[1:]) <= {0, 1} or p.stem in (
                "sw140b_Coda_27",
                "sw143a_Coda_8",
            ):
                print("excluded sheet", p.stem, tab.nrows - 1)
                continue
            for i in range(1, tab.nrows):
                c = [us(x) for x in tab.row_values(i)[4:] if x != ""]
                sets[p.stem[2:5], p.stem].append((c[0], i + 1, tab.cell_value(i, 1) == 1, c))
    return sets, block


def collect(sets, block, delay):
    """Build the at-risk bins for each observed B return. Times in microseconds."""

    ids, X, age, end = [], [], [], []
    counts = defaultdict(Counter)
    for (day, rec), calls in sorted(sets.items()):
        cnt = counts[day]
        cnt.update(records=1, codas=len(calls), clicks=sum(len(c) for _, _, _, c in calls))
        marks = sorted((x, n) for _, n, _, c in calls for x in c)
        b, a, bad = [], [], set(block) if day in DEV + EXTRA else set()
        for t, n, focal, c in sorted(calls):
            j = bisect_left(marks, (t - 2000,))
            while j < len(marks) and marks[j][0] <= t + 2000:
                if n != marks[j][1]:
                    bad.add(n)
                j += 1
            if focal:
                b.append((t, n, c))
            elif n not in bad:
                a.append(t + delay)
            else:
                cnt["bad_A"] += 1
        starts = [t for t, _, _ in b]
        for i, (t, n, clicks) in enumerate(b):
            if i + 1 == len(b):
                cnt["last"] += 1
                continue
            target, m, _ = b[i + 1]
            if target - t <= S or target - t > 10 * S:
                cnt["outside"] += 1
                continue
            k = bisect_left(starts, t - 20 * S)
            if m in bad or any(r in bad for _, r, _ in b[k : i + 1]):
                cnt["bad_B"] += 1
                continue
            cnt["returns"] += 1
            prior = (t - starts[i - 1]) / S if k < i else 0
            ids.append((day, rec, n, m))
            # Conditioning on a return by 10 s puts all remaining mass in the final bin.
            for tick in range(10, 100):
                now = t + tick * 100000
                if now >= target or tick == 99:
                    break
                j = bisect_left(a, now)
                recent = bisect_left(a, now - 5 * S)
                older = bisect_left(a, now - 20 * S)
                p = bisect_left(clicks, now)
                dt = tick / 10
                X.append(
                    [
                        tick * 2 // 5,
                        prior / 5,
                        prior == 0,
                        min(4, abs(dt - prior)),
                        abs(dt - prior) < 0.5,
                        i - k,
                        p / 5,
                        min(4, (now - clicks[p - 1]) / S),
                        j - recent,
                        recent - older,
                    ]
                )
                age.append(bisect_left(EDGES, now - a[j - 1]) if j > recent else 7)
            end.append(len(X))
    if not delay:
        for day in DEV + LATER + EXTRA + ["birth"]:
            if day in counts:
                print(day, dict(counts[day]))
    X = np.asarray(X)
    age = np.eye(8)[age, :7]
    h = np.column_stack([np.ones(len(X)), np.eye(40)[X[:, 0].astype(int), 4:], X[:, 1:]])
    return ids, h, age, np.array(end)


def fit(x, y):
    def loss(w):
        s = x @ w
        reg = w.copy()
        reg[0] = 0
        return np.sum(np.logaddexp(0, s) - s * y) + 2 * (reg @ reg), x.T @ (expit(s) - y) + 4 * reg

    opt = minimize(loss, np.zeros(x.shape[1]), method="BFGS", jac=True, options={"gtol": 1e-6})
    if not np.isfinite(opt.fun) or np.max(abs(opt.jac)) > 1e-4:
        raise RuntimeError(opt.message)
    return opt.x


def score(sets, block, delay, transfer, details, distinct=None):
    """Sum bin losses for one return before averaging within and across dates."""
    ids, h, z, end = collect(sets, block, delay)
    starts = np.r_[0, end[:-1]]
    days = np.array([i[0] for i in ids])
    bin_days = np.repeat(days, end - starts)
    lookup = {(d, r, n): t for (d, r), calls in sets.items() for t, n, _, _ in calls}
    y = np.zeros(len(h))
    y[end - 1] = [lookup[d, r, m] - lookup[d, r, n] <= 9900000 for d, r, n, m in ids]
    x = np.column_stack([h, z])
    per = np.zeros(len(ids))
    null = np.zeros((len(ids), 999))
    rng = np.random.default_rng(20261220)
    weights = {}
    challenge = distinct is not None
    tests = EXTRA + ["birth"] if challenge else (LATER if transfer else [])
    if challenge:
        assert sum(d in DEV for d in days) == 635
    for d in DEV + (["transfer"] if tests else []):
        train = np.isin(bin_days, DEV) & (bin_days != d)
        weights[d] = fit(h[train], y[train]), fit(x[train], y[train])
    for d in DEV + tests:
        w, v = weights[d if d in DEV else "transfer"]
        base = h @ w
        common, extra = h @ v[:-7], z @ v[-7:]

        def nll(a):
            return np.logaddexp(0, a) - a * y

        loss0, loss1 = nll(base), nll(common + extra)
        ix = np.flatnonzero(days == d)
        if not len(ix):
            print(d, "no eligible returns")
            continue
        exposed = 0
        for i in ix:
            sl = slice(starts[i], end[i])
            per[i] = (loss0[sl] - loss1[sl]).sum() / np.log(2)
            sel = np.flatnonzero(z[sl].sum(1)) + starts[i]
            if len(sel):
                exposed += 1
                # For each possible timing label, loss at each exposed bin.
                s = common[sel, None] + v[None, -7:]
                cost = np.logaddexp(0, s) - s * y[sel, None]
                col = z[sel].argmax(1)
                index = np.arange(len(sel))
                losses = cost[index[None, :], col[(index[:, None] + index) % len(sel)]].sum(1)
                null[i] = per[i] + (losses[0] - rng.choice(losses, 999)) / np.log(2)
            else:
                null[i] = per[i]
            if details and not delay:
                print(
                    "case",
                    *ids[i],
                    len(y[sl]),
                    int(y[sl][-1]),
                    loss0[sl].sum() / np.log(2),
                    loss1[sl].sum() / np.log(2),
                    per[i],
                )
        if challenge and d in tests:
            print(d, "returns with A age", exposed)
        mask = bin_days == d
        print(
            d,
            len(ix),
            "bits",
            round(loss0[mask].sum() / len(ix) / np.log(2), 5),
            round(loss1[mask].sum() / len(ix) / np.log(2), 5),
            "gain",
            round(per[ix].mean(), 6),
            "helped",
            sum(per[ix] > 0),
            "age terms",
            np.round(v[-7:], 3),
        )
    groups = (
        [HISTORICAL, ALTERNATE, distinct, ["birth"]]
        if challenge
        else [DEV] + ([LATER] if transfer else [])
    )
    for requested in groups:
        group = [d for d in requested if d in days]
        if not group:
            print("no eligible returns", requested)
            continue
        means = np.array([per[days == d].mean() for d in group])
        sims = np.mean([null[days == d].mean(0) for d in group], 0)
        omit = (means.sum() - means) / (len(group) - 1) if len(group) > 1 else []
        print(
            "delay",
            delay,
            "group",
            group,
            "gain",
            means.mean(),
            "omit",
            omit,
            "shifts >= actual",
            sum(sims >= means.mean() - 1e-12),
            "mean",
            sims.mean(),
        )


def triggers(sets, block, transfer, details):
    """Test the separate 200 ms rule at actual and deliberately delayed A starts."""
    ids, h, _z, end = collect(sets, block, 0)
    kept = set(ids)
    days = np.array([i[0] for i in ids])
    bin_days = np.repeat(days, np.diff(np.r_[0, end]))
    lookup = {(d, r, n): t for (d, r), calls in sets.items() for t, n, _, _ in calls}
    y = np.zeros(len(h))
    y[end - 1] = [lookup[d, r, m] - lookup[d, r, n] <= 9900000 for d, r, n, m in ids]
    rng = np.random.default_rng(20261221)
    for group in [DEV] + ([LATER] if transfer else []):
        all_scores = []
        for day in group:
            train = np.isin(bin_days, DEV) & (bin_days != day)
            w = fit(h[train], y[train])
            penalty = removed = 0
            # Columns are observed, one-second delay, then 999 random delays.
            scores = np.zeros((5, 1001))
            for (d, rec), calls in sorted(sets.items()):
                if d != day:
                    continue
                B = sorted((t, n, c) for t, n, b, c in calls if b)
                A = sorted(
                    (t, n)
                    for t, n, b, _ in calls
                    if not b
                    and not any(
                        abs(t - x) <= 2000 for _, j, _, marks in calls if j != n for x in marks
                    )
                )
                times = np.array([t for t, _ in A], dtype=int)
                starts = [t for t, _, _ in B]
                for i, (t, n, clicks) in enumerate(B[:-1]):
                    target, m, _ = B[i + 1]
                    if (day, rec, n, m) not in kept:
                        continue
                    k = bisect_left(starts, t - 20 * S)
                    prior = (t - starts[i - 1]) / S if k < i else 0
                    for a, j in A:
                        if not t + S <= a < target or a > t + 9800000:
                            continue
                        q = a + np.r_[0, S, rng.integers(500000, 2000001, size=999)]
                        keep = (q < target) & (q <= t + 9800000)
                        now = q[keep]
                        # Freeze observed history at decision, not at the second step.
                        count = np.searchsorted(clicks, now)
                        last = np.asarray(clicks)[count - 1]
                        lim = np.searchsorted(times, now)
                        prob = np.zeros(len(now))
                        for step in (0, 100000):
                            tick = (now + step - t) // 100000
                            dt = tick / 10
                            recent = np.minimum(lim, np.searchsorted(times, now + step - 5 * S))
                            older = np.searchsorted(times, now + step - 20 * S)
                            logit = (
                                w[0]
                                + w[1 + tick * 2 // 5 - 4]
                                + w[-9] * prior / 5
                                + w[-8] * (prior == 0)
                                + w[-7] * np.minimum(4, abs(dt - prior))
                                + w[-6] * (abs(dt - prior) < 0.5)
                                + w[-5] * (i - k)
                                + w[-4] * count / 5
                                + w[-3] * np.minimum(4, (now + step - last) / S)
                                + w[-2] * (lim - recent)
                                + w[-1] * (recent - older)
                            )
                            prob += (1 - prob) * expit(logit)
                        update = 1.5 * prob / (1 + 0.5 * prob)
                        hit = (target - now <= 200000).astype(float)
                        scores[:, keep] += np.stack(
                            [np.ones(len(now)), hit, prob, (prob - hit) ** 2, (update - hit) ** 2]
                        )
                        if details:
                            print(
                                "trigger",
                                day,
                                rec,
                                n,
                                j,
                                m,
                                target - a,
                                int(hit[0]),
                                prob[0],
                                update[0],
                            )
                        if target - a <= 20000:
                            removed += 1
                            penalty += 2 * (update[0] - prob[0])
            gain = np.divide(
                scores[3] - scores[4], scores[0], out=np.full(1001, np.nan), where=scores[0] != 0
            )
            print(
                "immediate",
                day,
                "N hits expected",
                scores[:3, 0],
                "loss",
                scores[3:, 0] / scores[0, 0],
                "1s",
                scores[:3, 1],
                gain[1],
                "within20",
                removed,
                "gain",
                gain[0],
                "stress",
                gain[0] - penalty / scores[0, 0],
            )
            all_scores.append((scores, gain, penalty))
        sums = sum(r[0] for r in all_scores)
        table = np.stack([r[1] for r in all_scores])
        av = table.mean(0)
        stress = np.mean([g[0] - pen / s[0, 0] for s, g, pen in all_scores])
        print(
            "immediate total",
            group,
            sums[:, 0],
            "date gain",
            av[0],
            "omit",
            (table[:, 0].sum() - table[:, 0]) / (len(group) - 1),
            "stress",
            stress,
            "1s",
            av[1],
            "random >= actual",
            sum(av[2:] >= av[0]),
            "valid",
            np.isfinite(av[2:]).sum(),
            "random mean",
            np.nanmean(av[2:]),
        )


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("d", type=Path)
    mode = arg.add_mutually_exclusive_group()
    mode.add_argument("--transfer", action="store_true")
    mode.add_argument(
        "--challenge", action="store_true", help="six historical dates and S05 timing-only control"
    )
    arg.add_argument("--details", action="store_true")
    args = arg.parse_args()
    sets, block = read(args.d, args.transfer, args.challenge)
    distinct = challenge_data(args.d, sets) if args.challenge else None
    for delay in (0, 100000):
        score(sets, block, delay, args.transfer, args.details, distinct)
    if not args.challenge:
        triggers(sets, block, args.transfer, args.details)

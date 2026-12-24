"""Exploratory T02 forecast. See tempo-plan.md before running.
Only standard library; no network or raw data output. --events optionally writes
derived source-row locators and log-scale predictions outside the checkout.
"""
import argparse
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, pstdev

SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {
    "sw106a": "2014-04-16", "sw114a": "2014-04-24",
    "sw119a": "2014-04-29", "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
# All documented tags on the same seven development dates (not spent dates).
ALL_DATES = {**DATES, "sw106b": DATES["sw106a"], "sw114b": DATES["sw114a"],
             "sw119b": DATES["sw119a"], "sw078b": DATES["sw078a"],
             "sw078c": DATES["sw078a"], "sw090b": DATES["sw090a"]}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    start: float
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def fifth(self):
        return self.start + sum(self.gaps[:4])

    @property
    def eligible(self):
        return len(self.gaps) >= 4

    @property
    def logspan(self):
        return math.log(sum(self.gaps[:4]))


@dataclass(frozen=True)
class Event:
    day: str
    rec: str
    cue: Call
    target: Call
    history: tuple
    features: tuple
    y: float

    @property
    def margin(self):
        return self.target.start - self.cue.fifth


def screen_focal_claims(groups):
    """Conservative same-day, equal-length, <2 ms all-ICI dual focal claims."""
    strata = defaultdict(list)
    for calls in groups.values():
        for c in calls:
            if c.role == 1 and c.gaps:
                strata[ALL_DATES[c.rec[:6]], len(c.gaps)].append(c)
    pairs = []
    for (day, _), calls in sorted(strata.items()):
        for a, b in itertools.combinations(sorted(calls, key=lambda c: c.row), 2):
            if a.rec[:6] == b.rec[:6]:
                continue
            delta = max(abs(x-y) for x, y in zip(a.gaps, b.gaps))
            if delta < .002:
                pairs.append(dict(date=day, row_a=a.row, row_b=b.row,
                                  tag_a=a.rec[:6], tag_b=b.rec[:6], max_gap_ms=1000*delta))
    return sorted(pairs, key=lambda p: (p['date'], p['row_a'], p['row_b']))


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Input differs from S01 release")
    groups = defaultdict(list)
    counts = Counter()
    bad = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["source_rows"] += 1
            rec = r["REC"]
            if rec[:6] not in ALL_DATES:
                counts["spent_or_unknown_tag"] += 1
                continue
            counts["development_rows"] += 1
            counts["selected_rows" if rec[:6] in DATES else "other_development_tag"] += 1
            try:
                n = int(r["nClicks"])
                gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
                role, start = int(r["Whale"]), float(r["TsTo"])
                if not (1 <= n <= 29 and role > 0 and math.isfinite(start)
                        and all(math.isfinite(g) and g > 0 for g in gaps)):
                    raise ValueError("invalid row")
                groups[rec].append(Call(i, rec, role, start, gaps))
            except (ValueError, KeyError):
                counts["invalid_rows"] += 1
                bad.add(rec)
    # A corrupted row would make preceding-history assignment unreliable.
    for rec in bad:
        counts["rows_in_invalid_recordings"] += len(groups.pop(rec, []))
    # Match before restricting to fixed tags; never strip individual calls.
    pairs = screen_focal_claims(groups)
    return {rec: sorted(calls, key=lambda c: (c.start, c.row))
            for rec, calls in groups.items() if rec[:6] in DATES}, counts, pairs


def disputed_rows(pairs):
    return {p[key] for p in pairs for key in ("row_a", "row_b")}


def write_csv(path, rows, fields=None):
    if path:
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields or list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def identity_report(pairs, excluded):
    for day in sorted(DATES.values()):
        on_day = [p for p in pairs if p["date"] == day]
        print("Focal screen", day, "pairs", len(on_day),
              "distinct rows", len(disputed_rows(on_day)))
    print("Focal screen total", len(pairs), "pairs",
          len(disputed_rows(pairs)), "distinct rows")
    for e in excluded:
        print("Disputed opportunity:", e)



def select(groups, disputed=frozenset()):
    events, counts, excluded = [], Counter(), []
    per_date = defaultdict(Counter)
    for rec, calls in sorted(groups.items()):
        day = DATES[rec[:6]]
        counts["recordings"] += 1
        cnt = per_date[day]
        cnt["recordings"] += 1
        def bump(key):
            counts[key] += 1
            cnt[key] += 1

        for i, b in enumerate(calls):
            if b.role != 1:
                continue
            bump("wearer_targets")
            if not b.eligible:
                bump("target_under_five")
                continue
            if i == 0 or calls[i - 1].role != 2:
                bump("preceding_not_role_2")
                continue
            a = calls[i - 1]
            if not a.eligible:
                bump("cue_under_five")
                continue
            if i >= 2 and calls[i-2].start == a.start or (
                    i+1 < len(calls) and calls[i+1].start == b.start):
                bump("tied_starts")
                continue
            if not 0.25 <= b.start - a.fifth <= 10:
                bump("margin_outside")
                continue
            prior = calls[:i-1]
            wearers = [c for c in prior if c.role == 1]
            others = [c for c in prior if c.role == 2]
            if len(wearers) < 2 or not others:
                bump("insufficient_history")
                continue
            b0, b1, a0 = wearers[-2], wearers[-1], others[-1]
            hist = (b0, b1, a0)
            if not all(c.eligible and c.end < a.start and
                       0 < a.start - c.start <= 60 for c in hist):
                bump("short_stale_or_overlapping_history")
                continue
            if any(c.start <= a.fifth <= c.end for c in prior):
                bump("overlapping_cue_fifth")
                continue
            # A tied earlier start could otherwise identify an ambiguous history.
            if any(sum(d.start == c.start for d in prior) > 1 for c in hist):
                bump("tied_history")
                continue
            contaminated = [c.row for c in (b0, b1, b) if c.row in disputed]
            if contaminated:
                bump("disputed_focal_identity")
                excluded.append(dict(date=day, rec=rec, cue=a.row, target=b.row,
                                     disputed_rows=";".join(map(str, contaminated))))
                continue
            x = (b1.logspan, b0.logspan, a0.logspan,
                 math.log1p(a.fifth-b1.start), math.log1p(b1.start-b0.start),
                 math.log1p(a.fifth-a0.start),
                 math.log1p(sum(a.start-30 <= c.start < a.start for c in prior)),
                 a.logspan)
            events.append(Event(day, rec, a, b, hist, x, b.logspan))
            bump("scored")
    return events, counts, per_date, excluded


def solve(a, b):
    """Pivoted Gaussian elimination for a small positive-definite system."""
    m = [list(row) + [v] for row, v in zip(a, b)]
    p = len(b)
    for j in range(p):
        k = max(range(j, p), key=lambda i: abs(m[i][j]))
        m[j], m[k] = m[k], m[j]
        v = m[j][j]
        if abs(v) < 1e-12:
            raise ArithmeticError("singular system")
        m[j] = [x/v for x in m[j]]
        for i in range(p):
            if i != j:
                v = m[i][j]
                m[i] = [a-v*b for a, b in zip(m[i], m[j])]
    return [row[-1] for row in m]


def fit(train, p):
    cols = list(zip(*(e.features[:p] for e in train)))
    mu = [mean(c) for c in cols]
    sd = [pstdev(c) or 1.0 for c in cols]
    ys = mean(e.y for e in train)
    z = [[(v-m)/s for v, m, s in zip(e.features[:p], mu, sd)]
         for e in train]
    gram = [[sum(row[i]*row[j] for row in z)+(i == j)
             for j in range(p)] for i in range(p)]
    rhs = [sum(row[i]*(e.y-ys) for row, e in zip(z, train)) for i in range(p)]
    coef = solve(gram, rhs)
    def predict(x):
        return ys + sum(c*(v-m)/s for c, v, m, s in zip(coef, x, mu, sd))
    return predict, coef


def grouped(items, key):
    groups = defaultdict(list)
    for e in items:
        groups[key(e)].append(e)
    return groups


def rmse(rows, field):
    by_date = grouped(rows, lambda r: r["date"])
    return math.sqrt(mean(mean((r[field]-r["y"])**2 for r in group)
                          for group in by_date.values()))


def compare(rows, first="baseline", second="enhanced"):
    if not rows:
        return None
    return rmse(rows, first), rmse(rows, second)


def evaluate(events):
    by_date = grouped(events, lambda e: e.day)
    if len(by_date) < 2:
        return [], {}
    preds, coef = [], {}
    for day, test in sorted(by_date.items()):
        train = [e for e in events if e.day != day]
        p0, _ = fit(train, 7)
        p1, c1 = fit(train, 8)
        coef[day] = c1[-1]
        decoys = {}
        for group in grouped(test, lambda e: e.rec).values():
            group.sort(key=lambda e: e.cue.start)
            if len(group) > 1:
                for a, b in zip(group, group[1:]+group[:1]):
                    decoys[a.target.row] = p1(a.features[:7]+(b.features[-1],))
        for e in test:
            preds.append(dict(date=day, rec=e.rec, cue=e.cue.row,
                              target=e.target.row, prior0=e.history[0].row,
                              prior1=e.history[1].row, prior_other=e.history[2].row,
                              margin=e.margin, y=e.y, persistence=e.features[0],
                              baseline=p0(e.features), enhanced=p1(e.features),
                              decoy=decoys.get(e.target.row)))
    return preds, coef


def report(preds, coefs):
    if not preds:
        print("INCONCLUSIVE: fewer than two evaluable dates")
        return
    by_date = grouped(preds, lambda r: r["date"])
    improvements = []
    print("date n baseline_RMSE enhanced_RMSE persistence_RMSE added_coef")
    for day, group in sorted(by_date.items()):
        a, b = compare(group)
        improvements.append(a*a-b*b)
        print(day, len(group), f"{a:.6f} {b:.6f} {rmse(group, 'persistence'):.6f}",
              f"{coefs[day]:+.6f}")
    a, b = compare(preds)
    relative = 1-b/a if a else 0.0
    observed = mean(improvements)
    flipped = [mean(s*v for s, v in zip(signs, improvements))
               for signs in itertools.product((-1, 1), repeat=len(improvements))]
    p = sum(x >= observed-1e-12 for x in flipped)/len(flipped)
    print(f"All n={len(preds)}, dates={len(by_date)}: baseline={a:.6f}, "
          f"enhanced={b:.6f}, persistence={rmse(preds, 'persistence'):.6f}, "
          f"relative improvement={relative:.2%}, sign-flip p={p:.6f}")
    better = sum(abs(r["enhanced"]-r["y"]) < abs(r["baseline"]-r["y"]) for r in preds)
    worse = sum(abs(r["enhanced"]-r["y"]) > abs(r["baseline"]-r["y"]) for r in preds)
    print(f"Individual enhanced wins/losses/ties: {better}/{worse}/{len(preds)-better-worse}")
    largest = max(sorted(by_date), key=lambda d: len(by_date[d]))
    print(f"Without largest date ({largest}):", compare([r for r in preds if r["date"] != largest]))
    strict = [r for r in preds if r["margin"] >= 1]
    s = compare(strict)
    print(f"Margin >= 1 s n={len(strict)}, dates={len(set(r['date'] for r in strict))}: {s}")
    shifted = [r for r in preds if r["decoy"] is not None]
    d = compare(shifted, "enhanced", "decoy")
    print(f"Rotation n={len(shifted)}, dates={len(set(r['date'] for r in shifted))}: "
          f"actual vs decoy {d}")
    positive = sum(v > 0 for v in coefs.values())
    gain_dates = sum(v > 0 for v in improvements)
    print(f"Positive coefficients {positive}/{len(by_date)}; improving dates "
          f"{gain_dates}/{len(by_date)}")
    primary = relative >= .05 and positive > len(by_date)/2 and gain_dates > len(by_date)/2 and p <= .05
    if len(by_date) < 4:
        verdict = "INCONCLUSIVE"
    elif not primary or (s and s[1] >= s[0]) or (d and d[1] <= d[0]):
        verdict = "FAILED operational forecast"
    elif not s or not d:
        verdict = "INCONCLUSIVE: missing stress test"
    else:
        verdict = "EXPLORATORY CANDIDATE, independent encounters needed"
    print("Verdict:", verdict)
    for r in sorted(preds, key=lambda r: (r["enhanced"]-r["y"])**2 -
                     (r["baseline"]-r["y"])**2, reverse=True)[:5]:
        print("Worst incremental miss:", r["date"], r["cue"], r["target"],
              f"y={r['y']:.3f} baseline={r['baseline']:.3f} enhanced={r['enhanced']:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--events", type=Path)
    parser.add_argument("--identity-pairs", type=Path,
                        help="Optional external CSV of candidate dual focal claims")
    parser.add_argument("--identity-exclusions", type=Path,
                        help="Optional external CSV of abstained opportunities")
    parser.add_argument("--legacy-unscreened", action="store_true",
                        help="Historical replay only: do not exclude disputed focal claims")
    args = parser.parse_args()
    groups, counts, pairs = load(args.dialogues)
    disputed = set() if args.legacy_unscreened else disputed_rows(pairs)
    events, gates, per_date, excluded = select(groups, disputed)
    print("Mode:", "HISTORICAL UNSCREENED (known attribution flaw)" if args.legacy_unscreened
          else "REVIEW-CORRECTED")
    identity_report(pairs, excluded)
    write_csv(args.identity_pairs, pairs,
              ["date", "row_a", "row_b", "tag_a", "tag_b", "max_gap_ms"])
    write_csv(args.identity_exclusions, excluded,
              ["date", "rec", "cue", "target", "disputed_rows"])
    print("Input:", dict(counts))
    print("Gates:", dict(gates))
    for day in sorted(DATES.values()):
        print(day, dict(per_date[day]))
    preds, coef = evaluate(events)
    report(preds, coef)
    if preds:
        write_csv(args.events, preds)


if __name__ == "__main__":
    main()

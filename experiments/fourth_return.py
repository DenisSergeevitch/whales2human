"""T-209. Common-clock W04 return test. See fourth-return-plan.md."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby, pairwise, product
from math import lcm
from pathlib import Path
from random import Random
from statistics import mean, median

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from third_click import Call, micros
from third_click_transfer import MAY, checked, manifest, screen

SEC = 1_000_000  # microseconds
LIMIT = 8 * SEC
TAGS = "sw106a sw114b sw119b sw061b sw078a sw085a sw090a".split()
DAYS = dict(zip([tag[:5] for tag in TAGS],
                "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
LABELS = "dswp-2014-2016-retagged-maor-2025.csv"
PINS = manifest("inputs.sha256")
PINS[LABELS] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def development(root):
    """Screen all same-day wearer credits before taking a single view."""
    records, credits = defaultdict(list), defaultdict(list)
    disputed, skipped = set(), Counter()
    name = "S01/sperm-whale-dialogues.csv"
    with checked(root / name, PINS[name]).open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            rec = r["REC"]
            day = DAYS.get(rec[:5])
            if not day:
                skipped["spent"] += 1
                continue
            gaps = tuple(micros(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            c = Call(i, rec, r["Whale"], micros(r["TsTo"]), gaps, day)
            if c.role == "1" and gaps:
                group = credits[day, len(gaps)]
                for other in group:
                    if rec[:6] != other.rec[:6] and all(
                            abs(x-y) <= 2000 for x, y in zip(gaps, other.gaps)):
                        disputed.update((c, other))
                group.append(c)
            if rec[:6] in TAGS:
                records[day, rec].append(c)
            else:
                skipped["other tag"] += 1
    print("S01 omitted", dict(skipped), "disputed across views", len(disputed))
    return records, disputed


def transfer(root):
    records, skipped = defaultdict(list), Counter()
    for name in sorted(k for k in PINS if k.startswith("S04/")):
        file = checked(root / name, PINS[name])
        rec, tag = file.stem, file.stem[:6]
        sh = xlrd.open_workbook(str(file)).sheet_by_index(0)
        if rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            skipped["disputed"] += sh.nrows - 1
        elif not set(sh.col_values(1, 1)) <= {0, 1}:
            skipped["unassigned"] += sh.nrows - 1
        elif tag == "sw140a":
            skipped["other tag"] += sh.nrows - 1
        else:
            for i in range(1, sh.nrows):
                row = sh.row_values(i)
                times = [micros(str(t)) for t in row[4:] if t != ""]
                gaps = tuple(b-a for a, b in pairwise(times))
                if len(times) != row[0] or min(gaps) <= 0:
                    raise ValueError((rec, i+1))
                records[MAY[tag], rec].append(
                    Call(i+1, rec, str(int(row[1])), times[0], gaps, MAY[tag]))
    print("May omitted", dict(skipped))
    return records, set()


def focal_audit(root, forecasts):
    """Check the three labels without replacing, selecting or predicting any row."""
    labels = defaultdict(list)
    with checked(root / LABELS, PINS[LABELS]).open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Tag"] in TAGS:
                key = tuple(micros(r[k]) for k in ("TsTo", "ICI1", "ICI2"))
                labels[r["Tag"]].append((key, int(float(r["Focal"]))))

    def status(c):
        key = (c.start, *c.gaps[:2])
        hits = [v for point, v in labels[c.rec[:6]] if len(key) == 3 and
                max(abs(x-y) for x, y in zip(point, key)) <= 1000]
        if len(hits) != 1:
            return "unmatched"
        return "pass" if hits[0] == (c.role == "1") else "disagree"

    checks = {}
    for f in forecasts:
        q = f.case
        flags = [status(c) for c in (q.p, q.a, q.b)]
        checks[f] = ("pass" if flags == ["pass"]*3 else "/".join(flags),)
    return checks


def sharp_opening(a):
    g, h, j = a.gaps[:3]
    return 6*j < g+h


@dataclass(frozen=True)
class Return:
    p: Call  # B's latest start at the decision
    a: Call
    b: Call  # B's next start, outcome only
    now: int
    x: tuple

    @property
    def sharp(self):
        return sharp_opening(self.a)

    @property
    def wait(self):
        return self.b.start - self.now


def select(records, disputed):
    cases, flow = [], defaultdict(Counter)
    sharp_flow = Counter()
    for (day, rec), calls in sorted(records.items()):
        n = flow[day]
        calls.sort(key=lambda c: (c.start, c.row))
        marks = [(t, c) for c in calls for t in c.clicks()]
        n.update(files=1, calls=len(calls), clicks=len(marks))
        used = set()

        def clash(c, times):
            return any(abs(t-u) <= 2000 and c != d for t in times for u, d in marks)

        decisions = [(a.start+sum(a.gaps[:2])+160000, a.row, a) for a in calls
                     if len(a.gaps) >= 3 and min(a.gaps[:2]) >= 220000
                     and 15000 <= a.gaps[2] < 160000]
        for now, _, a in sorted(decisions):
            def count_stage(stage):
                n[stage] += 1
                if sharp_opening(a):
                    sharp_flow[stage] += 1

            count_stage("W04")
            recent = [c for c in calls if now-LIMIT <= c.start <= now]
            p = next((c for c in reversed(recent) if (c.role == "1") != (a.role == "1")), None)
            if p is None:
                count_stage("no_recent_B")
                continue
            if a in disputed or p in disputed or clash(a, list(a.clicks())[:4]) or clash(p, [p.start]):
                count_stage("source")
                continue
            if p in used:
                count_stage("pending")
                continue
            used.add(p)
            prior = [c for c in calls if c.role == p.role and c.start <= now]
            period = p.start-prior[-2].start if len(prior) > 1 else LIMIT+1
            last = max(t for c in prior for t in c.clicks() if t <= now)
            count = sum(c.role == p.role for c in recent)
            # In millionths of the specified units, keeping distance ties exact.
            x = (now-p.start, period if period <= LIMIT else 4*SEC, SEC*(period > LIMIT),
                 now-last, SEC*(p.role == "1"), SEC*count, SEC*(len(recent)-count),
                 10*a.gaps[0], 10*a.gaps[1])
            b = next((c for c in calls if c.role == p.role and c.start > now), None)
            if b is None or b.start-now > LIMIT:
                count_stage("missing" if b is None else "late")
            elif b in disputed or clash(b, [b.start]):
                count_stage("target_conflict")
            else:
                count_stage("eligible")
                cases.append(Return(p, a, b, now, x))
    for day, counts in sorted(flow.items()):
        print(day, dict(counts))
    print("Total", dict(sum(flow.values(), Counter())))
    print("Sharp only", dict(sharp_flow))
    return cases


@dataclass(frozen=True)
class Forecast:
    case: Return
    base: float

    def error(self, delay=0):
        return abs(min(LIMIT, self.base+delay) - self.case.wait)

    def gain(self, delay=100000):
        return self.error() - self.error(delay)


def predict(cases, development_cases):
    train = [q for q in development_cases if not q.sharp]
    result = []
    for q in cases:
        peers = [r for r in train if r.a.date != q.a.date]
        if len(peers) >= 5:
            peers.sort(key=lambda r: (sum((i-j)**2 for i, j in zip(q.x, r.x)),
                                      r.a.date, r.a.rec, r.a.row))
            result.append(Forecast(q, median(r.wait for r in peers[:15])))
    print("Insufficient peers", len(cases)-len(result))
    return result


def by_date(rows, metric):
    return [mean(metric(f) for f in day)/1000 for _, day in
            groupby(rows, lambda f: f.case.a.date)]


def summary(label, rows):
    if not rows:
        print(label, "n=0")
        return
    seven = sum(len(f.case.a.gaps) >= 6 for f in rows)
    wins = sum(f.gain() > 0 for f in rows)
    ties = sum(f.gain() == 0 for f in rows)
    base = mean(by_date(rows, Forecast.error))
    gain = mean(by_date(rows, Forecast.gain))
    print(f"{label}: seven {seven}/{len(rows)}, ms {base:.3f} -> {base-gain:.3f}, "
          f"saved {gain:+.3f}, W/T/L {wins}/{ties}/{len(rows)-wins-ties}")


def pairing_bound(groups, sharp):
    """Subtract the exact mean over shifts at the same delay, keeping date weights."""
    counts = Counter(f.case.a.date for f in sharp)
    weights = {}
    expected = 0
    for group in groups:
        rate = mean(f.case.sharp for f in group)
        if 0 < rate < 1:
            print("Mixed", group[0].case.a.rec, group[0].case.a.role, group[0].case.p.role,
                  "sharp/total", sum(f.case.sharp for f in group), len(group))
        for f in group:
            expected += rate * (len(f.case.a.gaps) >= 6)
            if 0 < rate < 1:
                weights[f] = (f.case.sharp-rate) / (counts[f.case.a.date]*len(counts))

    def extra(k):
        return sum(w*f.gain(k) for f, w in weights.items())/1000

    best, delay = max((extra(k), -k) for k in bends(weights))
    print(f"Shift expectation seven {expected:.4f}, extra at 100 ms {extra(100000):+.4f}, "
          f"max extra {best:.4f} ms at {-delay/1000:.3f} ms")


def bends(rows):
    # Capped absolute error is linear between hits, cap points and endpoints.
    knots = {0, 300000}
    for f in rows:
        knots.update(t-f.base for t in (f.case.wait, LIMIT) if 0 < t-f.base < 300000)
    return knots


def exact_tail(movable, score):
    """Count rotations by change from observed. Constant-label groups cancel."""
    totals = Counter({0: 1})
    for group in movable:
        values = [sum(score(f) for i, f in enumerate(group) if group[i-k].case.sharp)
                  for k in range(len(group))]
        changes = Counter(x-values[0] for x in values)
        updated = Counter()
        for old, count in totals.items():
            for delta, times in changes.items():
                updated[old+delta] += count*times
        totals = updated
    return sum(n for delta, n in totals.items() if delta >= 0) / totals.total()


def challenge(rows, sharp):
    if not sharp:
        return
    days = sorted({f.case.a.date for f in sharp})
    values = by_date(sharp, Forecast.gain)
    for d in days:
        summary("Omit "+d, [f for f in sharp if f.case.a.date != d])
    flips = [sum(x*y for x, y in zip(signs, values))
             for signs in product((-1, 1), repeat=len(days))]
    print("Date sign flips >= observed", sum(x >= sum(values)-1e-9 for x in flips), "/", len(flips))
    knots = bends(sharp)
    best, delay = max((mean(by_date(sharp, lambda f: f.gain(k))), -k) for k in knots)
    print(f"Hindsight max {best:.3f} ms at {-delay/1000:.3f} ms ({len(knots)} knots)")

    groups = defaultdict(list)
    for f in rows:
        q = f.case
        groups[q.a.rec, q.a.role, q.p.role].append(f)
    movable = [g for g in groups.values() if len({f.case.sharp for f in g}) > 1]
    rng = Random(270)
    null, seven = [], []
    for _ in range(999):
        shifted = []
        for g in groups.values():
            k = rng.randrange(len(g))
            shifted.extend(f for i, f in enumerate(g) if g[i-k].case.sharp)
        null.append(mean(by_date(shifted, Forecast.gain)))
        seven.append(sum(len(f.case.a.gaps) >= 6 for f in shifted))
    tail = 1 + sum(x >= mean(values)-1e-9 for x in null)
    print("Mixed groups", len(movable), "movable sharp",
          sum(f.case.sharp for g in movable for f in g),
          f"shift mean {mean(null):+.3f} ms, tail {tail}/1000")
    observed = sum(len(f.case.a.gaps) >= 6 for f in sharp)
    print("Caller seven under shifts", round(mean(seven), 3),
          "add-one tail", 1+sum(x >= observed for x in seven), "/1000")
    counts = Counter(f.case.a.date for f in sharp)
    common = lcm(*counts.values())
    tail = exact_tail(movable, lambda f: f.gain() * (common // counts[f.case.a.date]))
    caller = exact_tail(movable, lambda f: len(f.case.a.gaps) >= 6)
    print(f"Exact fractions tying or beating observed: return {tail:.7f}, seven {caller:.7f}")
    pairing_bound(groups.values(), sharp)


def report(rows, checks, details):
    sharp = [f for f in rows if f.case.sharp]
    for d, group in groupby(rows, lambda f: f.case.a.date):
        block = list(group)
        summary(d+" sharp", [f for f in block if f.case.sharp])
        summary(d+" mild placebo", [f for f in block if not f.case.sharp])
    for label, subset in [("Sharp", sharp), ("Mild placebo", [f for f in rows if not f.case.sharp])]:
        calls = {c for f in subset for c in (f.case.p, f.case.a, f.case.b)}
        print("Recordings, calls, clicks", len({c.rec for c in calls}), len(calls),
              sum(1+len(c.gaps) for c in calls))
        summary(label, subset)
        print("Assignment", dict(Counter(checks[f][0] for f in subset)))
    challenge(rows, sharp)
    summary("B wearer", [f for f in sharp if f.case.p.role == "1"])
    summary("Lead >=100 ms", [f for f in sharp if f.case.b.start-f.case.now
                              + 160000-f.case.a.gaps[2] >= 100000])
    summary("B before A", [f for f in sharp if f.case.p.start < f.case.a.start])
    summary("B during opening", [f for f in sharp if f.case.p.start >= f.case.a.start])
    summary("Prior B continues past decision",
            [f for f in sharp if f.case.p.start+sum(f.case.p.gaps) > f.case.now])
    summary("No later mark in prior B",
            [f for f in sharp if f.case.p.start+sum(f.case.p.gaps) <= f.case.now])
    summary("Source check pass", [f for f in sharp if checks[f][0] == "pass"])
    if details:
        print("case day rec prior A target roles sharp seven base_us wait_us "
              "error_us delayed_error_us saved_us check [within margin]")
        for f in rows:
            q = f.case
            print("case", q.a.date, q.a.rec, q.p.row, q.a.row, q.b.row, q.a.role+"/"+q.p.role,
                  int(q.sharp), int(len(q.a.gaps) >= 6), f.base, q.wait, f.error(),
                  f.error(100000), f.gain(), *checks[f])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--dev-only", action="store_true")
    args = parser.parse_args()
    dev = select(*development(args.root))
    early = predict(dev, dev)
    report(early, focal_audit(args.root, early), args.details)
    # W04 reconstructed S01 row 110. Check the effect of dropping this disputed call.
    clean = [f for f in early if 110 not in (f.case.p.row, f.case.a.row, f.case.b.row)]
    summary("Sharp without row 110", [f for f in clean if f.case.sharp])
    largest = Counter(f.case.a.date for f in early if f.case.sharp).most_common(1)[0][0]
    smaller = [q for q in dev if q.a.date != largest]
    print("Refit without", largest)
    refit = predict(smaller, smaller)
    kept = [f for f in refit if f.case.sharp]
    summary("Refit", kept)
    challenge(refit, kept)
    if not args.dev_only:
        may = predict(select(*transfer(args.root)), dev)
        report(may, screen(may, args.root), args.details)

"""W03 extension. Forecast B2 at A2 in interleaved openings. See inside-opening-plan.md."""
import argparse
import csv
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, pairwise, product
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
MS = 1_000_000  # integer nanoseconds
DEV = "106a 114b 119b 061b 078a 085a 090a".split()
TEST = ["103a", "140b", "143a"]
EPS = 2 * MS


def ns(value):
    return round(Decimal(str(value)) * 10**9)


def files(root, sources, manifest="inputs.tsv", stems=None):
    with (HERE / "lead-runs" / manifest).open(encoding="utf8") as stream:
        for source, digest, name, _ in csv.reader(stream, delimiter="\t"):
            if source in sources and (stems is None or Path(name).stem in stems):
                path = root / name
                if sha256(path.read_bytes()).hexdigest() != digest:
                    raise ValueError(f"Check version of {name}")
                yield source, path


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    role: int
    times: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def start(self):
        return self.times[0]

    @property
    def gap(self):
        return self.times[1] - self.start if len(self.times) > 1 else 0

    def valid(self):
        return 15 * MS <= self.gap <= 1000 * MS


def read(root, tags):
    """One recording view per day. Other views can only veto disputed credits."""
    recs, credits, skipped = defaultdict(list), defaultdict(list), Counter()

    def add(c, use=True):
        if c.role == 1 and len(c.times) >= 4:
            credits[c.tag[:3], len(c.times)].append(c)
        if use and c.tag in tags:
            recs[c.rec].append(c)
        elif use:
            skipped["alternate view"] += 1

    for source, path in files(root, {"S01"} if tags == DEV else {"S19A", "S04"}):
        if source == "S04":
            import xlrd
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            use = True
            if path.stem in {"sw140b_Coda_27", "sw143a_Coda_8"}:
                skipped["disputed sheet"] += sheet.nrows - 1
                use = False
            elif not set(sheet.col_values(1, 1)) <= {0, 1}:
                skipped["incomplete sheet"] += sheet.nrows - 1
                use = False
            for j in range(1, sheet.nrows):
                row = sheet.row_values(j)
                times = tuple(ns(t) for t in row[4:] if t != "")
                add(Call(path.stem, j + 1, int(row[1] == 1), times), use)
        else:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for i, r in enumerate(csv.DictReader(stream), 2):
                    rec = r["REC"]
                    if source == "S01" and rec[2:5] not in {t[:3] for t in DEV}:
                        continue
                    if source == "S19A" and r["Tag"] != "sw103a":
                        continue
                    gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(float(r["nClicks"])))]
                    times = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
                    add(Call(rec, i, int(r["Whale"]), times))
    disputed = set()
    for group in credits.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and all(abs((y-x) - (v-u)) <= EPS for (x, y), (u, v)
                                      in zip(pairwise(a.times), pairwise(b.times))):
                disputed.update((a, b))
    print("Before pairing", dict(skipped))
    return [sorted(v, key=lambda c: (c.start, c.row)) for _, v in sorted(recs.items())], disputed


def forecast(old_a, old_b, elapsed, lag):
    # Durations doubled so that half steps and all ties are exact.
    return tuple(max(2 * elapsed, guess) for guess in
                 (2 * old_b, old_a + old_b, elapsed + lag + old_b))


@dataclass(frozen=True)
class Case:
    p: Call  # previous A
    q: Call  # previous B
    a: Call
    b: Call

    @property
    def elapsed(self):
        return self.a.times[1] - self.b.start

    @property
    def lag(self):
        return self.b.start - self.a.start

    def estimates(self, lag=None):
        return forecast(self.p.gap, self.q.gap, self.elapsed, self.lag if lag is None else lag)

    def errors(self, lag=None):
        return tuple(abs(g - 2 * self.b.gap) for g in self.estimates(lag))

    def detail(self):
        print(self.b.tag, self.b.rec, self.p.row, self.q.row, self.a.row, self.b.row,
              self.a.role, self.b.role, ms(self.lag, self.elapsed, self.p.gap, self.q.gap,
              self.a.gap, self.b.gap, self.q.gap - self.elapsed, self.b.gap - self.elapsed),
              doubled(*self.estimates()), doubled(*self.errors()))


def select(recs, disputed):
    counts, cases = Counter(), []
    for calls in recs:
        starts = Counter(c.start for c in calls)
        marks = [(t, c.row) for c in calls for t in c.times]

        def conflict(c, t, until=math.inf):
            return any(k != c.row and x <= until and abs(t - x) <= EPS for x, k in marks)

        def reason(i, b):
            if not i:
                return "first"
            a = calls[i-1]
            if (a.role == 1) == (b.role == 1):
                return "roles"
            if not a.valid():
                return "invalid A2"
            now = a.times[1]
            if not a.start < b.start < now:
                return "order"
            if i+1 < len(calls) and calls[i+1].start <= now:
                return "third start"
            if len(b.times) > 1 and b.times[1] <= now:
                return "B2 already marked"
            p, q = (next((c for c in reversed(calls[:i-1]) if c.role == r), None)
                    for r in (a.role, b.role))
            if not p or not q or a.start-p.start > 16_000*MS or b.start-q.start > 16_000*MS:
                return "no recent history"
            if not p.valid() or not q.valid() or max(p.times + q.times) >= a.start:
                return "invalid history"
            group = p, q, a, b
            if any(starts[c.start] != 1 for c in group):
                return "tied starts"
            if any(conflict(c, t, now) for c in group for t in c.times[:2] if t <= now):
                return "conflict by A2"
            # Retrospective validation only. None of these fields enters forecast().
            if not b.valid():
                return "missing/outside B2"
            if any(c in disputed for c in group):
                return "double credit"
            if any(conflict(c, t) for c in group for t in c.times[:2]):
                return "later conflict"
            cases.append(Case(*group))
            return "scored"

        for i, b in enumerate(calls):
            counts[reason(i, b)] += 1
    print(len(recs), "recordings", counts.total(), "calls",
          sum(len(c.times) for v in recs for c in v), "marks", dict(counts))
    return cases


def ms(*values):
    return " ".join(f"{v / MS:.6f}" for v in values)


def doubled(*values):
    return ms(*(v / 2 for v in values))


def scores(cases):
    daily = defaultdict(list)
    for c in cases:
        daily[c.b.tag].append(c.errors())
    return [mean(mean(e[j] for e in rows) for rows in daily.values()) / (2 * MS)
            for j in range(3)]


def report(label, cases):
    if not cases:
        print(label, "empty")
        return
    last, both, new = scores(cases)
    delta = [e[0]-e[2] for e in map(Case.errors, cases)]
    wins, ties = sum(d > 0 for d in delta), delta.count(0)
    print(label, len(cases), len({c.b.tag for c in cases}),
          f"{last:.6f} {both:.6f} {new:.6f} {last-new:+.6f} {both-new:+.6f}",
          wins, ties, len(cases)-wins-ties)


def shifts(cases, whole=False):
    # Exactly compare date-weighted errors by clearing the denominators.
    blocks = defaultdict(list)
    n = Counter(c.b.tag for c in cases)
    for c in cases:
        blocks[c.b.rec, c.b.role == 1].append(c)
    scale = math.lcm(*n.values())
    options, movable = [], 0
    for v in blocks.values():
        weight = scale // n[v[0].b.tag]
        losses, changed = [], set()
        for k in range(len(v)):
            lags = [v[i-k].a.gap - c.elapsed if whole else v[i-k].lag
                    for i, c in enumerate(v)]
            if min(lags) <= EPS:
                continue
            changed.update(i for i, c in enumerate(v) if lags[i] != c.lag)
            losses.append(weight * sum(c.errors(lag)[2] for c, lag in zip(v, lags)))
        movable += len(changed)
        options.append(losses)
    rng = random.Random(233)
    observed = sum(x[0] for x in options)
    tail = 1 + sum(sum(rng.choice(x) for x in options) <= observed for _ in range(9999))
    print("whole" if whole else "lag", "rotations", len(blocks), "blocks",
          movable, "movable", tail, "/ 10000")
    total = math.prod(map(len, options))
    if total <= 100_000:
        print("exact at least as good", sum(sum(x) <= observed for x in product(*options)),
              "/", total)


def ceiling(cases):
    # With a floor, the absolute loss can bend both ways. Check every
    # intersection with the observation or floor, as well as both endpoints.
    n = Counter(c.b.tag for c in cases)
    weights = {Fraction(0), Fraction(1)}
    for c in cases:
        if c.a.gap != c.q.gap:
            for point in (c.elapsed, c.b.gap):
                w = Fraction(point - c.q.gap, c.a.gap - c.q.gap)
                if 0 < w < 1:
                    weights.add(w)

    def error(w):
        loss = 0
        for c in cases:
            guess = c.q.gap + w * (c.a.gap - c.q.gap)
            loss += abs(max(guess, c.elapsed) - c.b.gap) / n[c.b.tag]
        return loss / (len(n) * MS)

    best, w = min((error(w), w) for w in weights)
    print(f"hindsight weight {float(w):.6f} error {float(best):.6f} "
          f"saved {float(error(Fraction(0))-best):.6f}")


def pulse_check(root, tags, cases, details):
    """Require a four-call match, no partial or nearest-neighbor substitutions."""
    rows, sheets = defaultdict(list), {}
    sources = {"S19A"} if tags == DEV else {"S19A", "S04"}
    for source, path in files(root, sources):
        if source == "S04":
            import xlrd
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i, x in enumerate(sheet.col_values(3, 1), 2):
                if isinstance(x, float) and 1 <= x <= 8:
                    sheets[path.stem, i] = Decimal(str(x))
        else:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for i, r in enumerate(csv.DictReader(stream), 2):
                    tag = r["Tag"][2:]
                    if tag not in tags:
                        continue
                    n = int(r["nClicks"])
                    if n > 40:  # row 396 claims 54 clicks, beyond the columns
                        continue
                    pulse = [Decimal(r[f"IPI{j}"]) for j in range(1, n+1) if r[f"IPI{j}"]]
                    ipi = [x for x in pulse if x.is_finite() and 1 <= x <= 8]
                    gaps = tuple(ns(r[f"ICI{j}"]) for j in range(1, n))
                    rows[tag, n].append((i, ns(r["TsTo"]), gaps, r["Focal"], ipi))

    def value(c):
        if c.tag in {"140b", "143a"}:
            return sheets.get((c.rec, c.row))
        matches = [(i, focal, ipi) for i, t, gaps, focal, ipi in rows[c.tag, len(c.times)]
                   if abs(t - c.start) <= EPS and all(abs(y-x-g) <= EPS
                   for (x, y), g in zip(pairwise(c.times), gaps))]
        if len(matches) == 1:
            i, focal, ipi = matches[0]
            if (c.tag != "103a" or i == c.row) and focal and float(focal) == int(c.role == 1):
                return median(ipi) if len(ipi) >= 2 else None

    counts, passed = Counter(), []
    for c in cases:
        p, q, a, b = map(value, (c.p, c.q, c.a, c.b))
        if None in (p, q, a, b):
            status = "unresolved"
        elif max(abs(p-a), abs(q-b)) > Decimal(".05"):
            status = "history"
        elif min(abs(x-y) for x in (p, a) for y in (q, b)) <= Decimal(".10"):
            status = "separation"
        else:
            status = "pass"
            passed.append(c)
        counts[status] += 1
        if details:
            print("pulse", c.a.rec, c.a.row, c.b.row, p, q, a, b, status)
    print("IPI screen", dict(counts))
    report("pulse-separated", passed)


def checks(root, tags, cases, details):
    shifts(cases, whole=True)
    ceiling(cases)
    print("pooled MAE", doubled(*(mean(v) for v in zip(*(c.errors() for c in cases)))))
    used, disjoint = set(), []
    for c in cases:
        calls = {c.p, c.q, c.a, c.b}
        if not calls & used:
            used.update(calls)
            disjoint.append(c)
    report("disjoint", disjoint)
    if tags == DEV:
        report("minus-two", [c for c in cases if c.a.row not in (1784, 1917)])
    changes = []
    print("scored recordings", len({c.a.rec for c in cases}),
          "distinct calls", len({x for c in cases for x in (c.p, c.q, c.a, c.b)}),
          "old beat reached", sum(c.elapsed >= c.q.gap for c in cases))
    if tags == TEST:
        report("minus-25-pair", [c for c in cases if (c.a.rec, c.a.row)
                                 != ("sw140b_Coda_25", 16)])
    for i, c in enumerate(cases):
        if len(cases) > 1:
            last, both, new = scores(cases[:i] + cases[i+1:])
            changes.append((last-new, c.a.rec, c.a.row, c.b.row, both-new))
    if changes:
        for gain, rec, a, b, other in (min(changes), max(changes)):
            print("single deletion extreme", rec, a, b, f"{gain:+.6f} {other:+.6f}")
    pulse_check(root, tags, cases, details)


def run(root, tags, details):
    recs, disputed = read(root, tags)
    cases = select(recs, disputed)
    print("subset N dates repeat shared updated saved-vs-repeat saved-vs-shared better tie worse")
    for t in tags:
        report(t, [c for c in cases if c.b.tag == t])
    report("equal-date", cases)
    if not cases:
        return
    for t in tags:
        if any(c.b.tag == t for c in cases):
            report("omit-" + t, [c for c in cases if c.b.tag != t])
    report("wearer-B", [c for c in cases if c.b.role == 1])
    report("outside-W03-hits", [c for c in cases if c.b.tag not in {"085a", "140b"}])
    report("50ms", [c for c in cases if min(c.q.gap, c.b.gap) - c.elapsed >= 50*MS])
    shifts(cases)
    checks(root, tags, cases, details)
    if details:
        print("tag REC prevA prevB A B roleA roleB lag elapsed oldA oldB A_gap B_gap "
              "until_old_B until_B2 repeat shared updated err_repeat err_shared err_updated (ms)")
        for c in cases:
            c.detail()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--dev-only", action="store_true")
    args = parser.parse_args()
    run(args.root, DEV, args.details)
    if not args.dev_only:
        run(args.root, TEST, args.details)

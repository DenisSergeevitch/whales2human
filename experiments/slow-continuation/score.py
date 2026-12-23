"""T-2105. Recount and match earlier windows in the fixed T-2038 tables."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
MAIN = ("2022", "2024")
SEASONS = (*MAIN, "2023")


def verify(root):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"wrong SHA-256 for {name}")


@dataclass(frozen=True)
class Bout:
    row: int
    start: int  # hundredths of a second
    end: int
    angle: float
    clicks: int
    scatter: float


@dataclass(frozen=True)
class Sector:
    row: int
    angle: float
    active: str  # one character per 5 s


def read(root, season):
    def rows(table):
        with (root / f"{season}-{table}.csv").open(newline="") as stream:
            yield from enumerate(csv.DictReader(stream), 2)

    def ticks(value):
        return int(100 * Decimal(value))

    times = {r["recording"]: int(r["seconds"]) for _, r in rows("recordings")}
    bouts, sectors = defaultdict(list), defaultdict(list)
    for i, r in rows("bouts"):
        bouts[r["recording"]].append(Bout(
            i, ticks(r["begin"]), ticks(r["end"]), float(r["bearing"]),
            int(r["clicks"]), float(r["scatter"])))
    for i, r in rows("listeners"):
        if r["who"] == "listener":
            flags = "".join("1" if int(c, 36) >= 2 else "0" for c in r["clicks_in_5s"])
            sectors[r["recording"]].append(Sector(i, float(r["bearing"]), flags))
    for name in sorted(bouts):
        yield season, name, times[name], sorted(bouts[name], key=lambda x: x.start), sectors[name]


def anchors(bouts, seconds, counts):
    last = None
    for a in bouts:
        gap_ok = last is None or a.start - last > 9000
        last = a.start  # even a discarded bout resets this clock
        if not 6000 <= a.start <= (seconds - 60) * 100:
            counts["edge"] += 1
        elif not gap_ok:
            counts["spacing"] += 1
        else:
            counts["starts"] += 1
            yield a


def random_grid(seconds):
    """Probability mass at each rounded boundary under a uniform random time."""
    for j in range(12, (seconds - 60) // 5 + 2):
        hi, lo = min(5*j + 2.5, seconds - 60), max(5*j - 2.5, 60)
        if hi > lo:
            yield j, (hi - lo) / (seconds - 120)


def recount(records):
    """Keep the parent's rounding here only. Integrate over all possible decoys."""
    n = Counter()
    observed, fixed_sector, fixed_history = [], [], []
    expected_n = expected_y = 0.0
    for _, _, seconds, bouts, sectors in records:
        for a in anchors(bouts, seconds, n):
            i = round(a.start / 500)
            n["no_sector"] += not sectors
            for b in sectors:
                n["pairs"] += 1
                s = b.active
                history = s[i-3:i]
                mass = hits = same_mass = same_hits = 0.0
                same_count = 0
                for j, p in random_grid(seconds):
                    if s[j-3:j].count("1") < 2:
                        continue
                    y = "1" in s[j:j+3]
                    mass += p
                    hits += p * y
                    if s[j-3:j] == history:
                        same_count += 1
                        same_mass += p
                        same_hits += p * y
                expected_n += mass
                expected_y += hits
                if history.count("1") >= 2:
                    observed.append("1" in s[i:i+3])
                    fixed_sector.append(hits / mass)
                    fixed_history.append(same_hits / same_mass)
                    n["singleton"] += same_count == 1
    values = expected_y / expected_n, fmean(fixed_sector), fmean(fixed_history), fmean(observed)
    print("parent", dict(n), f"continued={sum(observed)}/{len(observed)}",
          f"random={expected_y:.6f}/{expected_n:.6f}")
    print("random -> same direction -> same history -> observed",
          " ".join(f"{100*x:.4f}%" for x in values))
    print("successive changes (pp)", " ".join(f"{100*(y-x):+.4f}" for x, y in zip(values, values[1:])))
    return values


def clear(k, bouts, omit=None):
    """Half-open 35 s window versus closed slow bouts."""
    return all(a == omit or a.end < 500*(k-3) or a.start >= 500*(k+4) for a in bouts)


def continuation(s, k):
    return int("1" in s[k+1:k+4])


def controls(s, k, seconds, bouts, variant):
    """Return (bin, outcome) pairs. Primary inputs end before the case's history."""
    found = []
    for j in range(12, (seconds - 60)//5 + 1):
        if variant == "future":
            if j < k + 7:
                continue
        elif j > k - (10 if variant == "longer" else 7):
            continue
        if j+4 > len(s) or s[j-3:j] != s[k-3:k] or not clear(j, bouts):
            continue
        if variant == "longer" and s[j-6:j-3].count("1") != s[k-6:k-3].count("1"):
            continue
        found.append((j, continuation(s, j)))
    return tuple(found)


@dataclass(frozen=True)
class Case:
    season: str
    name: str
    a: Bout
    b: Sector
    k: int
    y: int
    past: tuple

    @property
    def day(self):
        return date.fromisoformat(self.name.split(".")[1][:8])  # Python 3.11+

    @property
    def week(self):
        return (self.day - date(1970, 1, 1)).days // 7

    @property
    def delta(self):
        return self.y - fmean(y for _, y in self.past)

    def placebo(self):
        diffs = []
        for j, y in self.past:
            earlier = [v for h, v in self.past if h <= j-7]
            if earlier:
                diffs.append(y - fmean(earlier))
        return fmean(diffs) if diffs else None


def cases(records, variant="main"):
    n, out = Counter(), []
    for season, name, seconds, bouts, sectors in records:
        for a in anchors(bouts, seconds, n):
            k = a.start // 500 - (7 if variant == "early" else 0)
            for b in sectors:
                n["pairs"] += 1
                if variant == "clearer" and (a.clicks < 7 or a.scatter >= .05):
                    n["weak"] += 1
                    continue
                if variant == "far" and any(abs((b.angle-x.angle+180) % 360-180) <= 30 for x in bouts):
                    n["near"] += 1
                    continue
                s = b.active
                if k < 3 or k+4 > len(s) or 5*(k+4) > seconds:
                    n["missing"] += 1
                elif not clear(k, bouts, None if variant == "early" else a):
                    n["overlap"] += 1
                elif s[k-3:k].count("1") < 2:
                    n["inactive"] += 1
                else:
                    matches = controls(s, k, seconds, bouts, variant)
                    out.append(Case(season, name, a, b, k, continuation(s, k), matches))
    return out, n


def interval(pairs):
    groups = defaultdict(list)
    for week, d in pairs:
        groups[week].append(d)
    blocks = [(math.fsum(groups[w]), len(groups[w])) for w in sorted(groups)]
    rng = random.Random(2038)
    n = len(blocks)
    draws = []
    for _ in range(10000):
        sample = [blocks[rng.randrange(n)] for _ in range(n)]
        num, den = zip(*sample)
        draws.append(math.fsum(num) / sum(den))
    draws.sort()
    return draws[249], draws[9749]


def omitted(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r.delta)
    total = math.fsum(r.delta for r in rows)
    return {g: (total-math.fsum(x))/(len(rows)-len(x))
            for g, x in groups.items() if len(rows) > len(x)}


def points(values):
    return " ".join(f"{100*x:+.4f}" for x in values)


def report(rows, label, detail=False):
    chosen = [r for r in rows if r.past]
    other = [r for r in rows if not r.past]
    if not chosen:
        print(label, "no matches", len(other), "unmatched")
        return None
    hit = sum(r.y for r in chosen)
    effect = fmean(r.delta for r in chosen)
    low, high = interval([(r.week, r.delta) for r in chosen])
    weeks = {r.week for r in chosen}
    dates = {r.day for r in chosen}
    print(label, f"continued={hit}/{len(chosen)} controls={sum(len(r.past) for r in chosen)}",
          f"expected={hit-effect*len(chosen):.5f} D,95%(pp)={points([effect,low,high])}",
          f"dates={len(dates)} weeks={len(weeks)}")
    if detail:
        print("files,starts,file-sector", len({r.name for r in chosen}),
              len({(r.season, r.a.row) for r in chosen}), len({(r.season, r.b.row) for r in chosen}))
        uses = {(r.season, r.b.row, j) for r in chosen for j, _ in r.past}
        daily = Counter(r.day for r in chosen)
        print("distinct file-sector-control bins", len(uses),
              "largest date, cases", *daily.most_common(1)[0])
        extra = sum(r.y for r in other)
        upper = (effect*len(chosen) + extra) / len(rows)
        print(f"unmatched continued={extra}/{len(other)}",
              "all eligible bounds (pp)", points([upper-len(other)/len(rows), upper]))
        for unit in ("day", "week"):
            ds = omitted(chosen, lambda r: getattr(r, unit))
            if ds:
                weakest, strongest = min(ds, key=ds.get), max(ds, key=ds.get)
                print("omit", unit, weakest, strongest, points([ds[weakest], ds[strongest]]))
    return effect, low, high, len(weeks)


def placebo(rows):
    items = [(r, r.placebo()) for r in rows]
    items = [(r, p) for r, p in items if p is not None]
    if not items:
        print("no placebo comparisons")
        return
    paired = [(r.week, r.delta-p) for r, p in items]
    print("placebo subset", len(items), "real, placebo, difference, 95% (pp)",
          points([fmean(r.delta for r, _ in items), fmean(p for _, p in items),
                  fmean(d for _, d in paired), *interval(paired)]))


def save(rows, path):
    with path.open("x", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["season", "recording", "bout_line", "listener_line", "k", "history",
                      "continued", "matched", "control_hits", "control_bins"])
        for r in rows:
            out.writerow([r.season, r.name, r.a.row, r.b.row, r.k, r.b.active[r.k-3:r.k],
                          r.y, len(r.past), sum(y for _, y in r.past),
                          " ".join(str(j) for j, _ in r.past)])


def by_date(rows):
    matched = [r for r in rows if r.past]
    drops = omitted(matched, lambda r: r.day)
    print("date continued matched controls D(pp) D-without-day(pp)")
    for day in sorted(drops):
        subset = [r for r in matched if r.day == day]
        print(day, sum(r.y for r in subset), len(subset), sum(len(r.past) for r in subset),
              points([fmean(r.delta for r in subset), drops[day]]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--rows", type=Path, help="new local CSV with cases and source line numbers")
    p.add_argument("--dates", action="store_true")
    args = p.parse_args()
    verify(args.data)
    primary = [r for y in MAIN for r in read(args.data, y)]
    check = list(read(args.data, "2023"))
    recount(primary)
    rows, funnel = cases(primary)
    print("primary", dict(funnel))
    main_result = report(rows, "main", True)
    seasons = [report([r for r in rows if r.season == y], y, True) for y in MAIN]
    other, counts = cases(check)
    print("separate", dict(counts))
    separate = report(other, "2023", True)
    matched = [r for r in rows if r.past]
    verdict = "unresolved"
    if len(matched) < 50 or main_result[3] < 12 or not all(seasons):
        verdict = "insufficient support"
    elif main_result[1] > -.05:
        verdict = "retire the five-point prediction"
    elif (main_result[0] <= -.05 and main_result[2] < 0 and separate
          and max(s[0] for s in [*seasons, separate]) < 0
          and max(omitted(matched, lambda r: r.week).values()) < 0):
        verdict = "timing lead"
    print("decision:", verdict)
    for variant in ("far", "clearer", "longer", "future", "early"):
        subset, _ = cases(primary, variant)
        report(subset, variant)
    placebo(rows)
    # Descriptive only, inspected after the score. Print every history.
    print("history eligible matched continued expected")
    for key in ("011", "101", "110", "111"):
        eligible = [r for r in rows if r.b.active[r.k-3:r.k] == key]
        used = [r for r in eligible if r.past]
        print(key, len(eligible), len(used), sum(r.y for r in used),
              f"{math.fsum(r.y-r.delta for r in used):.5f}")
    if args.rows:
        save(rows + other, args.rows)
    if args.dates:
        by_date(rows)
        by_date(other)


if __name__ == "__main__":
    main()

"""T-69. Do two successive delays between coda starts match? Times in seconds."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, pairwise, product
from pathlib import Path
from statistics import mean, median

DEV = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
EXTRA = {19, 21, 26}
EPS = 1e-9


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    focal: bool
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]

    @property
    def gaps(self):
        return tuple(b - a for a, b in pairwise(self.clicks[:4]))


def load(root, may):
    checks = {}
    manifests = ("inputs.sha256", "equal-delay.sha256")
    lines = [line for m in manifests for line in Path(__file__).with_name(m).read_text().splitlines()]
    for line in lines:
        digest, name = line.split()
        checks[name] = digest

    def checked(name):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != checks[name]:
            raise ValueError(f"Wrong input: {name}")
        return path

    groups = defaultdict(list)
    if not may:
        with checked("S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
            for n, r in enumerate(csv.DictReader(f), 2):
                tag = r["REC"][:6]
                if tag[:5] in {d[:5] for d in DEV}:
                    gaps = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
                    clicks = tuple(accumulate(gaps, initial=float(r["TsTo"])))
                    groups[tag].append(Call(r["REC"], n, r["Whale"] == "1", clicks))
    else:
        import xlrd
        for file in sorted(k for k in checks if k.startswith(("S04/sw140", "S04/sw143a"))
                           and k.endswith(".xls")):
            rec = Path(file).stem
            sheet = xlrd.open_workbook(str(checked(file))).sheet_by_index(0)
            missing = 0
            for i in range(1, sheet.nrows):
                r = sheet.row_values(i)
                if r[1] not in (0, 1):
                    missing += 1
                    continue
                clicks = tuple(r[4:4 + int(r[0])])
                groups[rec].append(Call(rec, i + 1, bool(r[1]), clicks))
            if missing:
                print(rec, "unassigned", missing)
                if groups[rec]:
                    raise ValueError("Partially labelled recording")
    return groups


def similar(a, b, n):
    return (min(len(a.clicks), len(b.clicks)) > n and
            all(x > 0 and y > 0 and abs(x-y) <= .002 + EPS
                for x, y in zip(a.gaps[:n], b.gaps[:n])))


def unique(pairs):
    degree = Counter(c for pair in pairs for c in pair)
    return [(a, b) for a, b in pairs if degree[a] == degree[b] == 1]


def audit(groups, details):
    """Retrospective only. Never use another clock to forecast a return."""
    partners = defaultdict(dict)
    short = defaultdict(dict)
    intact = defaultdict(dict)
    for left, right in combinations(sorted(groups), 2):
        if left[:5] != right[:5] or left[:6] == right[:6]:
            continue
        bins = defaultdict(list)
        for a, b in product(groups[left], groups[right]):
            if similar(a, b, 3):
                bins[round(b.t - a.t)].append((a, b))
        if not bins:
            continue
        best = max(map(len, bins.values()))
        modes = [s for s in bins if len(bins[s]) == best]
        if best < 3 or len(modes) != 1:
            continue
        pairs = unique(bins[modes[0]])
        roles = Counter()
        for a, b in pairs:
            partners[a][right] = b
            partners[b][left] = a
            roles[f"{int(a.focal)}{int(b.focal)}"] += 1
            if details:
                print("LINK", left, a.row, right, b.row, int(a.focal), int(b.focal))
        print("ALIGN", left, right, modes[0], best, dict(roles))
        if not pairs:
            continue
        # Post-development diagnostic for three-click histories.
        offset = median(b.t - a.t for a, b in pairs)
        pool = [(a, b) for a, b in product(groups[left], groups[right]) if similar(a, b, 2)]

        def near(shift):
            return unique([(a, b) for a, b in pool if abs(b.t-a.t-offset-shift) <= .02+EPS])

        decoys = sum(len(near(k)) for k in range(-10, 11) if k)
        print("SHORT", left, right, len(near(0)), "20 decoys", decoys)
        for a, b in near(0):
            short[a][right], short[b][left] = b, a
            if (len(a.clicks) == len(b.clicks) and
                    all(abs((x-y)-(u-v)) <= .002+EPS
                        for (y, x), (v, u) in zip(pairwise(a.clicks), pairwise(b.clicks)))):
                intact[a][right], intact[b][left] = b, a
    return partners, short, intact


@dataclass
class Case:
    calls: tuple  # two previous B starts, incoming A and next B
    clock: float
    lag: float
    actual: float
    shifted: float = 0

    def errors(self):
        guesses = (self.clock, self.lag, self.shifted, .75*self.clock + .25*self.lag,
                   .75*self.clock + .25*2)
        return tuple(1000 * abs(x - self.actual) for x in guesses)

    def quiet(self):
        _, b, a, _ = self.calls
        return b.clicks[-1] <= a.t + .15 + EPS and self.actual > .5 + EPS


def trials(rows, counts):
    rows = sorted(rows, key=lambda c: (c.t, c.row))
    bs = [c for c in rows if c.focal]
    runs = []
    for i, a in enumerate(rows):
        if a.focal:
            continue
        counts["incoming"] += 1
        prior = [b for b in bs if b.t < a.t]
        if len(prior) < 2:
            counts["history"] += 1
            continue
        old, b = prior[-2:]
        p, lag, issue = b.t - old.t, a.t - b.t, a.t + .15
        if not rows[i-1].focal:
            counts["later_A"] += 1
        elif not 1-EPS <= p <= 10+EPS:
            counts["period"] += 1
        elif not .25-EPS <= lag <= 6+EPS or p-lag < .25-EPS:
            counts["phase"] += 1
        elif any(a.t-.05-EPS <= t <= issue+EPS for c in bs for t in c.clicks):
            counts["B_active"] += 1
        elif any(c != d and abs(c.t-d.t) <= .002+EPS for c in (old, b, a) for d in rows):
            counts["tie"] += 1
        elif (lag <= 1+EPS and similar(a, b, 2)
              and max(a.clicks[2], b.clicks[2]) <= issue+EPS):
            counts["echo"] += 1
        else:
            future = next((c for c in bs if c.t > issue+EPS), None)
            if future is None or future.t - a.t > 8+EPS:
                counts["unknown"] += 1
                continue
            if not runs or a.t - runs[-1][-1].calls[2].t > 60+EPS:
                runs.append([])
            runs[-1].append(Case((old, b, a, future), min(p-lag, 8), lag, future.t-a.t))
    counts["runs"] += len(runs)
    for run in runs:
        for i, case in enumerate(run):
            case.shifted = run[i-1].lag
            yield case


def corroborated(case, partners, full=False):
    calls = case.calls if full else case.calls[2:]
    return set.intersection(*[{k for k, d in partners[c].items() if d.focal != c.focal}
                               for c in calls])


def disputed(case, partners):
    return any(c.focal and any(d.focal for d in partners[c].values()) for c in case.calls)


def summary(label, cases, show_days=False):
    if not cases:
        print(label, "no forecasts")
        return []
    by_day = defaultdict(list)
    for c in cases:
        by_day[c.calls[2].rec[:5]].append(c.errors())
    daily = []
    for day, errors in by_day.items():
        vals = tuple(map(mean, zip(*errors)))
        daily.append(vals)
        if show_days:
            print(day, len(errors), *(f"{v:.3f}" for v in vals))
    scores = tuple(map(mean, zip(*daily)))
    gains = [v[0]-v[1] for v in daily]
    print(label, len(cases), *(f"{x:.3f}" for x in scores), f"gain {mean(gains):+.3f}")
    return gains


def report(groups, keys, links, details):
    partners, short, intact = links
    recordings = defaultdict(list)
    for key in keys:
        for c in groups[key]:
            recordings[c.rec].append(c)
    counts = Counter()
    cases = [e for rec in sorted(recordings) for e in trials(recordings[rec], counts)]
    print("recordings", len(recordings), "starts", sum(map(len, recordings.values())), dict(counts))
    assert len({e.calls[1] for e in cases}) == len(cases)
    assert len({e.calls[-1] for e in cases}) == len(cases)
    print("day n clock equal shifted quarter generic (MAE ms)")
    gains = summary("All", cases, True)
    if not gains:
        return
    scores = [e.errors() for e in cases]
    print("Equal wins/losses", sum(s[1] < s[0]-EPS for s in scores),
          sum(s[1] > s[0]+EPS for s in scores),
          "labels moved", sum(abs(c.shifted-c.lag) > EPS for c in cases))
    if len(gains) > 1:
        flips = [sum(s*g for s, g in zip(signs, gains))
                 for signs in product((-1, 1), repeat=len(gains))]
        print("Whole-date flips as favorable", sum(x >= sum(gains)-EPS for x in flips), len(flips))
        print("Drop each date", *(f"{(sum(gains)-x)/(len(gains)-1):+.3f}" for x in gains))
    summary("Quiet", [c for c in cases if c.quiet()])
    summary("No double credits", [c for c in cases if not disputed(c, partners)])
    summary("Both starts", [c for c in cases if corroborated(c, partners)])
    summary("All four", [c for c in cases if corroborated(c, partners, True)])
    summary("Short four", [c for c in cases if corroborated(c, short, True)])
    summary("Intact four", [c for c in cases if corroborated(c, intact, True)])
    summary("No additional A", [c for c in cases if not any(
        not d.focal and c.calls[2].t < d.t < c.calls[3].t for d in recordings[c.calls[2].rec])])
    for tag in sorted({k[:6] for k in keys}):
        subset = [c for c in cases if c.calls[2].rec.startswith(tag)]
        if subset:
            top = Counter(c.calls[2].rec for c in subset).most_common(1)[0][0]
            summary(f"{tag} without {top}", [c for c in subset if c.calls[2].rec != top])
    if details:
        print("CASE rec old B0 A B1 clock equal actual shifted err_clock err_equal quiet double pair full")
        for c in cases:
            for key in sorted(corroborated(c, short, True)):
                print("FOUR", c.calls[2].rec, *(x.row for x in c.calls), key,
                      *(short[x][key].row for x in c.calls))
            print("CASE", c.calls[2].rec, *(x.row for x in c.calls),
                  *(f"{x:.6f}" for x in (1000*c.clock, 1000*c.lag, 1000*c.actual,
                                         1000*c.shifted, *c.errors()[:2])),
                  int(c.quiet()), int(disputed(c, partners)), int(bool(corroborated(c, partners))),
                  int(bool(corroborated(c, partners, True))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--may", action="store_true")
    parser.add_argument("--events", action="store_true")
    args = parser.parse_args()
    data = load(args.root, args.may)
    links = audit(data, args.events)
    if args.may:
        primary = [k for k in data if k.startswith(("sw140b", "sw143a"))
                   and int(k.split("_")[-1]) not in EXTRA]
        report(data, primary, links, args.events)
        print("Separate audit only, one view at a time")
        for tag in ("sw140a", "sw140b"):
            extra = [k for k in data if k.startswith(tag)
                     and (tag == "sw140a" or int(k.split("_")[-1]) in EXTRA)]
            report(data, extra, links, args.events)
    else:
        report(data, DEV, links, args.events)

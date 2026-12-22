"""T-440. Predict the size of a click rate recovery on another tag."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import cache
from itertools import permutations, product
from pathlib import Path
from statistics import mean, pstdev

SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def seconds(clock):
    h, m, s = map(int, clock.split(":"))
    return 3600*h + 60*m + s


# Recording origins in UTC seconds from #119. Joint windows from #236.
START = {"sw05_199a": seconds("11:05:47"), "sw05_199b": seconds("12:43:15"),
         "sw05_199c": seconds("14:57:12"), "sw17_182a": seconds("16:55:53"),
         "sw17_182b": seconds("17:17:16"), "sw17_186a": seconds("17:03:51"),
         "sw17_186b": seconds("23:08:58")}
assert list(START.values()) == [47147-7200, 52995-7200, 61032-7200, 61235-282,
                                62236, 61431, 83333+5]
WINDOW = {"199": (53832, 94395), "182": (62236, 108052), "186": (83333, 128792)}


def recovery(rates):
    best = 0
    for i in range(1, len(rates)-1):
        peak = min(max(rates[:i]), max(rates[i+1:]))
        best = max(best, peak - rates[i])
    return best


@cache
def unordered(rates):
    return mean(recovery((rates[0], *p, rates[-1]))
                for p in permutations(rates[1:-1]))


@dataclass(frozen=True)
class Mark:
    key: str
    tag: str
    start: int
    end: int
    prior: tuple
    fine: bool
    rates: tuple
    offset: int

    def features(self, age, size):
        return (size, self.end-self.start, *self.prior, age)


def number(s):
    return math.nan if s in ("", "NA") else float(s)


def read(path, day):
    bins = defaultdict(dict)
    marks = []
    with zipfile.ZipFile(path) as archive:
        def rows(table):
            with archive.open(f"IsojunnoMiller_2018_{table}.csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f, newline="")):
                    tag = r["ind"]
                    if tag in START and tag[5:8] == day:
                        t = START[tag]*1000 + round(1000*float(r["sfromtot"]))
                        yield r, tag, t, round(1000*float(r["duration"]))

        for r, tag, t, width in rows("ltab"):
            if width == 500:
                if t in bins[tag]:
                    raise ValueError(f"Duplicate bin on {tag} at {t}")
                bins[tag][t] = number(r["clickrate"])
        times = {tag: sorted(seq) for tag, seq in bins.items()}
        for r, tag, t, width in rows("btab"):
            seq = times[tag]
            i = bisect_left(seq, t)
            u = seq[i] if i < len(seq) else t+500
            rates = ()
            if u-t < 500 and u+4000 <= t+width:
                vals = tuple(bins[tag].get(u+j*500, math.nan) for j in range(8))
                if all(math.isfinite(x) and x >= 0 for x in vals):
                    rates = vals
            prior = tuple(number(r[k]) for k in ("rMax", "depth_mean", "vspeed_mean", "odba_rms"))
            marks.append(Mark(r[""], tag, t, t+width, prior, r["filtBool1"] == "TRUE",
                              rates, u-t))
    return sorted(marks, key=lambda m: (m.start, m.key))


@dataclass(frozen=True)
class Case:
    b: Mark
    p: Mark
    a: Mark
    x: tuple
    excess: float
    y: float


def select(marks, day, shift=0, details=False):
    lo, hi = (s*1000 for s in WINDOW[day])
    last, cases, counts = {}, [], Counter()
    for b in marks:
        t = b.start
        p = last.get(b.tag)
        last[b.tag] = b
        donors = sorted((a for a in marks if a.tag != b.tag
                         and 30000 <= t-a.end-shift <= 600000),
                        key=lambda m: -m.end)
        a = donors[0] if donors else None
        if not lo <= t < hi:
            why = "outside"
        elif not p or not 0 < t-p.end <= 600000:
            why = "history"
        elif not a:
            why = "no_A"
        elif len(donors) > 1 and a.end == donors[1].end:
            why = "tie"
        elif min(p.start, a.start+shift) < lo:
            why = "boundary"
        elif not all(map(math.isfinite, p.prior+a.prior)):
            why = "measures"
        elif not p.rates:
            why = "P_bins"
        elif not a.rates:
            why = "A_bins"
        elif not b.rates or t+b.offset+4000 > hi:
            why = "followup"
        else:
            avg = unordered(a.rates)
            x = (p.features(t-p.end, recovery(p.rates))
                 + a.features(t-a.end-shift, avg)
                 + (abs(p.prior[1]-a.prior[1]),))
            cases.append(Case(b, p, a, x, recovery(a.rates)-avg, recovery(b.rates)))
            why = "scored"
        counts[why] += 1
        if details and why != "scored":
            print("skip", b.key, why)
    print("counts", day, shift, len(marks), dict(counts))
    return cases


@dataclass(frozen=True)
class Forecast:
    case: Case
    own: float
    context: float


def predict(train, cases):
    scales = [pstdev(col) for col in zip(*(c.x for c in train))]
    result = []
    for c in cases:
        distances = []
        for d in train:
            if c.b.key == d.b.key:
                continue
            terms = [((a-b)/s)**2 if s else 0 for a, b, s in zip(c.x, d.x, scales)]
            distances.append((sum(terms[:7]), sum(terms), d.b.key, d.y))
        def estimate(i):
            nearest = sorted(distances, key=lambda row: (row[i], row[2]))[:20]
            assert len(nearest) == 20
            return mean(row[3] for row in nearest)
        result.append(Forecast(c, estimate(0), estimate(1)))
    return result


def weights(rows):
    counts = Counter(r.case.b.tag for r in rows)
    return [1/(len(counts)*counts[r.case.b.tag]) for r in rows]


def report(label, rows, details=False):
    if not rows:
        print(label, "no cases")
        return
    losses = [0.]*4
    wins = Counter()
    if details:
        print("case B P A lead_ms offset_ms Y excess repeat history context update SE_context SE_update")
    for w, r in zip(weights(rows), rows):
        c = r.case
        estimates = (c.x[0], r.own, r.context, r.context+c.excess/4)
        errors = [(v-c.y)**2 for v in estimates]
        losses = [x+w*e for x, e in zip(losses, errors)]
        delta = errors[2]-errors[3]
        wins["tie" if abs(delta) < 1e-10 else "win" if delta > 0 else "loss"] += 1
        if details:
            print("case", c.b.key, c.p.key, c.a.key, c.b.start-c.a.end, c.b.offset,
                  c.y, c.excess, *estimates, *errors[2:])
    gain = losses[2]-losses[3]
    print(label, len(rows), "A", len({r.case.a.key for r in rows}),
          "repeat history context update gain", *(f"{v:.6f}" for v in (*losses, gain)), dict(wins))
    return gain


def rotations(rows, direct=False):
    by_tag = defaultdict(set)
    for r in rows:
        a = r.case.a
        value = recovery(a.rates) if direct else r.case.excess
        by_tag[a.tag].add((a.end, a.key, value))
    # Add each tag's contribution for every offset. Each A moves as one unit.
    parts = []
    for tag, values in sorted(by_tag.items()):
        group = sorted(values)
        indices = {k: i for i, (_, k, _) in enumerate(group)}
        gains = []
        for offset in range(len(group)):
            gain = 0
            for w, r in zip(weights(rows), rows):
                if r.case.a.tag == tag:
                    i = indices[r.case.a.key]
                    value = group[(i+offset) % len(group)][2]
                    step = (value-r.context if direct else value)/4
                    gain += w*step*(2*(r.case.y-r.context)-step)
            gains.append(gain)
        parts.append(gains)
    actual = sum(p[0] for p in parts)
    gains = [sum(v) for v in product(*parts)]
    print("rotations >= actual", sum(x >= actual-1e-10 for x in gains), len(gains),
          "range", min(gains), max(gains))


def checks(rows, marks):
    first = {}
    near = {m.key for m in marks for n in marks if n.tag != m.tag
            and abs(n.start-m.start) <= 1000 and abs(n.end-m.end) <= 1000}
    for r in rows:
        first.setdefault(r.case.a.key, r)
    print("near copies", sorted(near), "affected",
          sum(any(m.key in near for m in (r.case.b, r.case.p, r.case.a)) for r in rows))
    print("distinct Y, excess", len({r.case.y for r in rows}), len({r.case.excess for r in rows}),
          "positive Y", sum(r.case.y > 0 for r in rows))
    for tag in sorted({r.case.b.tag for r in rows}):
        report(tag, [r for r in rows if r.case.b.tag == tag])
    report("first", list(first.values()))
    report("P before A", [r for r in rows if r.case.p.end < r.case.a.start])
    report("fine P A", [r for r in rows if r.case.p.fine and r.case.a.fine])
    report("B aligned", [r for r in rows if r.case.b.offset == 0])
    drops = []
    for key in first:
        rest = [r for r in rows if r.case.a.key != key]
        if rest:
            drops.append(sum(w*r.case.excess/4*(2*(r.case.y-r.context)-r.case.excess/4)
                             for w, r in zip(weights(rest), rest)))
    if drops:
        print("drop one A", min(drops), max(drops))


# Run bounds in seconds after midnight from #119, including the next day.
RUNS = {"182": [(80280, 82681), (89640, 92041), (98880, 101299), (106740, 109141)],
        "186": [(101520, 103921), (117120, 119521), (124380, 126799), (131820, 134221)]}


def clear(c, day):
    return not any(min(c.p.start, c.a.start) <= end*1000
                   and c.b.start+c.b.offset+4000 >= start*1000
                   for start, end in RUNS[day])


def bound(rows, verbose=True):
    # First remove the best constant error correction for each recipient.
    groups = defaultdict(list)
    floor = negative = 0
    for w, r in zip(weights(rows), rows):
        c = r.case
        value = r.context+c.excess/4
        negative += value < 0
        floor += w*(c.y-max(0, value))**2
        groups[c.b.tag].append((c.y-r.context, c.excess, recovery(c.a.rates)))
    if verbose:
        print("negative", negative, "floor error", floor)
    centered = []
    for group in groups.values():
        means = list(map(mean, zip(*group)))
        for row in group:
            y, excess, raw = (x-m for x, m in zip(row, means))
            centered.append((1/(len(groups)*len(group)), y, excess, raw))
    loss = sum(w*y*y for w, y, _, _ in centered)
    if verbose:
        print("best constants", loss)
    savings = []
    for i, name in enumerate(("excess", "raw")):
        xy = sum(w*y*x[i] for w, y, *x in centered)
        xx = sum(w*x[i]**2 for w, y, *x in centered)
        slope = max(0, xy/xx) if xx else 0
        savings.append(slope*xy)
        if verbose:
            print(name, "best slope", slope, "saving", slope*xy, "error", loss-slope*xy)
    return savings


def shorter(cases):
    result = []
    for c in cases:
        b, p, a = (replace(m, rates=m.rates[:7]) for m in (c.b, c.p, c.a))
        x = list(c.x)
        x[0], x[7] = recovery(p.rates), unordered(a.rates)
        result.append(Case(b, p, a, tuple(x), recovery(a.rates)-x[7], recovery(b.rates)))
    return result


def direct_errors(rows):
    direct = zero = 0
    for w, r in zip(weights(rows), rows):
        error = .75*r.context-r.case.y
        direct += w*(error+recovery(r.case.a.rates)/4)**2
        zero += w*error**2
    return direct, zero


def direct_check(rows):
    direct, zero = direct_errors(rows)
    print("toward A", direct, "toward zero", zero)
    rotations(rows, direct=True)


def direct_gain(rows):
    context = sum(w*(r.context-r.case.y)**2 for w, r in zip(weights(rows), rows))
    return context-direct_errors(rows)[0]


def influence(rows):
    for role in ("a", "b"):
        keys = [getattr(r.case, role).key for r in rows]
        gains = [(direct_gain([r for r, k in zip(rows, keys) if k != key]), key)
                 for key in sorted(set(keys))]
        print("direct drop", role, min(gains), max(gains))
    fine = [r for r in rows if r.case.p.fine and r.case.a.fine]
    positive = [r for r in rows if min(r.case.p.rates+r.case.a.rates+r.case.b.rates) > 0]
    print("fine toward A", direct_errors(fine)[0])
    report("no zero", positive)
    print("no zero toward A", direct_errors(positive)[0])


def read_positions(path):
    """Match S299R buzz starts on the same millisecond clock as S101B."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"):
        raise ValueError("Expected S299R Supplement_data.csv at e454459")
    positions = defaultdict(set)
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["ind"]
            if tag not in START or not tag.startswith("sw17") or r["label"] != "BUZZ":
                continue
            t = START[tag]*1000 + round(float(r["sfromtot"])*1000)
            point = tuple(math.radians(number(r[k])) for k in ("Lat_whale", "Lon_whale"))
            if all(map(math.isfinite, point)):
                positions[tag, t].add(point)
    return positions


def arrival_check(rows, positions, day):
    """Rescore fixed forecasts. Never use modeled positions to predict."""
    def point(mark):
        matches = positions[mark.tag, mark.start]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous S299R position for {mark.key}")
        return next(iter(matches))

    distances = []
    for r in rows:
        lat1, lon1 = point(r.case.a)
        lat2, lon2 = point(r.case.b)
        h = (math.sin((lat1-lat2)/2)**2
             + math.cos(lat1)*math.cos(lat2)*math.sin((lon1-lon2)/2)**2)
        distances.append(2*6371*math.asin(math.sqrt(h)))
    offsets = [r.case.b.offset for r in rows]
    print(day, "matched pairs", len(distances), "B eighth bin ends ms",
          4000+min(offsets), 4000+max(offsets))
    for endpoint in ("eighth", "whole"):
        for speed in (1.40, 1.50, 1.55):
            keep = []
            for r, km in zip(rows, distances):
                a, b = r.case.a, r.case.b
                end = a.start+a.offset+4000 if endpoint == "eighth" else a.end
                lead = (b.start-end)/1000
                if lead >= km/speed:
                    keep.append(r)
                elif speed == 1.50:
                    print("omit", endpoint, a.key, b.key, "lead and travel s",
                          f"{lead:.3f}", f"{km/speed:.3f}")
            print(day, endpoint, speed, "omitted", len(rows)-len(keep))
            if speed == 1.50:
                report("arrival sensitivity", keep)
                print("toward A", direct_errors(keep)[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--s299r", type=Path, help="Optional S299R CSV for the timing check")
    args = parser.parse_args()
    if args.s299r and not args.test:
        parser.error("--s299r requires --test")
    positions = read_positions(args.s299r) if args.s299r else None
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA:
        parser.error("Expected S101B Data Sheet 1")
    for day in WINDOW:
        if day != "199" and not args.test:
            break
        marks = read(args.archive, day)
        cases = select(marks, day, details=args.details)
        if day == "199":
            train = cases
        rows = predict(train, cases)
        report(day, rows, args.details)
        checks(rows, marks)
        bound(rows)
        if day != "199":
            if positions is not None:
                arrival_check(rows, positions, day)
            rotations(rows)
            drops = [bound([r for r in rows if r.case.a.key != k], False)
                     for k in sorted({r.case.a.key for r in rows})]
            for name, vals in zip(("excess", "raw"), zip(*drops)):
                print("drop A", name, "best saving", min(vals), max(vals))
            direct_check(rows)
            influence(rows)
            seven = predict(shorter(train), shorter(cases))
            report("seven", seven)
            rotations(seven)
            direct_check(seven)
            report("outside runs", [r for r in rows if clear(r.case, day)])
            for shift in (-10000, 10000):
                report(shift, predict(train, select(marks, day, shift)))


if __name__ == "__main__":
    main()

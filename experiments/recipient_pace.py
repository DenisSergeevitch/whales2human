"""T02: forecast the wearer's next annotated opening at another role's fifth click."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random

import numpy as np
from scipy.io import loadmat


# Development dates only. The middle view of 078 is used for attribution only.
TAGS = {
    "2014-04-16": ("106a", "106b"), "2014-04-24": ("114b",),
    "2014-04-29": ("119a", "119b"), "2015-03-02": ("061b",),
    "2015-03-19": ("078a", "078b", "078c"), "2015-03-26": ("085a",),
    "2015-03-31": ("090a", "090b"),
}
SPENT = {
    "2015-04-01": ("091a", "091b"), "2015-04-07": ("097a",),
    "2015-04-10": ("100a", "100b"), "2016-04-24": ("115b",),
    "2016-05-12": ("133a", "133b"), "2016-05-13": ("134a",),
}
EXTRA = {"2016-04-12": ("103a",)}
DIALOGUES = "S01/sperm-whale-dialogues.csv"
RETAGGED = "S14/dswp-2014-2016-retagged-maor-2025.csv"
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
SECOND = 10_000_000  # integer ticks at the precision of the CSV
TOL = SECOND // 500
WINDOW = 16 * SECOND


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    times: tuple

    @property
    def start(self):
        return self.times[0]

    @property
    def span(self):
        return (self.times[4] - self.start) / (SECOND / 1000)


def alike(a, b):
    return all(abs((a.times[i] - a.times[i-1]) - (b.times[i] - b.times[i-1])) <= TOL
               for i in range(1, 5))


def views(tags):
    # 114a has a single annotation and is not one of the W02 sensor files.
    return tags + ("114a",) if "114b" in tags else tags


def read_inputs(root, cohort=TAGS, source=DIALOGUES, audit=False):
    inventories = ["inputs.sha256"]
    if audit:
        inventories.append("recipient-pace.sha256")
    hashes = {}
    for name in inventories:
        for line in Path(__file__).with_name(name).read_text().splitlines():
            h, p = line.split()
            hashes[p] = h

    def checked(name):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected SHA-256: {name}")
        return path

    calls = defaultdict(list)
    included = {tag for tags in cohort.values() for tag in views(tags)}
    with checked(source).open(newline="", encoding="utf-8-sig") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag not in included:
                continue
            if source == RETAGGED and float(r["Focal"]) != (int(r["Whale"]) == 1):
                raise ValueError(f"Inconsistent focal label at row {row}")
            start = round(float(r["TsTo"]) * SECOND)
            gaps = [round(float(r[f"ICI{k}"]) * SECOND) for k in range(1, int(r["nClicks"]))]
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Invalid click order at row {row}")
            times = tuple(accumulate(gaps, initial=start))
            calls[tag].append(Call(row, r["REC"], int(r["Whale"]), times))

    sensors, disputed = {}, set()
    for day, tags in cohort.items():
        for tag in views(tags):
            for a in calls[tag]:
                if a.role == 1 and len(a.times) >= 5 and any(
                    b.role == 1 and len(b.times) >= 5 and alike(a, b)
                    for other in views(tags) if other != tag for b in calls[other]
                ):
                    disputed.add(a.row)
        for tag in (tags if audit else dict.fromkeys((tags[0], tags[-1]))):
            rate = 12.5 if tag in ("133b", "134a") else 10
            suffix = "13" if rate == 12.5 else "10"
            path = checked(f"S06/sw{day[2:4]}_{tag}prh{suffix}.mat")
            data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
            if data["fs"] != rate:
                raise ValueError(f"Unexpected sensor rate: {tag}")
            trace = np.column_stack((data["p"], data["pitch"])).astype(float)
            trace[0, 0] = trace[1, 0]
            if tag in RELEASE:
                trace = trace[:10 * (RELEASE[tag] - 30)]
            sensors[tag] = (trace, int(2 * rate))
    return calls, sensors, disputed


def movement(sensor, onset):
    trace, twice_rate = sensor
    width = twice_rate // 4
    ends = [(onset - lag * SECOND) * twice_rate // (2 * SECOND) for lag in (1, 6)]
    if ends[1] < width - 1 or ends[0] >= len(trace):
        return None
    samples = np.array([trace[j+1-width:j+1] for j in ends])
    if np.isfinite(samples).all():
        now, before = np.median(samples, axis=1)
        return [*now, *(now - before)]


@dataclass
class Trial:
    date: str
    previous: Call
    cue: Call
    target: Call
    history: list
    interleaved: bool
    intervening: bool


def competing(calls):
    collisions = {}
    marks = sorted((t, c.row) for c in calls for t in c.times)
    for i, (t, row) in enumerate(marks):
        for j in range(i + 1, len(marks)):
            u, other = marks[j]
            if u - t > TOL:
                break
            if row != other:
                collisions.setdefault((t, row), u)
                collisions.setdefault((u, other), t)
    return collisions


def select(day, tag, calls, sensors, disputed, motion_offset=0):
    """Issue at most once per wearer start, before checking follow-up."""
    by_rec, collisions = defaultdict(list), competing(calls[tag])

    def clean(c, until):
        return (c.row not in disputed and len(c.times) >= 5 and c.times[4] <= until
                and all(collisions.get((t, c.row), until + 1) > until for t in c.times[:5]))

    for c in sorted(calls[tag], key=lambda c: (c.start, c.row)):
        by_rec[c.rec].append(c)
    trials, log, used = [], {}, set()
    for group in by_rec.values():
        wearer = [c for c in group if c.role == 1]
        cues = [c for c in group if c.role != 1]
        for c in cues:
            if len(c.times) < 5:
                log[c.row] = "short-cue"
        for cue in sorted((c for c in cues if len(c.times) >= 5), key=lambda c: c.times[4]):
            t, cut = cue.start, cue.times[4]
            recent = [c for c in wearer if t - WINDOW <= c.start < t]
            if not clean(cue, cut):
                log[cue.row] = "competing-cue"
            elif any(t <= u <= cut for c in wearer for u in c.times):
                log[cue.row] = "wearer-active"
            elif not recent or len(recent[-1].times) < 5 or recent[-1].times[4] >= t:
                log[cue.row] = "no-history"
            elif not clean(recent[-1], t - 1) or alike(recent[-1], cue):
                log[cue.row] = "ambiguous-history"
            elif (motion := movement(sensors[tag], t - motion_offset)) is None:
                log[cue.row] = "no-motion"
            elif recent[-1].row in used:
                log[cue.row] = "repeat"
            else:
                prev = recent[-1]
                used.add(prev.row)
                others = [c for c in cues if t - WINDOW <= c.start < t]
                trend = len(recent) >= 2 and clean(recent[-2], t - 1)
                other = bool(others) and clean(others[-1], t - 1)
                x = [prev.span, prev.span - recent[-2].span if trend else 0, int(trend),
                     (t - prev.start) / SECOND, len(recent), len(others),
                     others[-1].span if other else 0, int(other), *motion]
                interleaved = any(t <= u <= cut for c in cues if c != cue for u in c.times)
                # Only here inspect the next start. Never replace a short or disputed target.
                target = next((c for c in wearer if cut < c.start <= cut + WINDOW), None)
                if target is None:
                    log[cue.row] = "missing"
                elif len(target.times) < 5:
                    log[cue.row] = "short-target"
                elif not clean(target, target.times[4] + TOL) or alike(target, cue):
                    log[cue.row] = "ambiguous-target"
                else:
                    log[cue.row] = "scored"
                    intervening = any(cut < c.start < target.start for c in cues)
                    trials.append(Trial(day, prev, cue, target, x, interleaved, intervening))
    assert len({r.target.row for r in trials}) == len(trials)
    return trials, log


def ridge(x, change, test):
    train = x[~test]
    sd = train.std(axis=0)
    z = np.divide(x - train.mean(axis=0), sd, where=sd > 1e-12, out=np.zeros_like(x))
    y = change[~test]
    b = np.linalg.solve(z[~test].T @ z[~test] + 10 * np.eye(x.shape[1]),
                        z[~test].T @ (y - y.mean()))
    return y.mean() + z[test] @ b, b[-1] / sd[-1] if sd[-1] > 1e-12 else 0


def forecast(x, change, dates):
    """Leave a date out; predict change from the previous wearer opening."""
    pred = np.empty_like(change)
    slopes = {}
    for day in sorted(set(dates)):
        test = dates == day
        pred[test], slopes[day] = ridge(x, change, test)
    return pred, slopes


def challenge(rows, x, change, dates, gain, history_mae):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.cue.rec, r.cue.role, r.cue.start // (60 * SECOND)].append(i)
    blocks = [sorted(g, key=lambda i: rows[i].cue.start) for g in groups.values() if len(g) > 1]
    rng = Random(20261220)
    shuffled = x.copy()
    null = []
    masks = [dates == d for d in sorted(set(dates))]
    for _ in range(999):
        for g in blocks:
            k = rng.randrange(len(g))
            shuffled[g, -1] = x[g[k:] + g[:k], -1]
        pred, _ = forecast(shuffled, change, dates)
        err = abs(pred - change)
        null.append(history_mae - np.mean([err[m].mean() for m in masks]))
    print(f"rotations: {sum(map(len, blocks))} movable in {len(blocks)} blocks, "
          f"mean gain {np.mean(null):.4f}, tail {1+sum(g >= gain-1e-9 for g in null)}/1000")


def blend_bound(x, change, dates):
    """Post hoc ceiling on MAE savings, allowing the blend to see the answers."""
    toward = x[:, -1] - x[:, 0]
    distinct = toward != 0
    cross = change[distinct] / toward[distinct]
    weights = np.r_[0, 1, cross[(cross > 0) & (cross < 1)]]
    errors = abs(change - weights[:, None] * toward)
    daily = np.array([errors[:, dates == d].mean(axis=1) for d in sorted(set(dates))])
    pooled = daily.mean(axis=0)
    print(f"  hindsight: copy MAE={pooled[1]:.4f}, best savings vs repeat "
          f"common={pooled[0]-pooled.min():.4f} by-date={pooled[0]-daily.min(axis=1).mean():.4f}")


def report(label, rows, base, pred, slopes, details, primary=False, fixed=False):
    dates = np.array([r.date for r in rows])
    days = sorted(set(dates))
    if not days:
        print(f"{label}: no scored turns")
        return
    x = np.array([[*r.history, r.cue.span] for r in rows])
    change = np.array([r.target.span - r.previous.span for r in rows])
    errors = abs(np.column_stack((change, base - change, pred - change)))
    per_day = np.array([errors[dates == day].mean(axis=0) for day in days])
    persistence, history, cue = per_day.mean(axis=0)
    gain = history - cue
    diff = errors[:, 1] - errors[:, 2]
    wins, losses = sum(diff > 1e-9), sum(diff < -1e-9)
    print(f"{label}: n={len(rows)} dates={len(days)} MAE repeat/history/cue "
          f"{persistence:.4f}/{history:.4f}/{cue:.4f} gain={gain:+.4f} "
          f"W/L/T={wins}/{losses}/{len(rows)-wins-losses} minSlope={min(slopes.values()):+.4f}")
    calls = {c for r in rows for c in (r.previous, r.cue, r.target)}
    print(f"  {len({c.rec for c in calls})} REC, {len(calls)} distinct rows, "
          f"{sum(len(c.times) for c in calls)} marked clicks; "
          f"{sum(r.intervening for r in rows)} with intervening starts; "
          f"repeat closer than cue on {sum(errors[:, 0] < errors[:, 2])}/{len(rows)}")
    if not fixed:
        blend_bound(x, change, dates)
    if details:
        print("date prev cue next lag_ms interleaved observed_ms history_ms cue_ms abs_history abs_cue"
              + (" repeat_ms abs_repeat" if fixed else ""))
        for i, r in enumerate(rows):
            lag = (r.target.start - r.cue.times[4]) / (SECOND / 1000)
            print(r.date, r.previous.row, r.cue.row, r.target.row, f"{lag:.4f}",
                  int(r.interleaved), f"{r.target.span:.4f}", f"{x[i, 0]+base[i]:.6f}",
                  f"{x[i, 0]+pred[i]:.6f}", f"{errors[i, 1]:.6f}", f"{errors[i, 2]:.6f}"
                  + (f" {x[i, 0]:.4f} {errors[i, 0]:.4f}" if fixed else ""))
    if primary or fixed:
        for day, (p, h, c) in zip(days, per_day):
            print(f"{day} n={sum(dates == day)} repeat={p:.4f} history={h:.4f} "
                  f"cue={c:.4f} gain={h-c:+.4f} slope={slopes[day]:+.4f}")
        if len(days) < 2:
            return
        gains = per_day[:, 1] - per_day[:, 2]
        flips = [np.mean(signs * gains) for signs in product((-1, 1), repeat=len(days))]
        print(f"date flips: {sum(v >= gain-1e-9 for v in flips)}/{len(flips)} at least as favorable")
        if fixed:
            for i, day in enumerate(days):
                p, h, c = np.delete(per_day, i, axis=0).mean(axis=0)
                print(f"omit {day}: MAE {p:.4f}/{h:.4f}/{c:.4f} gain={h-c:+.4f}")
            return
        challenge(rows, x, change, dates, gain, history)
        for day in days:
            score(f"omit {day}", [r for r in rows if r.date != day])


def score(label, rows, details=False, primary=False):
    dates = np.array([r.date for r in rows])
    if len(set(dates)) < 2:
        print(f"{label}: insufficient dates")
        return
    x = np.array([[*r.history, r.cue.span] for r in rows])
    change = np.array([r.target.span - r.previous.span for r in rows])
    base, _ = forecast(x[:, :-1], change, dates)
    pred, slopes = forecast(x, change, dates)
    report(label, rows, base, pred, slopes, details, primary)


def links(left, right, calls):
    """Align corresponding arrivals using gaps and offsets alone, before role checks."""
    bins = defaultdict(list)
    for a, b in product(calls[left], calls[right]):
        if min(len(a.times), len(b.times)) >= 5 and alike(a, b):
            bins[(a.start - b.start + SECOND // 2) // SECOND].append((a, b))
    sizes = Counter({k: len(v) for k, v in bins.items()})
    peaks = sizes.most_common(2)
    if not peaks or peaks[0][1] < 5 or (len(peaks) > 1 and peaks[0][1] == peaks[1][1]):
        print(left, right, "no anchor; matches", sum(sizes.values()))
        return {}
    offset, count = peaks[0]
    degree = Counter(c for pair in bins[offset] for c in pair)
    paired = {a: b for a, b in bins[offset] if degree[a] == degree[b] == 1}
    displaced = [sizes[offset + i] for i in range(-10, 11) if i]
    print(left, right, "matches", sum(sizes.values()), "bin", offset, "peak", count,
          "unique", len(paired), "displaced", *displaced)
    return paired


def margin(first, second, i):
    """Offset at the cue minus the interpolated offset at the flanks, in ticks."""
    p, c, t = (call.times[i] for call in first)
    a, b, d = (call.times[i] for call in second)
    return (c - b) - Fraction((p - a) * (t - c) + (t - d) * (c - p), t - p)


def audit_pairs(rows, cohort, calls, sensors, disputed, details):
    """Retrospective checks. No change to the forecast sample or inputs."""
    stages = ("linked", "other-wearer", "triple", "roles-order", "clean", "motion", "margin")
    passed = {stage: set() for stage in stages}
    collisions = {tag: competing(group) for tag, group in calls.items()}
    for day, tags in cohort.items():
        for left, right in combinations(views(tags), 2):
            match = links(left, right, calls)
            if left != tags[0]:
                continue  # show every pair, but score only the designated recorder
            for r in rows:
                if r.date != day or r.cue not in match:
                    continue
                p, c, t = r.previous, r.cue, r.target
                a, b, d = (match.get(call) for call in (p, c, t))
                if details:
                    print("link", day, left, p.row, c.row, t.row, right,
                          *(f"{v.row}:{v.role}" if v else "-" for v in (a, b, d)),
                          "disputed" if b.row in disputed else "unflagged")
                passed["linked"].add(c)
                if b.role != 1 or b.row in disputed:
                    continue
                passed["other-wearer"].add(c)
                if not a or not d:
                    continue
                passed["triple"].add(c)
                if not (a.role == d.role != 1 and a.start < b.start < d.start
                        and a.rec == b.rec == d.rec):
                    continue
                passed["roles-order"].add(c)
                if any((u, v.row) in collisions[tag] for tag, group in
                       ((left, (p, c, t)), (right, (a, b, d))) for v in group for u in v.times[:5]):
                    continue
                passed["clean"].add(c)
                if right not in sensors or (other := movement(sensors[right], b.start)) is None:
                    continue
                passed["motion"].add(c)
                margins = [margin((p, c, t), (a, b, d), i) for i in range(5)]
                print("timing", day, p.row, c.row, t.row, "vs", a.row, b.row, d.row,
                      f"margin_ms={float(1000*margins[0]/SECOND):.6f}",
                      "depth/pitch/change on each tag", *(f"{v:.6f}" for v in r.history[-4:] + other))
                # Positions 2–5 are a post hoc measurement diagnostic only.
                print("positions_ms", c.row, *(f"{float(1000*m/SECOND):.6f}" for m in margins),
                      "above_2ms", "".join("Y" if m > TOL else "N" for m in margins))
                if margins[0] > TOL:
                    passed["margin"].add(c)
    print("two tags:", len(rows), "turns;", *(f"{s}={len(v)}" for s, v in passed.items()))
    for day, tags in cohort.items():
        print(day, sum(r.date == day for r in rows), "turns;",
              *(sum(c.rec[2:6] == tags[0] for c in v) for v in passed.values()))
    return passed["margin"]


def collect(label, cohort, index, inputs, details, offsets=None):
    calls, sensors, disputed = inputs
    chosen = [c for tags in cohort.values() for c in calls[tags[index]]]
    print(f"{label}: {len(chosen)} calls, {sum(len(c.times) for c in chosen)} clicks, "
          f"{len({c.rec for c in chosen})} REC, {sum(c.role == 1 for c in chosen)} wearer")
    rows, log = [], {}
    for day, tags in cohort.items():
        offset = (offsets or {}).get(tags[index], 0)
        cases, decisions = select(day, tags[index], calls, sensors, disputed, offset)
        rows.extend(cases)
        log.update(decisions)
        print(day, tags[index], len(decisions), "other starts:", len(cases), "scored")
    print("dispositions:", sorted(Counter(log.values()).items()))
    if details:
        for row, decision in sorted(log.items()):
            print("cue", row, decision)
    return rows


def clock_check(root, inputs, details):
    """Match without using starts or roles, then check the offset reported in #79 and #295."""
    calls, sensors, _ = inputs
    table, _, _ = read_inputs(root, {"2016-05-12": ("133a",)}, RETAGGED, audit=True)
    original, retagged = calls["133a"], table["133a"]
    trace, rate2 = sensors["133a"]
    last = np.flatnonzero(trace[:, 0] > 20)[-1] * (2 * SECOND) // rate2
    print("133a/133b Hz", rate2 / 2, sensors["133b"][1] / 2, "last >20 m", last / SECOND)
    pairs = {}
    for c in original:
        candidates = [r for r in retagged if c.rec == r.rec and len(c.times) == len(r.times)
                      and all(abs((b-a) - (v-u)) <= SECOND // 1000
                              for a, b, u, v in zip(c.times, c.times[1:], r.times, r.times[1:]))]
        if len(candidates) != 1:
            raise ValueError(f"Ambiguous clock match: {c.row}")
        pairs[c] = candidates[0]
        if details:
            print("clock", c.rec, c.row, pairs[c].row, f"{c.start / SECOND:.4f}",
                  f"{pairs[c].start / SECOND:.4f}")
    offsets = {c.start - r.start for c, r in pairs.items()}
    if not (len(pairs) == len(set(pairs.values())) == len(retagged) == 52
            and offsets == {74_463_355_000}):
        raise ValueError("Check sw133a alignment")
    for label, rows in (("S01", original), ("S14", retagged)):
        elapsed = [c.start / SECOND - int(c.rec.split("_")[-1]) for c in rows]
        print(label, "starts after last >20 m", sum(c.start > last for c in rows),
              f"start minus REC suffix {min(elapsed):.4f} to {max(elapsed):.4f} s")
    print("sw133a: 52 unique matches; subtract 7446.3355 s for movement only")
    return {"133a": offsets.pop()}


def sample(root, label, cohort, source, details, s14_clock=False):
    inputs = read_inputs(root, cohort, source, audit=True)
    calls, sensors, disputed = inputs
    print(label, sum(map(len, calls.values())), "calls;", len(disputed), "disputed wearer rows")
    offsets = clock_check(root, inputs, details) if s14_clock else {}
    rows = collect("selected", cohort, 0, inputs, details, offsets)
    for r in rows:
        tag = r.cue.rec[2:6]
        if tag in offsets:
            original = movement(sensors[tag], r.cue.start)
            for name, motion in (("S01", original), ("S14", r.history[-4:])):
                print("motion", r.cue.row, name, *(f"{v:.8f}" for v in motion))
    paired = audit_pairs(rows, cohort, *inputs, details) if source == DIALOGUES else set()
    return rows, paired


def transfer(root, details, s14_clock=False):
    train, _ = sample(root, "development", TAGS, DIALOGUES, details)
    later, paired = sample(root, "spent", SPENT, DIALOGUES, details, s14_clock)
    extra, _ = sample(root, "S14", EXTRA, RETAGGED, details)
    if len(train) != 114:
        raise ValueError("Unexpected change to the training set")
    rows = train + later + extra
    test = np.arange(len(rows)) >= len(train)
    x = np.array([[*r.history, r.cue.span] for r in rows])
    change = np.array([r.target.span - r.previous.span for r in rows])
    base, _ = ridge(x[:, :-1], change, test)
    pred, slope = ridge(x, change, test)
    print(f"fixed cue slope={slope:+.6f}")
    for label, cases, part in (("spent", later, slice(len(later))),
                               ("S14", extra, slice(len(later), None))):
        report(label, cases, base[part], pred[part], {r.date: slope for r in cases},
               details, fixed=True)
    # Descriptive subset of the same predictions; no re-fitting or extra trials.
    keep = [i for i, r in enumerate(later) if r.cue in paired]
    if keep:
        subset = [later[i] for i in keep]
        report("paired within spent", subset, base[keep], pred[keep],
               {r.date: slope for r in subset}, False, fixed=True)


def main(root, details):
    inputs = read_inputs(root)
    calls, _, disputed = inputs
    print(f"development: {sum(map(len, calls.values()))} calls; {len(disputed)} disputed wearer rows")
    for label, index in [("primary", 0), ("alternate", -1)]:
        rows = collect(label, TAGS, index, inputs, details)
        score(label, rows, details, index == 0)
        if index == 0:
            score("lag >250 ms", [r for r in rows if r.target.start - r.cue.times[4] > SECOND // 4],
                  details)
            score("no interleaving", [r for r in rows if not r.interleaved], details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing S01/ and S06/")
    parser.add_argument("--details", action="store_true", help="show row decisions and errors")
    parser.add_argument("--transfer", action="store_true", help="audit pairs and test later dates; needs S14")
    parser.add_argument("--s14-clock", action="store_true", help="use S14 time for sw133a movement only")
    args = parser.parse_args()
    if args.s14_clock and not args.transfer:
        parser.error("--s14-clock requires --transfer")
    if args.transfer:
        transfer(args.root, args.details, args.s14_clock)
    else:
        main(args.root, args.details)

"""T-358. Test a historical EC1 vs EC2 score at an incoming fifth click."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations
from pathlib import Path
from statistics import median

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat
from scipy.spatial.distance import cdist

UNITS = tuple("ADFJNRTUVKP")
# T-37 views and suspected release seconds, before the 30 s buffer.
STOPS = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
         "078a": 35600, "085a": 34260, "090b": 32485, "103a": None}
TEST = "103a"
S = 1_000_000_000
MS = S // 1000
HERE = Path(__file__).parent


def checked(root, name):
    hashes = {path: sha for sha, path in
              (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())}
    hashes["vachon.xlsx"] = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
    hashes["S19A/sw103a.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    hashes["S06/sw16_103aprh10.mat"] = "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"
    with (root / name).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Check input {name}")
    return root / name


def catalogue(root, transfer):
    book = load_workbook(checked(root, "vachon.xlsx"), read_only=True, data_only=True)
    early, late, audit = [], [], []
    counts = Counter()
    for r in book["FULL"].iter_rows(min_row=2, max_col=18, values_only=True):
        counts["rows"] += 1
        year = r[6]
        if transfer and r[6:9] == (2016, 4, 12) and str(r[1]).startswith("sw103a"):
            audit.append((r[1], r[2], r[5], r[11], r[12], r[14:18]))
        if year and 2005 <= year <= 2012:
            unit, target = r[2], early
        elif year in (2019, 2020):
            unit, target = r[5], late
        else:
            continue
        if unit in UNITS:
            counts["named"] += 1
            if r[12] >= 5 and all(v and v > 0 for v in r[14:18]):
                target.append((unit, r[6:9], r[14:18]))
    book.close()
    print("S28V", dict(counts), "eligible", len(early), len(late))
    return early, late, audit


def similarities(ref, x):
    per_unit = defaultdict(list)
    for u, _, gaps in ref:
        per_unit[u].append(gaps)
    return {u: np.exp(-cdist(x, gaps, "sqeuclidean") / (2 * .025**2)).mean(axis=1)
            for u, gaps in per_unit.items()}


def dialect(sim, small="KP"):
    def score(member):
        return .001 + np.mean([v for u, v in sim.items() if (u in small) == member], axis=0)
    return np.log(score(False) / score(True))


def validate(early, late):
    for mode, sample in (("holdout", early), ("later", late)):
        means = {}
        for u in UNITS:
            cases = [(d, x) for v, d, x in sample if u == v]
            if not cases:
                continue
            days = {d for d, _ in cases}
            ref = ([(v, d, x) for v, d, x in early if v != u and d not in days]
                   if mode == "holdout" else early)
            sim = similarities(ref, [x for _, x in cases])
            z = dialect(sim)
            means[u] = z.mean()
            print(mode, u, "days", len(days), "n", len(z), "ref units", len(sim),
                  "mean", round(means[u], 5), "positive", sum(z > 0))
        print(mode, "unit means EC1 EC2",
              *(round(np.mean([m for u, m in means.items() if (u in "KP") == k]), 5)
                for k in (False, True)))


@dataclass
class Call:
    row: int
    rec: str
    own: bool
    clicks: tuple
    gaps: tuple  # opening only, ns
    unit: str
    count: int


def calls(root, retag, transfer):
    data = defaultdict(list)
    days = {t[:3] for t in STOPS if t != TEST}
    name = "S19A/sw103a.csv" if retag else "S01/sperm-whale-dialogues.csv"
    with checked(root, name).open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in days and not (transfer and tag == TEST):
                continue
            start = round(float(r["TsTo"]) * S)
            own = float(r["Focal"] if retag else r["Whale"]) == 1
            gaps = []
            count = int(float(r["nClicks"]))
            for j in range(1, count):
                v = float(r.get(f"ICI{j}") or 0)
                if not v > 0:
                    break
                gaps.append(round(v * S))
            marks = tuple(accumulate(gaps, initial=start))
            data[tag].append(Call(i, r["REC"], own, marks, tuple(gaps[:4]), r.get("Unit", ""), count))
    return data


def disputes(original):
    """#19. Retrospective quality flag only, using all views before tag selection."""
    by_day = defaultdict(list)
    for tag, series in original.items():
        for a in series:
            if a.own and a.count >= 4:
                by_day[tag[:3], a.count].append((tag, a.row, np.diff(a.clicks)))
    flags = set()
    pairs = 0
    for calls_on_day in by_day.values():
        for (t, i, g), (u, j, h) in combinations(calls_on_day, 2):
            if t != u and max(abs(g-h)) <= 2*MS:
                flags.update((i, j))
                pairs += 1
    print("double credits", pairs, "pairs", len(flags), "calls")
    return flags


def close(a, b, tol):
    return len(b.gaps) == 4 and all(abs(x-y) <= tol for x, y in zip(a.gaps, b.gaps))


def screen(a, series, labels, end):
    """Only arrived click times. Labels supplied retrospectively by annotators."""
    matches = [b for b in labels if abs(a.clicks[0]-b.clicks[0]) <= MS and close(a, b, MS)]
    if len(matches) != 1 or matches[0].own:
        return "credit"
    for b in series:
        if a is b or b.clicks[0] > end or b.clicks[-1] < a.clicks[0]-S:
            continue
        if any(abs(x-y) <= 2*MS for y in b.clicks if y <= end for x in a.clicks[:5]):
            return "collision"
        if close(a, b, 2*MS) and b.clicks[4] <= end and abs(b.clicks[0]-a.clicks[0]) <= S:
            return "copy"
    return None


def sensors(root, tag):
    year = "16" if tag == TEST else "14" if tag.startswith("1") else "15"
    mat = loadmat(checked(root, f"S06/sw{year}_{tag}prh10.mat"), squeeze_me=True,
                  variable_names=["fs", "p", "pitch"])
    if mat["fs"] != 10 or mat["p"].shape != mat["pitch"].shape:
        raise ValueError(tag)
    stop = (STOPS[tag]-30)*10 if STOPS[tag] else None
    return mat["p"][:stop], np.degrees(mat["pitch"][:stop])


def motion(depth, pitch, k):
    def d(i):
        return np.median(depth[i-4:i+1])

    def angle(i):
        return pitch[i-9:i+1].mean()

    now = d(k)
    changes = [now-d(k-j) for j in (20, 50, 100)]
    x = [now, *changes, *map(abs, changes), d(k-100)-d(k-200),
         angle(k), angle(k)-angle(k-50)]
    slowing = abs(changes[1]) < abs(d(k-50)-d(k-100))
    return x, abs(d(k+100)-now), slowing


@dataclass
class Case:
    tag: str
    call: Call
    x: list
    y: float
    slowing: bool
    isolated: bool
    before: tuple | None


def history(series, t, gaps):
    prior = [b.own for b in series if t-30*S <= b.clicks[0] < t]
    return [prior.count(True), prior.count(False), sum(gaps)/S, np.std(gaps)/np.mean(gaps)]


def sample(root, tag, series, labels, details, flags):
    depth, pitch = sensors(root, tag)
    disputed = [a.clicks[0] for a in series if a.row in flags] if tag != TEST else []

    def clear(t):
        return not any(t-30*S <= u < t for u in disputed)

    counts = Counter()
    keep, pending = [], []
    for a in series:
        if a.own:
            counts["wearer"] += 1
        elif len(a.gaps) < 4:
            counts["short"] += 1
        else:
            pending.append(a)
    ready = 0
    for a in sorted(pending, key=lambda a: (a.clicks[4], a.row)):
        start, end = a.clicks[0], a.clicks[4]
        k = end * 10 // S
        reason = screen(a, series, labels, end)
        if not reason:
            if (k < 204 or k >= len(depth) or not np.isfinite(depth[k-204:k+1]).all()
                    or not np.isfinite(pitch[k-59:k+1]).all()):
                reason = "history"
            elif k+100 >= len(depth) or not np.isfinite(depth[k+1:k+101]).all():
                reason = "followup"
            elif end < ready:
                reason = "pending"
            elif not clear(start):
                ready = end + 10*S  # keep the original slots, even when abstaining
                reason = "disputed"
            else:
                x, y, slowing = motion(depth, pitch, k)
                alone = not any(start <= t <= end for b in series if b is not a for t in b.clicks)
                h = (start*10-1)//S - 100  # placebo ends strictly before first arrival
                before = None
                if (h >= 204 and clear(h*S//10) and np.isfinite(depth[h-204:h+101]).all()
                        and np.isfinite(pitch[h-59:h+1]).all()):
                    z, past, _ = motion(depth, pitch, h)
                    before = (z + history(series, h*S//10, a.gaps), past)
                keep.append(Case(tag, a, x + history(series, start, a.gaps),
                                 y, slowing, alone, before))
                ready = end + 10*S
                reason = "used"
        counts[reason] += 1
        if details and reason != "used":
            print("omit", tag, a.row, reason)
    print(tag, "REC", len({a.rec for a in series}), "calls", len(series),
          "clicks", sum(len(a.clicks) for a in series), dict(counts))
    return keep


def fit(x, y, train, test):
    mu, sd = x[train].mean(axis=0), x[train].std(axis=0)
    z = np.divide(x-mu, sd, out=np.zeros_like(x), where=sd > 1e-12)
    w = z[train]
    mean = y[train].mean()
    beta = np.linalg.solve(w.T @ w + 5*np.eye(w.shape[1]), w.T @ (y[train]-mean))
    return np.maximum(0, mean + z[test] @ beta), beta[-1]


def evaluate(cases, cues, transfer, name, details=False, paired=None, groups=None):
    """One column per comparator. Keep the same eligible rows for all forecasts."""
    tags = np.array([c.tag for c in cases])
    x = np.array([c.x for c in cases])
    y = np.array([c.y for c in cases])
    dev = tags != TEST
    target = ~dev if transfer else dev
    if not target.any() or len(set(tags[dev])) < 2:
        print(name, "insufficient")
        return
    plus = np.column_stack((x, cues))
    base, extra = np.zeros(len(tags)), np.zeros(len(tags))
    days = np.unique(tags[target])
    gains = []
    for day in days:
        test = tags == day
        train = dev & ~test
        if groups is not None:
            train &= np.array([groups[t] != groups[day] for t in tags])
        base[test], _ = fit(x, y, train, test)
        extra[test], slope = fit(plus, y, train, test)
        gains.append(np.mean(abs(y[test]-base[test]) - abs(y[test]-extra[test])))
        if name == "actual":
            print(day, "n", test.sum(), "REC", len({c.call.rec for c in cases if c.tag == day}),
                  "positive", sum(cues[test] > 0), "negative", sum(cues[test] < 0),
                  "cue sd", round(cues[test].std(), 5), "slope", round(slope, 6),
                  "errors repeat/history/cue", *(round(abs(y[test]-p[test]).mean(), 6)
                                                for p in (x[:, 6], base, extra)),
                  "gain", round(gains[-1], 6))
    def daily(a):
        return np.mean([a[tags == day].mean() for day in days])

    errors = [abs(y-p) for p in (x[:, 6], base, extra)]
    gain = np.mean(gains)
    if name:
        print(name, "n", target.sum(), "days", len(days), "wins", sum((errors[2] < errors[1]) & target),
              "MAE", *(round(daily(err), 7) for err in errors), "gain", round(gain, 7))
    if name == "actual":
        print("development slope", round(fit(plus, y, dev, ~dev)[1], 7))
        saved = errors[1] - errors[2]
        # Hindsight only. Piecewise linear loss bends at residual crossings.
        step = extra - base
        print("increases", sum(target & (step > 0)), "ties", sum(target & (saved == 0)))
        moving = target & (step != 0)
        ratios = (y[moving]-base[moving])/step[moving]
        weights = np.zeros(len(y))
        for day in days:
            weights[tags == day] = 1 / ((tags == day).sum()*len(days))
        optimum = max((weights @ (errors[1] - abs(y-base-a*step)), a)
                      for a in [0, *ratios[ratios > 0]])
        print("best gain, multiplier", *np.round(optimum, 8))
        if paired is not None:
            for day in days:
                m = paired & (tags == day)
                if m.any():
                    print("paired", day, m.sum(), "MAE", round(errors[1][m].mean(), 6),
                          round(errors[2][m].mean(), 6))
        for flag in (True, False):
            mask = target & np.array([c.slowing == flag for c in cases])
            print("already slowing", flag, mask.sum(), "wins", sum(mask & (saved > 0)))
        if details:
            for i in np.flatnonzero(target):
                c = cases[i]
                print("case", c.tag, c.call.row, c.call.rec, int(c.slowing), int(c.isolated),
                      f"{cues[i]:.12g}", *(f"{v:.9f}" for v in (y[i], x[i, 6], base[i], extra[i], saved[i])))
    return gain


def links(cases, original, labels, flags):
    """Post hoc support for A on another tag. Use T-132's clock search."""
    linked = defaultdict(set)
    for tag in STOPS:
        if tag == TEST:
            continue
        for other in original:
            if tag == other or tag[:3] != other[:3]:
                continue
            pairs = sorted((b.clicks[0]-a.clicks[0], a.row, b.row)
                           for a in original[tag] if len(a.gaps) == 4
                           for b in original[other] if close(a, b, 2*MS))
            offsets = [p[0] for p in pairs]
            windows = [offsets[i:bisect_right(offsets, t+2*S)] for i, t in enumerate(offsets)]
            best = max(windows, key=len, default=[])
            if len(best) < 5:
                continue
            center = median(best)
            focal = {b.row for b in original[other] if b.own and b.row not in flags and len(b.gaps) == 4
                     and [v.own for v in labels[other]
                          if abs(v.clicks[0]-b.clicks[0]) <= MS and close(b, v, MS)] == [True]}
            print("clock", tag, other, len(best), round(center/S, 4))
            for delta in (0, 30):
                near = [(i, j) for t, i, j in pairs if abs(t-center-delta*S) <= S]
                a_counts, b_counts = (Counter(p[k] for p in near) for k in (0, 1))
                for i, j in near:
                    if a_counts[i] == b_counts[j] == 1 and j in focal:
                        linked[delta, i].add(j)
    for shift in (0, 30):
        mask = [len(linked[shift, c.call.row]) == 1 for c in cases]
        print("unique focal counterparts", shift, sum(mask))
        if not shift:
            aligned = np.array(mask)
    return aligned


def check_ee(audit, cases, labels, ref):
    """Explanatory only. S28V FULL and S19A can contain the same calls."""
    print("S28V sw103a", Counter((s, u, g) for _, s, u, g, _, _ in audit))
    matches = Counter()
    for c in cases:
        if c.tag == TEST:
            a = c.call
            matches[sum(r == a.rec and n == a.count and
                        all(abs(round(x*S)-y) <= 1000 for x, y in zip(g, a.gaps))
                        for r, _, _, _, n, g in audit)] += 1
    wearer = [np.array(a.gaps)/S for a in labels if a.own and len(a.gaps) == 4]
    z = dialect(similarities(ref, wearer))
    print("matches per cue", dict(matches), "wearer negative", sum(z < 0), "of", len(z))


def challenge(cases, ref, transfer, details, paired, groups):
    sim = similarities(ref, [np.array(c.call.gaps)/S for c in cases])
    cue = dialect(sim)
    def score(z):
        return evaluate(cases, z, transfer, "")

    actual = evaluate(cases, cue, transfer, "actual", details, paired)
    if transfer:
        test = np.array([c.tag == TEST for c in cases])
        low, high = cue[~test].min(), cue[~test].max()
        print("training range", low, high, "below", sum(cue[test] < low), "above", sum(cue[test] > high))
        evaluate(cases, np.clip(cue, low, high), True, "retrospective clip")
        evaluate(cases, np.where(test, -cue, cue), True, "retrospective reversal")
    print("recording labels", groups)
    if not transfer:
        evaluate(cases, cue, transfer, "group holdout", groups=groups)
    stripped = {u: v for u, v in sim.items() if u not in {groups[t] for t in groups if t != TEST}}
    evaluate(cases, dialect(stripped), transfer, "reference excluding development units")
    evaluate([c for c, z in zip(cases, cue) if z > 0], cue[cue > 0], transfer, "positive only")
    rivals = [score(dialect(sim, pair)) for pair in combinations(UNITS, 2) if pair != ("K", "P")]
    print("partitions >= actual", sum(g >= actual for g in rivals), "/", len(rivals),
          "range", round(min(rivals), 7), round(max(rivals), 7))
    for t in STOPS:
        if t != TEST:
            mask = [c.tag != t for c in cases]
            evaluate([c for c in cases if c.tag != t], cue[mask], transfer, "omit "+t)
    for name, keep in (("isolated", [c.isolated for c in cases]),
                       ("not slowing", [not c.slowing for c in cases])):
        evaluate([c for c, k in zip(cases, keep) if k], cue[keep], transfer, name)
    earlier = [Case(c.tag, c.call, *c.before, False, False, None) for c in cases if c.before]
    evaluate(earlier, cue[[bool(c.before) for c in cases]], transfer, "earlier")

    blocks = defaultdict(list)
    for i, c in enumerate(cases):
        if transfer == (c.tag == TEST):
            blocks[c.tag, c.call.rec].append(i)
    movable = [idx for idx in blocks.values() if np.ptp(cue[idx]) > 0]
    biggest = max(blocks.values(), key=len)
    mask = [i not in biggest for i in range(len(cases))]
    print("largest REC", cases[biggest[0]].call.rec, len(biggest))
    evaluate([c for c, k in zip(cases, mask) if k], cue[mask], transfer, "omit largest REC")
    rng = np.random.default_rng(52)
    gains = []
    for _ in range(999):
        shifted = cue.copy()
        for idx in movable:
            shifted[idx] = np.roll(cue[idx], rng.integers(len(idx)))
        gains.append(score(shifted))
    print("rotatable REC", len(movable), "rows", sum(map(len, movable)),
          "mean gain", round(np.mean(gains), 7), ">= actual", sum(g >= actual for g in gains),
          "tail", (1+sum(g >= actual for g in gains))/1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--original", action="store_true", help="replay before the #19 credit audit")
    args = parser.parse_args()
    ref, late, audit = catalogue(args.root, args.transfer)
    validate(ref, late)
    original = calls(args.root, False, False)
    flags = set() if args.original else disputes(original)
    labels = calls(args.root, True, args.transfer)
    cases = []
    for tag in STOPS:
        if tag == TEST and not args.transfer:
            continue
        view = labels if tag == TEST else original
        cases.extend(sample(args.root, tag, view[tag], labels[tag], args.details, flags))
    if args.transfer:
        check_ee(audit, cases, labels[TEST], ref)
    paired = None if args.transfer else links(cases, original, labels, flags)
    groups = {}
    for tag in dict.fromkeys(c.tag for c in cases):
        groups[tag], = {b.unit for b in labels[tag]}
    challenge(cases, ref, args.transfer, args.details, paired, groups)


if __name__ == "__main__":
    main()

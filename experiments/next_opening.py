"""T02. Forecast a tagged source's next opening from another source's first gap.

See next-opening-plan.md. Times below are integer ns on a single recorder.
--transfer reads the three separate dates. --details prints every decision.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import mean

import numpy as np

SEC = 10**9
MS = 10**6
DEV = {"sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
       "sw090a": "2015-03-31"}
TEST = {"sw103a": "2016-04-12", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
HERE = Path(__file__).resolve().parent


def hashes(manifest):
    entries = (line.split() for line in (HERE / manifest).read_text().splitlines())
    return {name: digest for digest, name in entries}


HASHES = hashes("inputs.sha256") | hashes("next-opening.sha256")


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Different release of {name}")
    return path


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    focal: bool
    times: tuple
    bad: bool = False  # full-row quality, used only during retrospective audit

    @property
    def start(self):
        return self.times[0]

    @property
    def gap(self):
        return self.times[1] - self.start if len(self.times) > 1 else 0

    @property
    def long(self):
        return int(self.gap >= 200 * MS)


def annotations(root, tags):
    """Include other views only for the disputed-credit audit."""
    days = {tag[:5] for tag in tags}
    path = checked(root, "S14/dswp-2014-2016-retagged-maor-2025.csv")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row, r in enumerate(csv.DictReader(handle), 2):
            if r["Tag"][:5] not in days:
                continue
            focal = r["Focal"] == "1.0"
            if (r["Focal"] not in ("0.0", "1.0") or focal != (r["Whale"] == "1")
                    or not r["REC"].startswith(r["Tag"])):
                raise ValueError(f"Check attribution at S14 row {row}")
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{i}"]) for i in range(1, min(n, 41))]
            times = tuple(round((float(r["TsTo"]) + t) * SEC)
                          for t in accumulate(gaps, initial=0))
            bad = (n > 41 or any(g <= 0 for g in gaps)
                   or abs(sum(gaps) - float(r["Duration"])) > .001)
            yield Call(r["REC"], row, focal, times, bad)
    if "sw140b" in tags:
        import xlrd
        parts = {"sw140b": (7, 8, 11, 12, 13, 14, 25, 28, 30, 31, 33, 36, 38),
                 "sw143a": (1, 2, 3, 4, 5, 6, 7, 9)}
        for name in sorted(f"S04/{tag}_Coda_{n}.xls" for tag in parts for n in parts[tag]):
            path = checked(root, name)
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if all(x == "" for x in sheet.col_values(1)[1:]):
                print("unassigned", path.stem, sheet.nrows-1)
                continue
            for i in range(1, sheet.nrows):
                cells = sheet.row_values(i)
                times = tuple(round(float(x) * SEC) for x in cells[4:] if x != "")
                if not times or cells[1] not in (0, 1):
                    raise ValueError(f"Check {path.stem} row {i+1}")
                bad = len(times) != int(cells[0]) or any(x >= y for x, y in pairwise(times))
                yield Call(path.stem, i+1, bool(cells[1]), times, bad)


def disputed(calls):
    # Conservative even if the clocks disagree. Never count both tag views.
    groups = defaultdict(list)
    for c in calls:
        if c.focal and len(c.times) >= 4:
            groups[c.rec[:5], len(c.times)].append(c)
    flagged = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.rec[:6] == b.rec[:6]:
                continue
            if all(abs((v-u) - (y-x)) <= 2*MS
                   for (u, v), (x, y) in zip(pairwise(a.times), pairwise(b.times))):
                flagged.update((a, b))
    return flagged


def issue(a, group):
    """At the fixed deadline use only marks already present, including ties."""
    t = a.start
    deadline = t + 500*MS
    if not 15*MS <= a.gap <= 500*MS:
        return "cue gap"
    window = [c for c in group if c is not a and c.start <= deadline]
    if any(c.focal and any(t-100*MS <= x <= deadline for x in c.times) for c in window):
        return "wearer active"
    if any(c.start >= t-100*MS for c in window):
        return "other start"
    if any(abs(x-y) <= 2*MS for c in window for x in c.times if x <= deadline
           for y in a.times[:2]):
        return "competing click"

    history = [c for c in window if t-16*SEC <= c.start < t]
    own = [c for c in history if c.focal]
    if not own or own[-1].gap < 15*MS or own[-1].times[1] >= t:
        return "no prior"
    last = own[-1]
    intervals = [(q.start-p.start)/SEC for p, q in pairwise(own)]
    known = [c for c in history if c.gap >= 15*MS and c.times[1] < t]
    b = [c.long for c in known if c.focal]
    other = [c.long for c in known if not c.focal]
    features = (last.gap/SEC, last.long, (t-last.start)/SEC,
                intervals[-1] if intervals else 0,
                intervals[-1]-intervals[-2] if len(intervals) >= 2 else 0,
                len(own), len(history)-len(own), mean(b),
                mean(other) if other else 0, other[-1] if other else 0)
    return own, features


def check_prefix(a, group, result):
    """Erase later clicks and full-call quality flags before repeating the decision."""
    deadline = a.start + 500*MS
    prefix = [Call(c.rec, c.row, c.focal, tuple(t for t in c.times if t <= deadline))
              for c in group if c.start <= deadline]
    cue = next(c for c in prefix if c.row == a.row)
    masked = issue(cue, prefix)

    def signature(decision, source):
        if isinstance(decision, str):
            return decision
        own, features = decision
        return [c.row for c in own], features, source.long

    if signature(masked, cue) != signature(result, a):
        raise ValueError(f"Future-dependent forecast at {a.rec} row {a.row}")


@dataclass(frozen=True)
class Forecast:
    day: str
    previous: Call
    cue: Call
    response: Call
    features: tuple
    motion: tuple = ()
    contested_history: bool = False


def contested(group, start):
    """Post-score check of the older marks used for context."""
    history = [c for c in group if start-16*SEC <= c.start < start]
    nearby = [c for c in group if c.start < start and c.times[-1] >= start-16*SEC-2*MS]
    return any(abs(x-y) <= 2*MS for c in history for other in nearby if c is not other
               for x in c.times[:2] if x < start for y in other.times if y < start)


def assess(group, a, own, flagged):
    """Grade the first return only. An unscorable return still ends the wait."""
    deadline = a.start + 500*MS
    b = next((c for c in group if c.focal and c.start > deadline), None)
    if b is None or b.start > deadline + 8*SEC:
        return None, "missing"
    if b in flagged or any(c in flagged for c in own):
        return b, "disputed"
    if own[-1].bad or b.bad or b.gap < 15*MS:
        return b, "malformed"
    if any(c.times[-1] > deadline for c in own):
        return b, "already underway"
    others = [c for c in group if c is not b and c.start <= b.times[1]+2*MS
              and c.times[-1] >= b.start-2*MS]
    if any(abs(x-y) <= 2*MS for c in others for x in c.times for y in b.times[:2]):
        return b, "collision"
    if others:
        return b, "overlap"
    return b, "scored"


def movement(root, tag, day):
    from scipy.io import loadmat
    name = f"S06/sw{day[2:4]}_{tag[2:]}prh10.mat"
    data = loadmat(checked(root, name), variable_names=["fs", "p", "pitch"], squeeze_me=True)
    if data["fs"] != 10:
        raise ValueError(f"Expected 10 Hz on {tag}")
    p, pitch = data["p"], data["pitch"]
    # Same possible tag-release flags as W02, stop 30 seconds early.
    stop = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw106a": 30655,
            "sw114b": 23390, "sw119a": 33470}.get(tag)

    def before(start):
        i = start*10//SEC - 10  # one second BEFORE the other source's onset
        if i < 55 or i >= min(len(p), len(pitch)) or (stop and start >= (stop-30)*SEC):
            return ()
        depth = np.median(p[i-4:i+1])
        speed = (depth - np.median(p[i-54:i-49])) / 5
        values = (depth, speed, np.median(pitch[i-4:i+1]))
        return values if np.all(np.isfinite(values)) else ()
    return before


def collect(root, tags, details, acoustic_only=False, checks=False):
    calls = list(annotations(root, tags))
    flagged = disputed(calls)
    groups = defaultdict(list)
    for c in calls:
        groups[c.rec].append(c)
    print("views", len(calls), "double-claimed focal rows", len(flagged))
    rows, overlaps = [], []
    for tag, day in tags.items():
        before = None if acoustic_only or day.startswith("2018") else movement(root, tag, day)
        counts = Counter()
        for rec in sorted(r for r in groups if r.startswith(tag)):
            group = sorted(groups[rec], key=lambda c: (c.start, c.row))
            counts.update(recordings=1, calls=len(group), clicks=sum(len(c.times) for c in group))
            expires = -1
            for a in group:
                if a.focal:
                    expires = -1
                    continue
                counts["cues"] += 1
                decision = a.start + 500*MS
                result = issue(a, group)
                if checks:
                    check_prefix(a, group, result)
                if isinstance(result, str):
                    counts[result] += 1
                    continue
                if decision <= expires:
                    counts["pending"] += 1
                    continue
                expires = decision + 8*SEC
                own, features = result
                b, status = assess(group, a, own, flagged)
                counts["issued"] += 1
                counts[status] += 1
                if details:
                    print("issue", rec, own[-1].row, a.row, b.row if b else "-",
                          "long" if a.long else "short", status)
                if status in ("scored", "overlap"):
                    motion = before(a.start) if before else ()
                    target = rows if status == "scored" else overlaps
                    target.append(Forecast(day, own[-1], a, b, features, motion,
                                           contested(group, a.start)))
        print(day, tag, dict(counts))
    return rows, overlaps


def ridge(train, test, y):
    """Center on training only. Constant columns get zero slope."""
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    scale[scale < 1e-12] = 1
    x = (train-center)/scale
    slopes = np.linalg.solve(x.T @ x + 10*np.eye(x.shape[1]), x.T @ (y-y.mean()))
    prediction = y.mean() + ((test-center)/scale) @ slopes
    return prediction.clip(0, 1), slopes[-1]


def inputs(rows, motion):
    x = [r.features + (r.motion if motion else ()) + (r.cue.long,) for r in rows]
    return (np.array(x, float), np.array([r.response.long for r in rows]),
            np.array([r.day for r in rows]))


def evaluate(x, y, days, holdout):
    """Cross-fit by date, or train on development once for all transfer dates."""
    pred = np.empty((len(y), 2))
    slopes = {}
    use = np.isin(days, list(TEST.values())) if holdout else np.ones(len(y), bool)
    dates = sorted(set(days[use].tolist()))
    for day in (["transfer"] if holdout else dates):
        test = use if holdout else days == day
        for j, features in enumerate((x[:, :-1], x)):
            pred[test, j], slope = ridge(features[~test], features[test], y[~test])
        slopes[day] = slope
    losses = (pred[use]-y[use, None])**2
    scores = {d: losses[days[use] == d].mean(axis=0) for d in dates}
    return pred[use], scores, slopes


def gain(scores):
    base, cue = np.mean(list(scores.values()), axis=0)
    return base - cue


def rotate(rows, x, y, days, observed):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.cue.rec, r.previous.long].append(i)
    active = [idx for idx in groups.values() if len(set(x[idx, -1])) > 1]
    rng = np.random.default_rng(20261220)
    null = []
    shadow = x.copy()
    for _ in range(1999):
        for idx in active:
            shadow[idx, -1] = np.roll(x[idx, -1], rng.integers(len(idx)))
        null.append(gain(evaluate(shadow, y, days, False)[1]))
    tail = (1 + sum(g >= observed-1e-12 for g in null))/2000
    print(f"rotations: {len(active)} varying blocks, {sum(map(len, active))} rows, "
          f"mean gain {mean(null):+.6f}, upper tail {tail:.4f}")


def report(train, test=None, motion=False, details=False, checks=False):
    holdout = test is not None
    rows = test if holdout else train
    print("transfer" if holdout else "development", "with motion" if motion else "acoustic")
    if not rows:
        print("No scored returns")
        return
    x, y, days = inputs(train + test if holdout else train, motion)
    pred, scores, slopes = evaluate(x, y, days, holdout)
    if len({(r.response.rec, r.response.row) for r in rows}) != len(rows):
        raise ValueError("Repeated return")
    # Inverting one evaluation day's outcomes must leave its forecasts unchanged.
    for d in scores:
        alternate = evaluate(x, np.where(days == d, 1-y, y), days, holdout)[0]
        on_day = days[-len(rows):] == d
        if not np.array_equal(pred[on_day], alternate[on_day]):
            raise ValueError(f"Forecast depends on outcomes from {d}")
    for day in [*sorted(scores), "pooled counts, equal-date scores"]:
        group = [r for r in rows if r.day == day] if day in scores else rows
        short = [r.response.long for r in group if not r.cue.long]
        long = [r.response.long for r in group if r.cue.long]
        conflict = [r.response.long == r.cue.long for r in group if r.previous.long != r.cue.long]
        base, cue = scores[day] if day in scores else np.mean(list(scores.values()), axis=0)
        print(day, f"long after short {sum(short)}/{len(short)}, after long {sum(long)}/{len(long)}, "
              f"follow on conflict {sum(conflict)}/{len(conflict)}, "
              f"Brier {base:.6f} -> {cue:.6f}, gain {base-cue:+.6f}")
    print("standardized cue slopes", {k: round(float(v), 6) for k, v in slopes.items()})
    errors = (pred >= .5) != y[-len(rows):, None]
    print("classification errors at 0.5", errors.sum(axis=0).tolist(), "of", len(rows))
    print("correct if always repeating", sum(r.previous.long == r.response.long for r in rows),
          "if always copying", sum(r.cue.long == r.response.long for r in rows))
    lead = min((r.response.start-r.cue.times[1])/MS for r in rows)
    print(f"minimum second click to return {lead:.3f} ms")
    if details:
        print("prediction recording prior cue return prior_long cue_long return_long "
              "lead_ms history_p plus_p history_miss plus_miss")
        for r, (p, q), (u, v) in zip(rows, pred, errors):
            prior, a, b = r.previous, r.cue, r.response
            print("prediction", a.rec, prior.row, a.row, b.row, prior.long, a.long, b.long,
                  f"{(b.start-a.start)/MS-500:.3f} {p:.9f} {q:.9f}", int(u), int(v))
    if holdout and len(scores) > 1:
        print("fixed gains without each date",
              {d: round(float(gain({k: v for k, v in scores.items() if k != d})), 6) for d in scores})
    if holdout or checks:
        return
    deletions = {}
    for d in scores:
        keep = days != d
        reduced = evaluate(x[keep], y[keep], days[keep], False)[1]
        deletions[d] = round(float(gain(reduced)), 6)
    print("refit without each date", deletions)
    if not motion:
        rotate(rows, x, y, days, gain(scores))


def longer_lead(r):
    triple = (r.previous, r.cue, r.response)
    return (r.response.start-r.cue.start >= 600*MS
            and not any(b.start-a.start <= SEC and abs(b.gap-a.gap) <= 2*MS
                        for a, b in pairwise(triple)))


def contrast(root, rows):
    """Independent of long/short. A loud impulsive mark can still be a reflection."""
    import soundfile as sf
    audio = {}
    kept = []
    for r in rows:
        if r.day == TEST["sw103a"]:
            kept.append(r)
            continue
        rec = r.cue.rec
        if rec not in audio:
            audio[rec] = sf.read(checked(root, f"S04/{rec}.flac"))
        wave, fs = audio[rec]
        if wave.ndim != 1 or fs != 60000:
            raise ValueError(f"Expected 60 kHz mono in {rec}")

        def peaks(c):
            for t in c.times[:2]:
                i = round(t*fs/SEC)
                if i < 120 or i+120 >= len(wave):
                    raise ValueError(f"Missing audio around {rec} row {c.row}")
                yield np.max(np.abs(wave[i-120:i+121]))

        wearer = [*peaks(r.previous), *peaks(r.response)]
        b = min(wearer)
        a = max(peaks(r.cue))
        print("contrast", rec, r.cue.row, f"weakest wearer {b:.5f} strongest cue {a:.5f}",
              "pass" if b > 2*a else "uncertain",
              "at PCM limit" if max(a, *wearer) >= 32767/32768 else "")
        if b > 2*a:
            kept.append(r)
    return kept


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="external directory with S14, S06 and optionally S04")
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--checks", action="store_true", help="challenge overlap and source decisions")
    parser.add_argument("--acoustic-only", action="store_true", help="skip S06 motion measurements")
    args = parser.parse_args()
    dev, extra = collect(args.root, DEV, args.details and not args.transfer,
                         args.acoustic_only, args.checks)
    test, more = (None, [])
    if args.transfer:
        test, more = collect(args.root, TEST, args.details, args.acoustic_only, args.checks)
    report(dev, test, details=args.details)
    if not args.acoustic_only:
        with_motion = [r for r in dev if r.motion]
        test_motion = None if test is None else [r for r in test if r.motion]
        report(with_motion, test_motion, motion=True, details=args.details)
    if args.checks:
        print("Include separable overlaps")
        report(dev + extra, test + more if args.transfer else None, checks=True, details=args.details)
        print("Require lead and screen for delayed copies")
        report(list(filter(longer_lead, dev)), list(filter(longer_lead, test)) if args.transfer else None,
               checks=True, details=args.details)
        if args.transfer:
            print("Require May source contrast, keep 2016 unchanged")
            report(dev, contrast(args.root, test), checks=True, details=args.details)
        else:
            print("Post-score check excluding contested history")
            clean = [r for r in dev if not r.contested_history]
            report(clean, checks=True, details=args.details)
            if not args.acoustic_only:
                print("Also require pre-release motion coverage, same acoustic predictors")
                report([r for r in clean if r.motion], checks=True, details=args.details)

"""T-642. Does a marked coda near its projected time predict less rotation?

See expected-turn-plan.md. Input files are external. --details writes CSV to
stdout. Summaries go to stderr. No fitting or tuning on the later panel.
"""

import argparse
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
DEV = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
LATER = ("097a", "100b", "103a")
# W02 release flags, as in three_click_pitch.py.
OFF = {"106a": 30655, "114b": 23390, "119a": 33470, "061b": 26830,
       "078a": 35600, "085a": 34260}
BAND = Decimal(".6")
CLOSE = Decimal(".005")


def report(*args):
    print(*args, file=sys.stderr)


def verified(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected checksum for {path.name}")
    return path


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    start: Decimal
    gaps: tuple
    pulse: Decimal | None


def table(root, name):
    hashes = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines())
    return verified(root / name, hashes[name]).open(encoding="utf-8-sig", newline="")


def read_calls(root, tags):
    calls = defaultdict(list)
    days = {s[:3] for s in tags}
    with table(root, "retag.csv") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["REC"][2:6]
            if tag[:3] not in days:
                continue
            role = int(row["Whale"])
            if not ((role == 1 and row["Focal"] == "1.0" and row["IDN"] != "0")
                    or (role > 1 and row["Focal"] == "0.0" and row["IDN"] == "0")):
                raise ValueError(f"Check source label on line {i}")
            # Some reported counts exceed the 40 columns. Never invent a gap.
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, min(int(row["nClicks"]), 41)))
            ipi = [Decimal(row[f"IPI{k}"] or 0) for k in (1, 2, 3)]
            valid = [x for x in ipi if x > 0 and x != 65535]
            pulse = median(valid) if len(valid) >= 2 else None
            calls[tag].append(Call(i, row["REC"], role, Decimal(row["TsTo"]), gaps, pulse))
    for group in calls.values():
        group.sort(key=lambda c: (c.start, c.line))
    return calls


def sensors(root, tag):
    manifest = (HERE / "lead-runs/motion.tsv").read_text().splitlines()
    name, digest, *_ = next(line.split() for line in manifest if line[5:9] == tag)
    path = verified(root / "S06" / name, digest)
    keys = ("p", "head", "pitch", "roll")
    mat = loadmat(path, variable_names=(*keys, "fs"), squeeze_me=True)
    if mat["fs"] != 10 or any(mat[k].ndim != 1 for k in keys):
        raise ValueError(f"Check sample rate or dimensions on {tag}")
    data = np.column_stack([mat[k] for k in keys])
    stop = len(data) - 600
    if tag in OFF:
        stop = min(stop, 10 * (OFF[tag] - 30))
    return data[:stop]


def source_flags(group, others):
    """Retrospective audits only. Neither screen changes the forecast."""
    focal = [(c.start + sum(c.gaps[:2]), c.pulse) for c in group
             if c.role == 1 and c.pulse and len(c.gaps) >= 2]
    pulse = {}
    copies = set()
    for c in group:
        refs = [p for end, p in focal if end < c.start]
        if len(refs) >= 10 and c.pulse and len(c.gaps) >= 2:
            pulse[c.line] = "far" if abs(c.pulse - median(refs)) > Decimal(".10") else "near"
        # Broad screen even if the second recorder calls it non-focal too.
        if any(len(c.gaps) == len(d.gaps)
               and all(abs(x-y) < Decimal(".002") for x, y in zip(c.gaps, d.gaps))
               for d in others):
            copies.add(c.line)
    return pulse, copies


def scheduled(group, counts):
    by_voice = defaultdict(list)
    for c in group:
        if c.role != 1:
            by_voice[c.rec, c.role].append(c)
    for voice in by_voice.values():
        for j, (u, v) in enumerate(pairwise(voice), 2):
            gap = v.start - u.start
            counts["pairs"] += 1
            if not 2 <= gap <= 8:
                counts["gap"] += 1
                continue
            t = v.start + gap
            if j < len(voice) and voice[j].start < t - BAND:
                counts["early"] += 1
            elif j + 1 < len(voice) and voice[j+1].start <= t + BAND:
                counts["multiple"] += 1
            else:
                cue = voice[j] if j < len(voice) and voice[j].start <= t + BAND else None
                yield t, u, v, cue


def competes(c, marks, decision, radius):
    lo = bisect_left(marks, (c.start - radius,))
    hi = bisect_right(marks, (min(c.start + radius, decision), float("inf")))
    return any(line != c.line for _, line in marks[lo:hi])


def log_rates(window):
    """Two-second paths, plus eight half-second paths approaching decision."""
    angles = window[:, 1:] * [1, -1, 1]
    rot = Rotation.from_euler("ZYX", angles)
    step = (rot[:-1].inv() * rot[1:]).magnitude()
    degrees = np.degrees(step)
    path = np.convolve(degrees, np.ones(20), mode="valid")
    fine = degrees[166:206].reshape(8, 5).sum(axis=1)
    return np.log1p(path / 2), tuple(np.log1p(fine * 2))


def features(window, rates, group, t, gap, shift_ticks, *, motion_only=False):
    # t is sample 200. Only use motion through decision, onsets before band.
    end = 206 - shift_ticks
    stop = t - BAND
    if not motion_only:
        stop -= Decimal(shift_ticks) / 10
    history = [c for c in group if stop - 20 <= c.start < stop]
    own = [c.start for c in history if c.role == 1]
    depth = window[end, 0]
    return (*rates[end-100:end:20], depth, window[end, 2],
            (depth-window[end-20, 0])/2, (depth-window[end-100, 0])/10,
            float(gap), len(own), len(history)-len(own),
            float(stop - max(own, default=stop-20)))


@dataclass
class Slot:
    tag: str
    rec: str
    role: int
    u: int
    v: int
    mark: int
    pulse: str
    copy: bool
    close: bool
    x: tuple
    prior_x: tuple
    lead_x: tuple
    preband_x: tuple
    fine: tuple
    y: float
    prior_y: float
    lead_y: float


def select(root, tags):
    calls = read_calls(root, tags)
    for tag in tags:
        data, group = sensors(root, tag), calls[tag]
        other = [c for k, rows in calls.items() if k != tag and k[:3] == tag[:3] for c in rows]
        pulse, copies = source_flags(group, other)
        marks = sorted((s, c.line) for c in group for s in accumulate(c.gaps, initial=c.start))
        counts = Counter()
        last = -100
        for t, u, v, cue in sorted(scheduled(group, counts), key=lambda r: (r[0], r[2].line)):
            used = (u, v, cue) if cue else (u, v)
            if any(competes(c, marks, t+BAND, CLOSE) for c in used):
                counts["competing"] += 1
                continue
            index = int(10*t)
            window = data[index-200:index+41]
            if index < 200 or len(window) != 241 or not np.isfinite(window).all():
                history_ok = index >= 200 and len(window) >= 207 and np.isfinite(window[:207]).all()
                counts["follow-up" if history_ok else "history"] += 1
                continue
            if t - last < 2:
                counts["spacing"] += 1
                continue
            last = t
            rates, fine = log_rates(window)
            counts["kept"] += 1
            yield Slot(tag, v.rec, v.role, u.line, v.line, cue.line if cue else 0,
                       pulse.get(cue.line, "unknown") if cue else "-",
                       any(c.line in copies for c in used),
                       any(competes(c, marks, t+BAND, Decimal(".020")) for c in used),
                       features(window, rates, group, t, v.start-u.start, 0),
                       features(window, rates, group, t, v.start-u.start, 60),
                       features(window, rates, group, t, v.start-u.start, 46),
                       features(window, rates, group, t, v.start-u.start, 12, motion_only=True),
                       fine, rates[220], rates[160], rates[174])
        report(tag, "calls", len(group), "nonwearer", sum(c.role != 1 for c in group),
               "click entries", len(marks), "REC", len({c.rec for c in group}), dict(counts))
        own = Counter(pulse.get(c.line, "unknown") for c in group if c.role == 1)
        report(tag, "wearer pulse check", dict(own), "other-view matches", len(copies))


def ridge(x, y, train, test):
    a = x[train]
    center, scale = a.mean(axis=0), a.std(axis=0)
    scale[scale == 0] = 1
    z = (a - center) / scale
    mean = y[train].mean()
    coef = np.linalg.solve(z.T @ z + .05 * len(a) * np.eye(z.shape[1]), z.T @ (y[train]-mean))
    return mean + (x[test]-center) @ (coef/scale), coef[-1]/scale[-1]


def folds(tags, later):
    if later:
        test = np.isin(tags, LATER)
        yield ~test, test
    else:
        groups = np.where(tags == "085a", "078a", tags)
        for group in np.unique(groups):
            yield groups != group, groups == group


def predict(x, y, splits):
    p = np.full(len(y), np.nan)
    for train, test in splits:
        p[test], _ = ridge(x, y, train, test)
    return p


def losses(tags, y, predictions, test):
    sq = (predictions - y[:, None])**2
    return np.array([sq[test & (tags == tag)].mean(axis=0) for tag in np.unique(tags[test])])


def rotation_test(slots, x, y, tags, test, splits, observed, by_role=False):
    rng = np.random.default_rng(429)
    blocks = defaultdict(list)
    for i, s in enumerate(slots):
        blocks[s.tag, s.rec, s.role if by_role else None].append(i)
    groups = [np.array(ix) for ix in blocks.values() if len(set(x[ix, -1])) > 1]
    shifted = x.copy()
    ties_or_better = 0
    for _ in range(999):
        for ix in groups:
            shifted[ix, -1] = np.roll(x[ix, -1], rng.integers(len(ix)))
        p = predict(shifted, y, splits)
        mse = losses(tags, y, p[:, None], test).mean()
        ties_or_better += mse <= observed + 1e-12
    report("rotatable slots", sum(map(len, groups)), "in", len(groups),
           "REC+role" if by_role else "REC",
           "as good", ties_or_better, "of 999, tail", (1+ties_or_better)/1000)


def score(slots, later=False, prior=False, challenge=False):
    tags = np.array([s.tag for s in slots])
    cue = np.array([s.mark != 0 for s in slots])
    x = np.array([s.prior_x if prior else s.x for s in slots])
    y = np.array([s.prior_y if prior else s.y for s in slots])
    extended = np.column_stack((x, cue))
    splits = list(folds(tags, later))
    test = np.isin(tags, LATER if later else DEV)
    base = predict(x, y, splits)
    update = predict(extended, y, splits)
    estimates = np.column_stack((x[:, 4], base, update))
    loss = losses(tags, y, estimates, test)
    persist, history, marked = loss.mean(axis=0)
    gain = history - marked
    train = np.isin(tags, DEV)
    _, beta = ridge(extended, y, train, test)
    report("earlier" if prior else "future", "n", test.sum(), "marks", cue[test].sum(),
           "repeat/history/cue", *(f"{v:.9f}" for v in (persist, history, marked)),
           f"gain {gain:.9f} ({100*gain/history:.4f}%), development beta {beta:.7f}")
    if challenge:
        for tag, row in zip(np.unique(tags[test]), loss):
            idx = tags == tag
            report(tag, "n", idx.sum(), "marks", cue[idx].sum(),
                   "wins", (abs(update[idx]-y[idx]) < abs(base[idx]-y[idx])).sum(),
                   "losses", *(f"{v:.8f}" for v in row))
        if not later:
            rotation_test(slots, extended, y, tags, test, splits, marked)
            if not prior:
                rotation_test(slots, extended, y, tags, test, splits, marked, by_role=True)
    return gain, np.column_stack((y, estimates))


def audit(slots, results, later):
    y, _, base, marked = results.T
    tags = np.array([s.tag for s in slots])
    test = np.isin(tags, LATER if later else DEV)
    report("return pulse", dict(Counter(s.pulse for s, keep in zip(slots, test) if keep)))
    for key in ("copy", "close"):
        keep = test & ~np.array([getattr(s, key) for s in slots])
        h, m = losses(tags, y, np.column_stack((base, marked)), keep).mean(axis=0)
        report("exclude", key, (test & ~keep).sum(), "remaining", keep.sum(),
               f"gain without refit {h-m:.9f}")
    report("distinct anchors and marks", len({i for s, keep in zip(slots, test)
           if keep for i in [s.u, s.v, s.mark] if i}))
    report("distinct REC", len({s.rec for s, keep in zip(slots, test) if keep}))


def check_roles(root, slots, results, later):
    """Audit the original dialogue labels without requiring an exact REC string."""
    original = defaultdict(list)
    with table(root, "S01/sperm-whale-dialogues.csv") as f:
        for r in csv.DictReader(f):
            original[r["REC"][2:6], Decimal(r["TsTo"])].append((r["REC"], int(r["Whale"])))
    calls = read_calls(root, LATER if later else DEV)
    index = {c.line: c for rows in calls.values() for c in rows}
    matched, changed, outside = set(), set(), set()
    split = []
    for s in slots:
        if (s.tag in LATER) != later:
            continue
        recordings = set()
        for i in {s.u, s.v, s.mark} - {0}:
            c = index[i]
            rows = original[s.tag, c.start]
            if not rows and s.tag == "103a":
                outside.add(i)
                continue
            if len(rows) != 1 or rows[0][1] != c.role:
                raise ValueError(f"Check S01 role for S19A line {i}")
            recordings.add(rows[0][0])
            matched.add(i)
            if rows[0][0] != c.rec:
                changed.add(i)
        if len(recordings) > 1:
            raise ValueError(f"Multiple S01 recordings for anchor {s.v}")
        if not later:
            split.append(replace(s, rec=s.rec + "|" + recordings.pop()))
    report("S01 role agreement", len(matched), "different REC", len(changed), "outside", len(outside))
    if not later:
        tags = np.array([s.tag for s in slots])
        x = np.array([(*s.x, int(bool(s.mark))) for s in slots])
        test = np.isin(tags, DEV)
        y = results[:, 0]
        observed = losses(tags, y, results[:, 3:4], test).mean()
        report("rotations within joint S01/S19A records")
        rotation_test(split, x, y, tags, test, list(folds(tags, False)), observed)


def challenges(root, slots, results, later):
    """Post hoc on development. Only the richer history model is refit."""
    tags = np.array([s.tag for s in slots])
    panel = np.isin(tags, LATER if later else DEV)
    y = results[:, 0]
    keep = defaultdict(list)
    used = set()
    richer = []
    calls = read_calls(root, DEV + LATER if later else DEV)
    labels = {c.line: c for group in calls.values() for c in group}
    pulse = {tag: source_flags(group, [])[0] for tag, group in calls.items()}
    for s in slots:
        u, v = labels[s.u], labels[s.v]
        t = 2*v.start - u.start
        start, end = t-BAND, t+BAND
        same = [c for c in calls[s.tag] if c.rec == s.rec]
        # Do not use either future-coverage diagnostic for training or prediction.
        following = [c for c in same if end < c.start <= end + 10]
        keep["interior"].append(bool(following))
        keep["continued"].append(any(c.role == v.role for c in following))
        lines = {s.u, s.v, s.mark} - {0}
        keep["disjoint"].append(used.isdisjoint(lines))
        if keep["disjoint"][-1]:
            used.update(lines)
        keep["no near"].append(all(pulse[s.tag].get(i) != "near" for i in lines))
        cue = labels.get(s.mark)
        keep["three clicks"].append(cue is None or (
            len(cue.gaps) >= 2 and min(cue.gaps[:2]) > 0 and cue.start + sum(cue.gaps[:2]) <= end))

        band = [c for c in calls[s.tag] if start <= c.start <= end and c.line != s.mark]
        target = [c.start for c in same if c.role == v.role and c.start < start]
        previous = max((a for a in target if a < u.start), default=u.start-20)
        gap = min(20, u.start-previous)
        extra = (sum(c.role == 1 for c in band), sum(c.role != 1 for c in band),
                 sum(a >= start-20 for a in target), min(60, start-same[0].start),
                 gap, abs(gap - (v.start-u.start)))
        richer.append(replace(s, x=s.x + tuple(map(float, extra))))

    smallest = min(Counter(tags[panel]).items(), key=lambda item: item[1])[0]
    ix = np.flatnonzero(tags == smallest)
    h, m = ((results[ix, 2:] - y[ix, None])**2).T
    influence = abs((h-m) - (h-m).mean())
    drop = ix[np.argmax(influence)]
    keep[f"omit v={slots[drop].v}"] = np.arange(len(slots)) != drop
    for name, mask in keep.items():
        subset = panel & mask
        if not subset.any():
            report(name, "no data")
            continue
        h, m = losses(tags, y, results[:, 2:], subset).mean(axis=0)
        report(name, "n", subset.sum(), "marks", sum(bool(s.mark) for s, ok in zip(slots, subset)
               if ok), "dates", len(set(tags[subset])), f"losses {h:.9f} {m:.9f} gain {h-m:.9f}")
    report("richer context")
    score(richer, later)
    report("richer + fine movement")
    score([replace(s, x=s.x + s.fine) for s in richer], later)
    report("immediately before band")
    score([replace(s, prior_x=s.lead_x, prior_y=s.lead_y) for s in slots], later, prior=True)
    values = np.array([(s.prior_y, s.lead_y, s.x[4], s.y) for s in slots])
    marked = np.array([s.mark != 0 for s in slots])
    report("marked minus unmarked: earlier, pre-band, through decision, future")
    for tag in np.unique(tags[panel]):
        mask = tags == tag
        if len(set(marked[mask])) == 2:
            diff = values[mask & marked].mean(axis=0) - values[mask & ~marked].mean(axis=0)
            report(tag, *(f"{v:+.6f}" for v in diff))


def contributions(slots, results, later):
    """Post hoc. Which slots supply the gain? Keep the original date weights."""
    tags = np.array([s.tag for s in slots])
    panel = np.isin(tags, LATER if later else DEV)
    cue = np.array([int(bool(s.mark)) for s in slots])
    x = np.column_stack(([s.x for s in slots], cue))
    y, _, base, marked = results.T
    neutral = marked.copy()
    for train, test in folds(tags, later):
        _, beta = ridge(x, y, train, test)
        neutral[test] -= beta * (cue[test] - cue[train].mean())
    gain = (base-y)**2 - (marked-y)**2
    direct = (neutral-y)**2 - (marked-y)**2
    dates = np.unique(tags[panel])
    mean = np.mean([gain[tags == tag].mean() for tag in dates])
    deletions = []
    report("tag, mark, n, wins, history loss, cue loss, neutral loss")
    for tag in dates:
        ix = tags == tag
        for flag in (1, 0):
            part = ix & (cue == flag)
            if part.any():
                report(tag, flag, part.sum(), (gain[part] > 0).sum(),
                       *(f"{np.mean((p[part]-y[part])**2):.8f}" for p in (base, marked, neutral)))
        if ix.sum() > 1:
            deletions.extend(mean + (gain[ix].mean()-gain[ix])/(ix.sum()-1)/len(dates))
    for flag in (1, 0):
        for label, delta in (("vs history", gain), ("vs neutral", direct)):
            by_day = [np.mean((delta * (cue == flag))[tags == tag]) for tag in dates]
            report("contribution", flag, label, f"{np.mean(by_day):+.9f}")
    if deletions:
        report("nonpositive after one deletion, fixed fits", sum(v <= 0 for v in deletions),
               "/", len(deletions), "range", min(deletions), max(deletions))
    report("motion history through left edge of band")
    score([replace(s, x=s.preband_x) for s in slots], later)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--check-roles", action="store_true", help="also read S01 for the source audit")
    args = parser.parse_args()
    slots = list(select(args.root, DEV + LATER if args.later else DEV))
    _, result = score(slots, args.later, challenge=True)
    _, before = score(slots, args.later, prior=True, challenge=True)
    audit(slots, result, args.later)
    if args.check_roles:
        check_roles(args.root, slots, result, args.later)
    challenges(args.root, slots, result, args.later)
    contributions(slots, result, args.later)
    if not args.later:
        omit = []
        for tag in DEV:
            report("omit", tag)
            gain, _ = score([s for s in slots if s.tag != tag])
            omit.append(gain)
        report("date jackknife SE", np.std(omit)*np.sqrt(len(omit)-1))
    if args.details:
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["tag", "u", "v", "return", "pulse", "copy", "close",
                      "y", "repeat", "history", "cue", "earlier_y", "earlier_repeat",
                      "earlier_history", "earlier_cue", "history_sqerr", "cue_sqerr"])
        for s, a, b in zip(slots, result, before):
            if (s.tag in LATER) == args.later:
                errors = (a[2:] - a[0])**2
                out.writerow([s.tag, s.u, s.v, s.mark, s.pulse, int(s.copy), int(s.close),
                              *(f"{v:.10f}" for v in (*a, *b, *errors))])


if __name__ == "__main__":
    main()

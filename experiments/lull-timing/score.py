"""T-931. Does the position of an incoming start time the quieter second?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import groupby
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "097a 100b 103a 115b 133a 134a".split()
YEARS = dict(zip(DEV + LATER, [14]*3 + [15]*6 + [16]*4, strict=True))
# W02 buffers. No independent release flag for the other primary tags.
RELEASE = dict(zip(DEV[:-1], [30655, 23390, 33470, 26830, 35600, 34260], strict=True))
HALF = Decimal(".5")


def checked(root, name):
    hashes = {}
    for filename in ("inputs.sha256", "recipient-pace.sha256"):
        for line in (HERE / filename).read_text().splitlines():
            sha, key = line.split()
            if key in hashes and sha != hashes[key]:
                raise ValueError(f"Conflicting versions of {key}")
            hashes[key] = sha
    path = root / name
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Wrong input version for {name}")
    return path


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    time: Decimal
    focal: str
    gaps: tuple
    wearer: str


def read_calls(root, tags):
    calls = defaultdict(list)
    with checked(root, "retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            if tag[:3] not in {t[:3] for t in tags}:
                continue
            focal = r["Focal"]
            if not r["REC"].startswith("sw" + tag) or (
                focal and (float(focal) != (int(r["Whale"]) == 1))
            ):
                raise ValueError(f"Tag or role conflict on line {i}")
            if tag in tags and not focal:
                raise ValueError(f"Missing primary credit on line {i}")
            gaps = tuple(Decimal(r[f"ICI{k}"]) for k in range(1, min(5, int(r["nClicks"]))))
            calls[tag].append(Call(i, r["REC"], Decimal(r["TsTo"]), focal, gaps, r["IDN"]))
    return {k: sorted(v, key=lambda a: (a.time, a.line)) for k, v in calls.items()}


def links(tag, calls):
    """Retrospective source check. Never used to select calls or train models."""
    support = defaultdict(list)
    for other in sorted(calls):
        if other == tag or tag[:3] != other[:3]:
            continue
        offsets = defaultdict(list)
        for a in calls[tag]:
            if len(a.gaps) < 4:
                continue
            for b in calls[other]:
                if len(b.gaps) == 4 and max(abs(x-y) for x, y in zip(a.gaps, b.gaps)) <= Decimal(".002"):
                    offsets[round(b.time - a.time)].append((a, b))
        ranked = sorted(offsets.values(), key=len, reverse=True)
        if not ranked or (len(ranked) > 1 and len(ranked[0]) == len(ranked[1])):
            continue
        hits = ranked[0]
        degree = Counter(c.line for pair in hits for c in pair)
        unique = [(a, b) for a, b in hits if degree[a.line] == degree[b.line] == 1]
        if len(unique) < 5:
            continue
        for a, b in hits:
            if degree[a.line] != 1 or degree[b.line] != 1:
                support[a.line].append("competing")
            elif b.focal == "1.0":
                support[a.line].append("wearer")
            else:
                support[a.line].append("other" if b.focal else "blank")
        print("links", tag, other, "unique", len(unique), "of", len(hits),
              "both_focal", sum(a.focal == b.focal == "1.0" for a, b in unique))
    return {k: v[0] if len(v) == 1 else "multiple" for k, v in support.items()}


def sensors(root, tag):
    fs = 12.5 if tag == "134a" else 10
    suffix = "13" if fs == 12.5 else "10"
    path = checked(root, f"S06/sw{YEARS[tag]}_{tag}prh{suffix}.mat")
    keys = ["head", "pitch", "roll", "p"]
    data = loadmat(path, variable_names=["fs"] + keys, squeeze_me=True)
    if data["fs"] != fs:
        raise ValueError(f"Unexpected rate for {tag}")
    trace = np.column_stack([data[k] for k in keys]).astype(float)
    if tag in RELEASE:
        trace = trace[:int((RELEASE[tag]-30)*fs)]
    return fs, trace


def angles(segment, fs, g):
    """Net endpoint angles and accumulated travel for seconds -6 through +2."""
    rot = Rotation.from_euler("ZYX", segment[:, :3] * [1, -1, 1])
    # Work in absolute ticks, including the half sample for odd g at 12.5 Hz.
    j = np.array([int((g+t)*fs) for t in range(-6, 4)]) - int((g-9)*fs)
    net = (rot[j[:-1]].inv() * rot[j[1:]]).magnitude()
    step = (rot[:-1].inv() * rot[1:]).magnitude()
    path = np.diff(np.r_[0., np.cumsum(step)][j])
    return np.degrees(net), np.degrees(path)


@dataclass(frozen=True)
class Trial:
    tag: str
    wearer: str
    call: Call
    g: int | Decimal
    sign: int
    features: tuple
    net: np.ndarray
    path: np.ndarray
    link: str


def trials(tag, calls, sensor, audit, phase=0, *, angle_cache=None, flow=None):
    fs, trace = sensor
    fs = Decimal(str(fs))  # exact floors for fractional grid origins
    marks = calls[tag]
    wearer, = {a.wearer for a in marks if a.focal == "1.0"}
    incoming = [a for a in marks if a.focal == "0.0"]
    times = [a.time for a in marks]
    others = [a.time for a in incoming]
    mine = [a.time for a in marks if a.focal == "1.0"]
    if angle_cache is None:
        angle_cache = {}
    counts = Counter()
    result = []
    last = -100
    # Candidate times are g = phase + 2m relative to tag start.
    def issue(a):
        return phase + 2 * (int((a.time + HALF + 2 - phase) // 2))
    for g, group in groupby(incoming, issue):
        bin_calls = list(group)
        start = g - 5*HALF
        if len(bin_calls) != 1:
            counts["multiple"] += len(bin_calls)
            continue
        a, = bin_calls
        if bisect_left(others, g-HALF) != bisect_right(others, g):
            counts["newer"] += 1
            continue
        gaps = a.gaps[:2]
        if len(gaps) != 2 or min(gaps) < Decimal(".01") or sum(gaps) > HALF:
            counts["opening"] += 1
            continue
        if bisect_right(times, a.time+Decimal(".05")) - bisect_left(times, a.time-Decimal(".05")) > 1:
            counts["competing"] += 1
            continue
        i, j, k = (int(t*fs) for t in (g-9, g, g+3))
        if i < 0 or j >= len(trace) or not np.isfinite(trace[i:j+1]).all():
            counts["history"] += 1
            continue
        if g-last < 4:
            counts["overlap"] += 1
            continue
        last = g
        if k >= len(trace) or not np.isfinite(trace[j+1:k+1]).all():
            counts["unknown"] += 1
            continue
        # For this tag, (tick at g, tick at g+1) fixes all integer-second
        # endpoints. At both sample rates, two seconds is an integer stride.
        key = j, int((g+1)*fs)
        if key not in angle_cache:
            angle_cache[key] = angles(trace[i:k+1], fs, g)
        net, path = angle_cache[key]
        before = [bisect_left(ts, start)-bisect_left(ts, start-10) for ts in (mine, others)]
        own = bisect_right(mine, g)-bisect_left(mine, start)
        depth = trace[j, 3]
        motion = (depth, trace[j, 1], depth-trace[int((g-3)*fs), 3],
                  depth-trace[int((g-6)*fs), 3], *np.log1p(net[:6]))
        features = (*motion, *map(float, gaps), *before, own)
        sign = 1 if a.time < start+1 else -1
        result.append(Trial(tag, wearer, a, g, sign, features, net, path,
                            audit.get(a.line, "unlinked")))
    assert len(incoming) == counts.total() + len(result)
    if flow is None:
        print("flow", phase, tag, "marks", len(marks), "incoming", len(incoming),
              dict(counts), "scored", len(result))
    else:
        flow.update(counts)
    return result


def vote(a, b):
    return .5 + .5*np.sign(b-a)


def outcome(rows):
    return np.array([vote(r.net[6], r.net[8]) for r in rows])


def weights(tags):
    freq = Counter(tags)
    return np.array([1/(len(freq)*freq[t]) for t in tags])


def ridge(train, test, width):
    x = np.array([r.features[:width] for r in train])
    w = weights([r.tag for r in train])
    y = outcome(train)
    mu = w @ x
    sd = np.sqrt(w @ ((x-mu)**2))
    sd[sd < 1e-12] = np.inf
    z = (x-mu)/sd
    beta = np.linalg.solve((z.T*w) @ z + .05*np.eye(width), (z.T*w) @ (y-w@y))
    xt = np.array([r.features[:width] for r in test])
    return np.clip(w@y + ((xt-mu)/sd) @ beta, .1, .9)


def predict(train, test, width=15, by_wearer=False):
    p = np.empty(len(test))
    for tag in sorted({r.tag for r in test}):
        idx = [i for i, r in enumerate(test) if r.tag == tag]
        sample = [test[i] for i in idx]
        fit = [r for r in train if r.tag != tag and
               (not by_wearer or r.wearer != sample[0].wearer)]
        p[idx] = ridge(fit, sample, width)
    return p


def rotations(rows, signs, contrast):
    # contrast[i] times sign[i] is the variable part of date-weighted gain.
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.call.rec].append(i)
    rng = np.random.default_rng(931)
    null = np.zeros(999)
    movable = 0
    for idx in groups.values():
        n = len(idx)
        if len(set(signs[idx])) > 1:
            movable += n
        shifts = rng.integers(n, size=(len(null), 1))
        null += signs[idx][(np.arange(n)-shifts) % n] @ contrast[idx]
    tail = np.count_nonzero(null >= signs @ contrast - 1e-12)
    return movable, tail


def ceiling(m):
    # Gain for a signed addition a is 2*a*m - a**2, m = mean signed residual.
    a = np.clip(m, 0, .10)
    return 2*a*m - a*a


def summarize(train, rows, show, phase):
    tags = np.array([r.tag for r in rows])
    dates = list(dict.fromkeys(tags.tolist()))
    w = weights(tags)
    y = outcome(rows)
    s = np.array([r.sign for r in rows])
    p = predict(train, rows)
    q = p + .05*s
    motion = predict(train, rows, 10)
    loss = lambda a: (a-y)**2
    delta = loss(p)-loss(q)
    correct = np.where(s == 1, y, 1-y)
    net = np.stack([r.net for r in rows])
    before = vote(net[:, 0], net[:, 2])
    path = np.stack([r.path for r in rows])
    travel = vote(path[:, 6], path[:, 8])
    planted = vote(np.where(s == 1, .7, 1)*net[:, 6], np.where(s == -1, .7, 1)*net[:, 8])
    print("phase", phase, "tag n early early_first late_first right pre motion history timed gain")
    gains = []
    mixed = 0
    for tag in dates:
        mask = tags == tag
        early = mask & (s == 1)
        late = mask & (s == -1)
        mixed += int(early.any() and late.any())
        gains.append(delta[mask].mean())
        print(tag, mask.sum(), early.sum(), y[early].sum(), y[late].sum(),
              correct[mask].sum(), vote(0, s[mask]*(before[mask]-.5)).sum(),
              *(f"{a[mask].mean():.8f}" for a in (loss(motion), loss(p), loss(q), delta)))
    print("total", len(y), "early", sum(s == 1), "first", y.sum(),
          "right", correct.sum(), "ties", sum(y == .5), "mixed dates", mixed,
          "REC", len({r.call.rec for r in rows}), "links", dict(Counter(r.link for r in rows)))
    print("date mean", "right", w@correct, "constant", w@loss(.5), "motion", w@loss(motion),
          "history", w@loss(p), "timed", w@loss(q), "gain", w@delta,
          "improved", sum(delta > 0), "worse", sum(delta < 0))
    decisions = {r.call.line: (r.tag, r.sign, correct[i], delta[i]) for i, r in enumerate(rows)}
    if phase:
        return decisions
    boot = np.random.default_rng(931).choice(gains, size=(20000, len(gains))).mean(axis=1)
    deletion = (np.sum(gains)-np.array(gains))/(len(gains)-1)
    print("95% paired dates", np.quantile(boot, [.025, .975]),
          "omit", dict(zip(dates, deletion.tolist())))
    movable, tail = rotations(rows, s, .1*w*(y-p))
    print("rotatable", movable, "of", len(rows), "tail", tail, "/999",
          "plus_one", (1+tail)/1000)
    m = w @ (s*(y-p))
    separate = 0
    for side in (1, -1):
        mask = s == side
        mass = w[mask].sum()
        value = w[mask] @ (s*(y-p))[mask] / mass
        separate += mass * ceiling(value)
        print("side", side, "mass", mass, "signed residual", value)
    print("signed residual", m, "best saving", ceiling(m), "separate", separate)
    for key, label in [("prior", before), ("path", travel), ("planted", planted)]:
        wins = np.where(s == 1, label, 1-label)
        print(key, "right", wins.sum(), "date mean", w@wins, "changes", sum(label != y))
    print("plant gain", w@((p-planted)**2-(q-planted)**2))
    fresh = predict(train, rows, by_wearer=True)
    print("wearer held out", w@loss(fresh), w@loss(fresh+.05*s),
          "recipients", len({r.wearer for r in rows}))
    for label, mask in [
        ("not slowing", net[:, 2] >= net[:, 1]),
        ("other tag focal", np.array([r.link == "wearer" for r in rows])),
        ("no wearer mark in bin", np.array([r.features[-1] == 0 for r in rows])),
    ]:
        if mask.any():
            print(label, "n", mask.sum(), "dates", len(set(tags[mask])),
                  "right", correct[mask].sum(), "gain", weights(tags[mask])@delta[mask])
    if show:
        print("line tag g sign angle1 angle2 first history timed gain earlier_vote path_vote link")
        for i, r in enumerate(rows):
            print(r.call.line, r.tag, r.g, r.sign, *(f"{v:.10f}" for v in (
                r.net[6], r.net[8], y[i], p[i], q[i], delta[i], before[i], travel[i])), r.link)
    return decisions


def compare_grids(runs):
    first, second = runs
    common = sorted(first.keys() & second.keys())
    w = weights([first[i][0] for i in common])
    results = []
    for run in runs:
        _, signs, votes, gains = zip(*(run[i] for i in common))
        print("intersection", len(common), "correct", sum(votes),
              "by date", w@votes, "gain", w@gains)
        results.append((np.array(signs), np.array(votes), np.array(gains)))
    a, b = results
    assert (a[0] == -b[0]).all()
    print("right on both", sum(a[1]+b[1] == 2), "neither", sum(a[1]+b[1] == 0),
          "mean gain", w@((a[2]+b[2])/2))


def center(steps):
    """Quieter at +2 than +4 and at +3 than +1. Give each half a vote."""
    return .5 * (vote(steps[2], steps[4]) + vote(steps[3], steps[1]))


def aligned(tag, marks, sensor, show):
    fs, trace = sensor
    last = -100
    result = []
    counts = Counter()
    for a in marks:
        if a.focal != "0.0":
            continue
        t, gaps = a.time, a.gaps[:2]
        if len(gaps) < 2 or min(gaps) < Decimal(".01") or sum(gaps) > HALF:
            counts["opening"] += 1
            continue
        if any(b != a and abs(b.time-t) <= Decimal(".05") for b in marks):
            counts["competing"] += 1
            continue
        ticks = np.array([int((t+i)*Decimal(str(fs))) for i in range(-5, 6)])
        lo, mid, hi = ticks[0], ticks[5], ticks[-1]
        if t < 5 or mid >= len(trace) or not np.isfinite(trace[lo:mid+1]).all():
            counts["history"] += 1
            continue
        if t-last < 4:
            counts["overlap"] += 1
            continue
        last = t
        if hi >= len(trace) or not np.isfinite(trace[mid+1:hi+1]).all():
            counts["unknown"] += 1
            continue
        rot = Rotation.from_euler("ZYX", trace[lo:hi+1, :3] * [1, -1, 1])
        net = (rot[ticks[:-1]-lo].inv() * rot[ticks[1:]-lo]).magnitude()
        step = (rot[:-1].inv() * rot[1:]).magnitude()
        path = np.diff(np.r_[0., np.cumsum(step)][ticks-lo])
        scores = [center(x) for x in (net[5:], net[4::-1], path[5:], path[4::-1])]
        if show:
            print("aligned_row", a.line, tag, *scores)
        result.append(scores)
    assert len(result)+counts.total() == sum(a.focal == "0.0" for a in marks)
    print("aligned", tag, dict(counts), "n", len(result))
    if result:
        print("sums net pre path pre", tag, *np.sum(result, axis=0))
        return np.mean(result, axis=0)


def mirrors(dates):
    print("aligned means net pre path pre", np.mean(dates, axis=0))
    for index in (0, 2):
        margins = np.array([d[index]-d[index+1] for d in dates])
        omit = (margins.sum()-margins)/(len(margins)-1)
        boot = np.random.default_rng(931).choice(margins, (20000, len(dates))).mean(axis=1)
        print("net" if index == 0 else "path", "over mirror", margins.mean(),
              "omit", omit.min(), omit.max(), "95%", np.quantile(boot, [.025, .975]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("panel", choices=["dev", "later"])
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    later = args.panel == "later"
    tags = DEV + (LATER if later else [])
    calls = read_calls(args.root, tags)
    panels = [[], []]
    checks = []
    runs = []
    for tag in tags:
        sensor = sensors(args.root, tag)
        audit = links(tag, calls)
        if (tag in LATER) == later:
            day = aligned(tag, calls[tag], sensor, args.rows)
            if day is not None:
                checks.append(day)
        for phase, panel in enumerate(panels):
            panel.extend(trials(tag, calls, sensor, audit, phase))
    for phase, panel in enumerate(panels):
        train = [r for r in panel if r.tag in DEV]
        test = [r for r in panel if r.tag in LATER] if later else train
        p = summarize(train, test, args.rows, phase)
        runs.append(p)
    compare_grids(runs)
    mirrors(checks)


if __name__ == "__main__":
    main()

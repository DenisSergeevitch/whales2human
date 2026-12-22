"""T-186. Can an offbeat middle click predict when another whale tilts up?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Same date views and release buffers as entry_motion.py. Times in nanoseconds.
TAGS = {"106a": ("14", 30655), "114b": ("14", 23390), "119b": ("14", 31620),
        "061b": ("15", 26830), "078a": ("15", 35600), "085a": ("15", 34260),
        "090b": ("15", 32485), "103a": ("16", None)}
S, MS = 10**9, 10**6
TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
LO, HI = 200, 3900  # milliseconds


def checked(root, name):
    lines = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    hashes = {file: sha for sha, file in (line.split() for line in lines)}
    hashes[TABLE] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    hashes["S06/sw16_103aprh10.mat"] = "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Check release of {name}")
    return path


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    focal: bool
    count: int
    clicks: list
    end: int
    pulses: list
    clock: int

    def matches(self, other):
        a, b = self.clicks, other.clicks
        return (len(a) == self.count == other.count == len(b)
                and all(abs((x-y)-(u-v)) <= 2*MS
                        for x, y, u, v in zip(a[1:], a, b[1:], b)))


def annotations(root, tags):
    def ns(t):
        return round(float(t)*S)

    calls = defaultdict(list)
    wearers = defaultdict(list)
    with checked(root, TABLE).open(encoding="utf-8", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            if tag[:3] not in {t[:3] for t in tags}:
                continue
            focal = float(r["Focal"])
            if focal not in (0, 1) or (int(r["Whale"]) == 1) != bool(focal):
                raise ValueError(f"Role mismatch at row {i}")
            n, start = int(r["nClicks"]), ns(r["TsTo"])
            gaps = []
            for k in range(1, min(n, 41)):
                g = ns(r[f"ICI{k}"] or 0)
                if g <= 0:
                    break
                gaps.append(g)
            ipi = [float(r[f"IPI{k}"] or 0) for k in (1, 2, 3)]
            h, m, s = map(int, r["TagOnTime"].split(":"))
            c = Call(i, tag, r["REC"], bool(focal), n, list(accumulate(gaps, initial=start)),
                     start+ns(r["Duration"]), [x for x in ipi if x > 0],
                     (3600*h+60*m+s)*S + start)
            calls[tag].append(c)
            if focal:
                wearers[tag[:3]].append(c)
    disputed = {a.row for day in wearers.values() for a in day
                if any(a.tag != b.tag and a.matches(b) for b in day)}
    return calls, disputed


# Project each 12-second window on the same 36 sinusoid-plus-line models.
TIME = np.arange(-119, 1)/10
LINE = np.column_stack((np.ones(120), TIME))
FREQ = np.arange(15, 51)/100
BASIS = []
for f in FREQ:
    angle = 2*np.pi*f*TIME
    q, _ = np.linalg.qr(np.column_stack((LINE, np.sin(angle), np.cos(angle))))
    BASIS.append(q[:, 2:].T)
BASIS = np.array(BASIS)


def rhythm(p):
    residual = p - LINE @ np.linalg.lstsq(LINE, p, rcond=None)[0]
    power = np.sum((BASIS @ residual)**2, axis=1)
    k = power.argmax()
    return FREQ[k], power[k] / max(1e-20, residual @ residual)


@dataclass
class Case:
    tag: str
    rec: str
    row: int
    index: int
    shift: float
    features: list
    peak: int
    pulse: bool
    disputed: bool
    rising: bool


def select(root, tag, calls, disputed, details):
    year, release = TAGS[tag]
    path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    mat = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
    if mat["fs"] != 10:
        raise ValueError(tag)
    stop = (release-30)*10 if release else None
    pitch, depth = (np.asarray(mat[k][:stop], float) for k in ("pitch", "p"))
    marks = sorted((t, c.row) for c in calls for t in c.clicks)
    partial = [c for c in calls if len(c.clicks) < c.count]
    triples = [c for c in calls if len(c.clicks) >= 3]
    n = Counter(calls=len(calls), recs=len({c.rec for c in calls}), timed=len(marks),
                declared=sum(c.count for c in calls), partial=len(partial),
                focal=sum(c.focal for c in calls), disputed=sum(c.row in disputed for c in calls))

    def conflict(c, start, end, first, second):
        left = bisect_left(marks, (start-2*MS,))
        right = bisect_right(marks, (end, np.inf))
        if any(i != c.row for _, i in marks[left:right]):
            return True
        if any(x.row != c.row and x.clicks[-1] <= end and x.end >= start-2*MS for x in partial):
            return True
        for x in triples:
            a, b, z = x.clicks[:3]
            if (x.row != c.row and z <= end and abs(a-start) <= S and
                    max(abs(b-a-first), abs(z-b-second)) <= 2*MS):
                return True
        return False

    def make_case(c, k, offset):
        a, b, z = c.clicks[:3]
        d = (2*b-a-z)/(2*MS)
        t = a + offset*S
        history = [x for x in calls if t-10*S <= x.clicks[0] < t]
        focal = sum(x.focal for x in history)
        j = k + 10*offset
        p = pitch[j-119:j+1]
        shape = p.reshape(24, 5).mean(axis=1) - p.mean()
        features = [*shape, p[-1], *rhythm(p), depth[j], depth[j]-depth[j-20],
                    focal, len(history)-focal, (z-a)/MS, abs(d)]
        # Center of the earliest highest 3-sample mean, all three after the origin.
        future = pitch[j+1:j+41]
        peak = 100*(2 + int(np.argmax(future[:-2] + future[1:-1] + future[2:])))
        ref = [v for x in triples if x.focal and x.row not in disputed and x.clicks[2] < a
               for v in x.pulses]
        pulse = (len(ref) >= 9 and len(c.pulses) == 3 and
                 abs(np.median(ref)-np.median(c.pulses)) >= .3)
        return Case(tag, c.rec, c.row, k, d, features, peak, pulse,
                    any(x.row in disputed for x in history), p[-1] > p[-6])

    events = []
    ready = 0
    n["short"] = sum(not c.focal and len(c.clicks) < 3 for c in calls)
    for c in sorted((c for c in triples if not c.focal), key=lambda c: (c.clicks[2], c.row)):
        a, b, z = c.clicks[:3]
        k = z // (S//10)
        if not all(15*MS <= g <= 600*MS for g in (b-a, z-b)):
            reason = "gap"
        elif conflict(c, a, z, b-a, z-b):
            reason = "marks"
        elif (k < 180 or k+40 >= len(pitch) or
              not all(np.isfinite(v[k-180:k+41]).all() for v in (pitch, depth))):
            reason = "coverage"
        elif rhythm(pitch[k-119:k+1])[1] < .4:
            reason = "weak"
        elif z < ready:
            reason = "overlap"
        else:
            reason = "kept"
            events.append((make_case(c, k, 0), make_case(c, k, -6)))
            ready = z + 4*S
        n[reason] += 1
        if details:
            print("select", tag, c.row, reason)
    print("inventory", tag, dict(n), "kept_REC", len({x.rec for x, _ in events}))
    return events


def predict(cases, transfer):
    tags = np.array([e.tag for e in cases])
    x = np.array([e.features for e in cases])
    y = np.array([e.peak for e in cases])
    out = np.full(len(y), np.nan)
    for tag in (["103a"] if transfer else np.unique(tags)):
        test = tags == tag
        train = x[~test]
        sd = train.std(axis=0)
        ok = sd > 1e-12
        z = ((x-train.mean(axis=0))[:, ok])/sd[ok]
        m, intercept = z[~test], y[~test].mean()
        beta = np.linalg.solve(m.T @ m + 10*np.eye(m.shape[1]), m.T @ (y[~test]-intercept))
        out[test] = np.clip(intercept + z[test] @ beta, LO, HI)
    return [(e, h) for e, h in zip(cases, out) if np.isfinite(h)]


def score(label, pairs, primary=False, details=False):
    if not pairs:
        print(label, "no cases")
        return
    events, h = zip(*pairs)
    h = np.array(h)
    y = np.array([e.peak for e in events])
    d = np.array([e.shift for e in events])
    tags = np.array([e.tag for e in events])
    groups = {t: tags == t for t in dict.fromkeys(tags)}
    weights = np.array([1/(len(groups)*groups[t].sum()) for t in tags])
    forecasts = np.column_stack((h, h+d, h-d, np.full(len(h), 2050))).clip(LO, HI)
    errors = np.abs(forecasts-y[:, None])
    gain = errors[:, 0]-errors[:, 1]

    def summary(name, mask, means):
        print(name, "n", mask.sum(), "early/late", (d[mask] < 0).sum(), (d[mask] > 0).sum(),
              "history follow swap center", *(f"{m:.4f}" for m in means),
              f"gain {means[0]-means[1]:+.4f}", "win/tie", (gain[mask] > 0).sum(),
              (gain[mask] == 0).sum())

    if primary:
        for tag, m in groups.items():
            summary(tag, m, errors[m].mean(axis=0))
    summary(label, np.ones(len(h), bool), weights @ errors)
    if not primary:
        return
    if details:
        print("case tag REC row sample d_ms peak_ms history follow swap abs_history abs_follow gain pulse disputed rising")
        for i, e in enumerate(events):
            print("case", e.tag, e.rec, e.row, e.index, f"{e.shift:.7f}", e.peak,
                  *(f"{v:.8f}" for v in [*forecasts[i, :3], *errors[i, :2], gain[i]]),
                  int(e.pulse), int(e.disputed), int(e.rising))

    def loss(shift):
        return weights @ np.abs((h+shift).clip(LO, HI)-y)

    # Piecewise linear loss, including bends where forecasts reach the bounds.
    nz = d != 0
    bends = np.concatenate([((v-h)[nz]/d[nz]) for v in (LO, HI, y)])
    best, factor = min((loss(w*d), w) for w in np.unique(np.r_[0, 4, bends.clip(0, 4)]))
    print(f"hindsight factor {factor:.6f} loss {best:.4f} gain {loss(0)-best:+.4f}")
    print(f"shift bound {weights @ abs(d):.4f} perfect fallback gain {weights @ gain.clip(0):.4f}")
    daily = np.array([gain[m].mean() for m in groups.values()])
    flips = sum(np.dot(s, daily) >= daily.sum()-1e-9 for s in product((-1, 1), repeat=len(daily)))
    print("date flips", flips, "of", 2**len(daily))

    blocks = defaultdict(list)
    for i, e in enumerate(events):
        blocks[e.tag, e.rec].append(i)
    movable = [idx for idx in blocks.values() if np.ptp(d[idx]) > 0]
    rng = np.random.default_rng(620)
    decoys = []
    for _ in range(999):
        shifted = d.copy()
        for idx in movable:
            shifted[idx] = np.roll(d[idx], rng.integers(len(idx)))
        decoys.append(loss(shifted))
    print("rotations", sum(map(len, movable)), "movable in", len(movable), "blocks,",
          sum(v <= loss(d)+1e-9 for v in decoys), "of 999 as good,", f"mean {np.mean(decoys):.4f}")
    for name, keep in [("interior", lambda e: LO < e.peak < HI),
                       ("pulse", lambda e: e.pulse), ("rising", lambda e: e.rising),
                       ("not_rising", lambda e: not e.rising)]:
        score(name, [(e, p) for e, p in pairs if keep(e)])


def cross_check(pairs, calls, disputed, details):
    """Retrospective corroboration only. Never use full sequences to predict."""
    by_row = {c.row: c for day in calls.values() for c in day}
    for offset in (0, 30):
        kept = []
        counts = Counter()
        for e, pred in pairs:
            a = by_row[e.row]
            if a.count < 4 or len(a.clicks) != a.count:
                counts["short_or_incomplete"] += 1
                continue
            clock = a.clock + offset*S
            matches = [b for tag, group in calls.items() if tag[:3] == a.tag[:3] and tag != a.tag
                       for b in group if abs(clock-b.clock) <= 5*S and a.matches(b)]
            if len(matches) != 1:
                counts["multiple" if matches else "none"] += 1
                continue
            b, = matches
            if sum(abs(c.clock+offset*S-b.clock) <= 5*S and c.matches(b)
                   for c in calls[e.tag]) != 1:
                counts["multiple_back"] += 1
            elif not b.focal or b.row in disputed:
                counts["disputed" if b.focal else "nonfocal"] += 1
            else:
                start, middle, end = b.clicks[:3]
                other = (2*middle-start-end)/(2*MS)
                counts["same_sign" if np.sign(other) == np.sign(e.shift) else "changed"] += 1
                kept.append((e, pred))
                if details:
                    print("match", offset, e.tag, e.row, b.tag, b.row, e.shift, other,
                          "other_minus_here_ms", (b.clock-clock)/MS)
        print("counterpart", offset, dict(counts))
        score(f"matched-{offset}", kept)
        if not offset:
            # All supported cases are on one date. Move the cues within each REC.
            blocks = defaultdict(list)
            for i, (e, _) in enumerate(kept):
                blocks[e.tag, e.rec].append(i)
            d = np.array([e.shift for e, _ in kept])
            residual = np.array([e.peak-h for e, h in kept])
            for steps in product(*(range(len(idx)) for idx in blocks.values())):
                shifted = d.copy()
                for idx, step in zip(blocks.values(), steps):
                    shifted[idx] = np.roll(d[idx], step)
                h = np.array([p for _, p in kept])
                actual = (h+shifted).clip(LO, HI)-h
                gain = abs(residual) - abs(residual-actual)
                print("matched rotation", steps, "wins", (gain > 0).sum(), f"gain {gain.mean():.5f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--transfer", action="store_true", help="train on development, score 103a only")
    args = parser.parse_args()
    tags = [t for t in TAGS if args.transfer or t != "103a"]
    calls, disputed = annotations(args.root, tags)
    rows = [pair for t in tags for pair in select(args.root, t, calls[t], disputed, args.details)]
    cases, past = zip(*rows)
    pairs = predict(cases, args.transfer)
    score("transfer" if args.transfer else "development", pairs, primary=True, details=args.details)
    score("past", predict(past, args.transfer))
    score("undisputed", predict([e for e in cases if not e.disputed], args.transfer))
    if not args.transfer:
        cross_check(pairs, calls, disputed, args.details)
        for tag in tags:
            score("omit-"+tag, predict([e for e in cases if e.tag != tag], False))


if __name__ == "__main__":
    main()

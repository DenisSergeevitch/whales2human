"""T-644. Change in click spectra and the other tag wearer's next turn."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# T-244 start offsets in ms, Y minus X. Never use these for a sensor index.
PAIRS = {("119a", "119b"): -1870161, ("078a", "078c"): -2466838,
         ("090a", "090b"): -1449715, ("091a", "091b"): -2000202}
CAP = {"119a": 33440, "119b": 31590, "078a": 35570, "090b": 32455}
MARKS = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
META = "S58B/codamd.csv"
SPECTRA = "S182C/clickspec.csv"
DIGESTS = {
    MARKS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    META: "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    SPECTRA: "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
}
SEC = 10**9


def checked(root, path):
    with (root / path).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGESTS[path]:
            raise ValueError(f"Check release of {path}")
    return root / path


def ns(x):
    return round(Decimal(x) * SEC)


@dataclass(frozen=True)
class Mark:
    row: int
    tag: str
    start: int
    length: int
    gaps: tuple
    focal: str
    role: str
    key: str
    name: str

    @property
    def end(self):
        return self.start + sum(self.gaps)

    def complete(self):
        return (3 <= len(self.gaps) <= 40 and min(self.gaps) > 0
                and abs(sum(self.gaps) - self.length) <= 10**6)

    def matches(self, other):
        return len(self.gaps) == len(other.gaps) and all(
            abs(a-b) <= 2_000_000 for a, b in zip(self.gaps, other.gaps))


def read(root):
    calls = defaultdict(list)
    tags = {t for pair in PAIRS for t in pair} | {"078b"}
    with checked(root, MARKS).open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if tag not in tags:
                continue
            n = int(r["nClicks"])
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, n)) if n <= 41 else ()
            calls[tag].append(Mark(i, tag, ns(r["TsTo"]), ns(r["Duration"]), gaps,
                                   r["Focal"], r["Whale"], r["codaNUM2018"], r["Name"]))
    with checked(root, META).open(newline="") as f:
        meta = {r["codanum"]: r for r in csv.DictReader(f)}
    clicks = defaultdict(dict)
    with checked(root, SPECTRA).open(newline="") as f:
        reader = csv.reader(f)
        hz = np.array(next(reader)[2:], float)
        band = (hz >= 1000) & (hz < 10000)
        for key, index, *values in reader:
            i = int(index)
            if i in clicks[key]:
                raise ValueError(f"Duplicate click {key} {i}")
            v = np.array(values, float)[band]
            clicks[key][i] = (np.average(hz[band], weights=v) / 1000
                              if np.isfinite(v).all() and min(v) >= 0 and v.sum() else np.nan)
    return calls, meta, clicks


def candidates(calls, meta, clicks, x, y, offset, rows):
    peers = defaultdict(list)
    for a in calls[x]:
        for b in calls[y]:
            if (abs(b.start-a.start-offset*10**6) <= 1.5*SEC
                    and a.complete() and b.complete() and a.matches(b)):
                peers[a].append(b)
                peers[b].append(a)
    claimed = [c for tag in calls if tag[:3] == x[:3] for c in calls[tag]
               if c.focal == "1.0" or c.role == "1"]
    for a in claimed:
        if a.tag not in (x, y):
            continue
        md, centers = meta.get(a.key), clicks[a.key]
        if not a.complete() or a.focal != "1.0" or a.role != "1":
            reason = "invalid"
        elif any(a.tag != v.tag and a.matches(v) for v in claimed):
            reason = "disputed"
        elif not peers[a]:
            reason = "unlinked"
        elif len(peers[a]) != 1 or len(peers[peers[a][0]]) != 1:
            reason = "ambiguous"
        else:
            b = peers[a][0]
            if b.focal != "0.0" or b.role in ("", "1"):
                reason = "role"
            elif max(sum(a.gaps), sum(b.gaps)) >= 5*SEC:
                reason = "long"
            elif (not md or md["focal"] != "True" or not a.name or md["whale"] != a.name
                  or abs(ns(md["Duration"]) - sum(a.gaps)) > 10**6):
                reason = "metadata"
            elif (set(centers) != set(range(1, len(a.gaps)+2))
                  or not all(map(math.isfinite, centers.values()))):
                reason = "spectrum"
            else:
                v = np.array([centers[k] for k in sorted(centers)])
                overlaps = any(c != u and c.start <= u.end and c.start+c.length >= u.start
                               for u in (a, b) for c in calls[u.tag])
                yield "linked", (a, b, v, overlaps)
                continue
        if rows:
            print("skip", a.row, reason)
        yield reason, None


def sensors(root, tag):
    year = "14" if tag.startswith("119") else "15"
    path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    m = loadmat(path, variable_names=["p", "pitch", "head", "fs"], squeeze_me=True)
    if m["fs"] != 10:
        raise ValueError("Expected 10 Hz")
    stop = CAP[tag]*10 if tag in CAP else len(m["p"])-300
    return np.array([m[k][:stop] for k in ("p", "pitch", "head")])


def movement(c, seq, signals, lag, target, shift):
    # A hypothetical sensor offset changes no timestamp in the mark history.
    i = (c.end + shift) // (SEC // 10) - lag*10
    depth, pitch, head = signals
    if i < 109 or i+50 >= len(depth) or not np.isfinite(signals[:, i-109:i+51]).all():
        return None

    def axis(j):
        p, h = pitch[j-9:j+1], head[j-9:j+1]
        v = np.array([np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)]).sum(1)
        return v / np.linalg.norm(v)

    def turn(j):
        dot = axis(j) @ axis(j-50)
        return math.log1p(math.degrees(math.acos(np.clip(dot, -1, 1))))

    t = c.end - lag*SEC
    count = sum(u != c and t-30*SEC < u.end <= t for u in seq)
    x = [depth[i], pitch[i], depth[i]-depth[i-50], turn(i), turn(i-50), count]
    return x, turn(i+50) if target else None


@dataclass
class Case:
    a: Mark
    b: Mark
    overlap: bool
    now: tuple
    before: tuple


def build(root, rows, correction):
    calls, meta, clicks = read(root)
    cases = []
    for (x, y), offset in PAIRS.items():
        traces = {tag: sensors(root, tag) for tag in (x, y)}
        counts = Counter()
        for reason, link in candidates(calls, meta, clicks, x, y, offset, rows):
            if not link:
                counts[reason] += 1
                continue
            a, b, v, overlaps = link
            samples = []
            for lag in (0, 10):
                src = movement(a, calls[a.tag], traces[a.tag], lag, False,
                               correction.get(a.tag, 0))
                dst = movement(b, calls[b.tag], traces[b.tag], lag, True,
                               correction.get(b.tag, 0))
                if src is None or dst is None:
                    break
                xa, xb = src[0], dst[0]
                glide = abs(v[:2].mean() - v[-2:].mean())
                features = xb + xa + [abs(xa[0]-xb[0]), v.mean(), len(v),
                                      sum(a.gaps)/SEC, a.gaps[0]/SEC, glide]
                samples.append((features, dst[1]))
            if len(samples) == 2:
                counts["scored"] += 1
                cases.append(Case(a, b, overlaps, *samples))
            else:
                counts["coverage"] += 1
                if rows:
                    print("skip", a.row, "coverage")
        print("inventory", x, y, counts.total(), dict(counts))
    return sorted(cases, key=lambda c: (c.a.tag, c.a.end))


def predict(x, y, groups):
    pred = np.zeros((len(y), 3))
    pred[:, 0] = x[:, 3]
    slopes = []
    for day in np.unique(groups):
        test = groups == day
        train = x[~test]
        use = np.ptp(train, axis=0) > 0
        z = (x[:, use] - train[:, use].mean(0)) / train[:, use].std(0)
        mu = y[~test].mean()
        for k in (1, 2):
            design = z[:, :-1] if k == 1 and use[-1] else z
            u = design[~test]
            beta = np.linalg.solve(u.T @ u + 10*np.eye(u.shape[1]), u.T @ (y[~test]-mu))
            pred[test, k] = mu + design[test] @ beta
        slopes.append(beta[-1]/train[:, -1].std() if use[-1] else 0)
    return pred, slopes


def averages(groups, loss):
    return np.array([loss[groups == d].mean(0) for d in np.unique(groups)])


def report(cases, label, rows=False):
    data = [c.before if label == "before" else c.now for c in cases]
    x, y = map(np.array, zip(*data))
    groups = np.array([c.a.tag[:3] for c in cases])
    pred, slopes = predict(x, y, groups)
    loss = (pred - y[:, None])**2
    table = averages(groups, loss)
    for d, e, slope in zip(np.unique(groups), table, slopes):
        idx = groups == d
        print(label, d, sum(idx), *e, "slope", slope, "better", sum(loss[idx, 2]<loss[idx, 1]))
    print(label, "equal dates", len(y), *table.mean(0))
    if rows:
        print("columns A B A_tag B_tag overlap glide_kHz log_turn repeat context glide SE_repeat SE_context SE_glide")
        for c, v, f, e in zip(cases, y, pred, loss):
            print("case", c.a.row, c.b.row, c.a.tag, c.b.tag, int(c.overlap),
                  *[f"{u:.12f}" for u in (c.now[0][-1], v, *f, *e)])
    # Post hoc sensitivity to extrapolation outside the range of a turn.
    bounded = pred.clip(0, math.log1p(180))
    print("bounded", label, "outside", *(pred != bounded).sum(0),
          "errors", *averages(groups, (bounded-y[:, None])**2).mean(0))
    if label != "primary":
        return
    rng = np.random.default_rng(244)
    tags = np.array([c.a.tag for c in cases])
    blocks = [np.where(tags == t)[0] for t in np.unique(tags)]
    better = 0
    fake = x.copy()
    for _ in range(999):
        for idx in blocks:
            fake[idx, -1] = np.roll(x[idx, -1], rng.integers(len(idx)))
        f, _ = predict(fake, y, groups)
        better += averages(groups, (f[:, 2]-y)**2).mean() <= table[:, 2].mean()
    print("rotations at least as good", better, "/ 999")


def windows(cases):
    """Post hoc counts. Use a single local clock per pair, whichever tag called."""
    separated = []
    for (x, y), offset in PAIRS.items():
        links = [(c.a if c.a.tag == x else c.b, c)
                 for c in cases if c.a.tag in (x, y)]
        links.sort(key=lambda t: t[0].end)
        bouts = clicks = 0
        previous = kept = -100 * SEC
        for anchor, c in links:
            clicks += len(anchor.gaps)+1
            if anchor.end - previous > 30 * SEC:
                bouts += 1
            previous = anchor.end
            if anchor.end - kept >= 6 * SEC:
                separated.append(c)
                kept = anchor.end
        residuals = []
        for u, c in links:
            other = c.b if c.a == u else c.a
            residuals.append(abs((other.start-u.start)/10**6 - offset))
        print("sample", x, len(links), "clicks", clicks, "bouts", bouts,
              "max offset residual ms", max(residuals))
    report(separated, "separated")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--clock", choices=["091a", "091b"],
                        help="post hoc #488 alternative: 091a +11.27 s or 091b -11.27 s")
    args = parser.parse_args()
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        DIGESTS.setdefault(name, sha)
    changes = {"091a": 11_270_000_000, "091b": -11_270_000_000}
    correction = {args.clock: changes[args.clock]} if args.clock else {}
    cases = build(args.data, args.rows, correction)
    if correction:
        print("sensor offset in ns", correction)
        report(cases, "clock", args.rows)
        return
    report(cases, "primary", args.rows)
    windows(cases)
    report(cases, "before")
    report([c for c in cases if not c.overlap], "no_overlap")
    for day in sorted({c.a.tag[:3] for c in cases}):
        report([c for c in cases if c.a.tag[:3] != day], "drop_" + day)


if __name__ == "__main__":
    main()

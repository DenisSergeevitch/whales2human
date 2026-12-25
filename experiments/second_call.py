import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat

ROOT = Path(sys.argv[1])
S = 10**9
TAGS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                [30655, 23390, 31620, 26830, 35600, 34260, 32485]))
Call = namedtuple("Call", "t line role gaps clicks end")
Trial = namedtuple("Trial", "tag rec lines x cue placebo clean y")


def verified(name):
    manifest = Path(__file__).with_name("inputs.sha256")
    path = ROOT / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if f"{digest}  {name}" not in manifest.read_text().splitlines():
        raise ValueError(name)
    return path


def sensor(tag):
    year = 14 if tag.startswith("1") else 15
    path = verified(f"S06/sw{year}_{tag}prh10.mat")
    d = loadmat(path, variable_names=["p", "pitch", "A", "fs"], squeeze_me=True)
    assert d["fs"] == 10
    return np.column_stack((d["p"], d["pitch"], d["A"]))


def conflict(call, calls, cutoff):
    return any(other != call and abs(t-call.t) <= S//100 and t <= cutoff
               for other in calls for t in other.clicks)


def trials():
    records = defaultdict(list)
    peers = defaultdict(list)
    with verified("S01/sperm-whale-dialogues.csv").open() as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            rec = r["REC"]
            tag = rec[2:6]
            if tag[:3] not in {v[:3] for v in TAGS}:
                continue
            gaps = tuple(round(float(r[f"ICI{i}"])*S) for i in range(1, int(r["nClicks"])))
            assert all(g > 0 for g in gaps)
            if tag not in TAGS:
                peers[tag[:3], len(gaps)].append(gaps)
                continue
            t = round(float(r["TsTo"])*S)
            clicks = tuple(accumulate(gaps, initial=t))
            records[rec].append(Call(t, line, int(r["Whale"]), gaps, clicks, clicks[-1]))
    for tag, release in TAGS.items():
        m = sensor(tag)
        counts = Counter()
        for rec, calls in sorted(records.items()):
            if rec[2:6] != tag:
                continue
            calls.sort()
            counts.update(records=1, calls=len(calls), clicks=sum(len(c.clicks) for c in calls))
            for i, b in enumerate(calls):
                if b.role != 1:
                    continue
                counts["B"] += 1
                if not i or calls[i-1].role != 2:
                    counts["no A"] += 1
                    continue
                a = calls[i-1]
                lag = (b.t-a.end)/S
                k = b.t*10//S-10
                if len(a.gaps) < 3:
                    counts["short"] += 1
                elif lag < .5 or lag > 5:
                    counts["early" if lag < .5 else "late"] += 1
                elif any(c.end >= b.t for c in calls[:i]):
                    counts["ongoing"] += 1
                elif any(conflict(c, calls, b.t) for c in (a, b)):
                    counts["conflict"] += 1
                elif (b.t >= (release-30)*S or k < 20 or k >= len(m)
                      or not np.isfinite(m[k-20:k+1]).all()):
                    counts["motion"] += 1
                else:
                    past = [c for c in calls[:i] if b.t-c.t <= 30*S]
                    own = [c for c in past if c.role == 1]
                    n = sum(c.role == 2 for c in past)
                    age = (b.t-own[-1].t)/S if own else 30
                    interval = (own[-1].t-own[-2].t)/S if len(own) >= 2 else 30
                    rms = np.sqrt(np.mean(np.diff(m[k-20:k+1, 2:], axis=0)**2))
                    x = [lag, sum(a.gaps)/S, len(a.clicks), len(own), n,
                         len(past)-n-len(own), age, interval,
                         len(own[-1].clicks) if own else 0,
                         sum(own[-1].gaps)/S if own else 0,
                         *m[k, :2], *(m[k, :2]-m[k-20, :2]), rms]
                    g = a.gaps
                    cue = np.log(g[-1]/np.median(g[:-1]))
                    placebo = np.log(g[0]/np.median(g[1:]))
                    c = next((v for v in calls[i+1:] if v.role == 1), None)
                    y = None
                    clean = False
                    if c is None:
                        counts["missing"] += 1
                    elif c.t-b.t > 10*S:
                        counts["beyond"] += 1
                    elif c.t <= b.end:
                        counts["overlap"] += 1
                    elif conflict(c, calls, c.t+S//100):
                        counts["target conflict"] += 1
                    else:
                        y = int(c.t-b.t <= 3*S)
                        counts["prompt" if y else "delayed"] += 1
                        clean = not any(max((abs(u-v) for u, v in zip(p, h.gaps)), default=0) <= S//500
                                        for h in (a, b, c) for p in peers[tag[:3], len(h.gaps)])
                    yield Trial(tag, rec, (a.line, b.line, c.line if c else 0),
                                x, cue, placebo, clean, y)
        print(tag, dict(counts))


rows = list(trials())
tags = np.array([r.tag for r in rows])
y = np.array([r.y if r.y is not None else -1 for r in rows])
x = np.array([r.x for r in rows])
cue = np.array([r.cue for r in rows])
dates = np.unique(tags[y >= 0])


def score(extra=None, keep=True, detail=False):
    features = x if extra is None else np.column_stack((x, extra))
    losses = []
    for tag in dates:
        train = keep & (tags != tag) & (y >= 0)
        test = keep & (tags == tag)
        known = test & (y >= 0)
        if not known.any():
            continue
        z = features[train]
        sd = z.std(axis=0)
        z = (features-z.mean(axis=0))/np.where(sd > 1e-12, sd, 1)
        mean = y[train].mean()
        beta = np.linalg.solve(z[train].T @ z[train]+10*np.eye(z.shape[1]),
                               z[train].T @ (y[train]-mean))
        pred = np.clip(mean+z @ beta, 0, 1)
        losses.append(np.mean((pred[known]-y[known])**2))
        if detail:
            print(tag, "loss", losses[-1], "last slope", beta[-1])
            for j in np.flatnonzero(test):
                print("trial", *rows[j].lines, y[j], round(pred[j], 5),
                      round(cue[j], 4), "miss" if y[j] >= 0 and (pred[j] >= .5) != y[j] else "-")
    return np.array(losses)


base = score(detail=True)
full = score(cue, detail=True)
gain = base-full
print("base full gain", base.mean(), full.mean(), gain.mean(), gain)
rng = np.random.default_rng(707)
print("bootstrap", np.quantile(rng.choice(gain, (10000, len(gain))).mean(axis=1), [.025, .975]))
for tag in dates:
    print("without", tag, (score(keep=tags != tag)-score(cue, tags != tag)).mean())
clean = np.array([r.clean for r in rows])
print("screen", Counter(tags[clean]), (score(keep=clean)-score(cue, clean)).mean())
print("opening", (base-score([r.placebo for r in rows])).mean())
groups = defaultdict(list)
for j in np.flatnonzero(y >= 0):
    groups[rows[j].rec].append(j)
print("REC sizes", Counter(map(len, groups.values())))
null = []
for _ in range(199):
    shifted = cue.copy()
    for group in groups.values():
        if len(group) > 1:
            shifted[group] = np.roll(cue[group], rng.integers(1, len(group)))
    null.append((base-score(shifted)).mean())
print("shift median p95 >= observed", np.quantile(null, [.5, .95]), sum(null >= gain.mean()))
print("post-score diagnostics")
print("cue positive, outcome", Counter(zip((cue > 0).tolist(), y.tolist())))
scored = [r.lines for r in rows if r.y is not None]
print("reused B", len({b for a, b, c in scored} & {c for a, b, c in scored}))
print("largest cues", sorted((r.cue, r.lines) for r in rows if r.y is not None)[-2:])

"""Reconstruct marked B-A-B opportunities at A's third click."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import log
from itertools import accumulate
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

CALLS = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {CALLS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
        "clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}
# Same one-tag-per-development-date views and release limits as #132.
TAGS = {"106a": ("14", 30655), "114b": ("14", 23390), "119b": ("14", 31620),
        "061b": ("15", 26830), "078a": ("15", 35600), "085a": ("15", 34260),
        "090b": ("15", 32485)}
S = 10**9
MS = S//1000


def checked(p, digest):
    if sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check release of {p.name}")
    return p


def table(root, name):
    with checked(root/name, HASH[name]).open(newline="") as f:
        yield from csv.DictReader(f)


def motion(folder, tag):
    manifest = Path(__file__).resolve().parents[1]/"inputs.sha256"
    digests = {Path(p).name: h for h, p in (x.split() for x in manifest.read_text().splitlines())}
    yy, end = TAGS[tag]
    p = folder/f"sw{yy}_{tag}prh10.mat"
    m = loadmat(checked(p, digests[p.name]), variable_names=["fs", "p", "pitch"], squeeze_me=True)
    assert m["fs"] == 10
    return np.column_stack((m["p"], m["pitch"]))[:(end-30)*10]


def peaks(folder):
    result = defaultdict(dict)
    for row in table(folder, "clickspec.csv"):
        key, i = row.pop("codanum"), int(row.pop("clicknum"))
        assert i not in result[key]
        bins = [(float(hz), float(power)) for hz, power in row.items()
                if 1000 <= float(hz) < 10000]
        hz, v = zip(*sorted(bins))
        assert len(hz) == 38
        valid = np.isfinite(v).all() and min(v) > 0
        result[key][i] = hz[np.argmax(v)] if valid else None
    return result


@dataclass
class Call:
    line: int
    key: str
    tag: str
    start: int
    focal: bool
    valid: bool
    gaps: tuple
    count: int
    name: str
    ident: str

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def third(self):
        return self.start + sum(self.gaps[:2]) if len(self.gaps) >= 2 else None

    @property
    def tempo(self):
        return log((self.third - self.start)/S)


def inputs(folder):
    meta = {r["codanum"]: r for r in table(folder, "codamd.csv") if r["focal"] == "True"}
    work, focal, spec = defaultdict(list), defaultdict(list), peaks(folder)
    for line, r in enumerate(table(folder, CALLS), 2):
        tag = r["Tag"][2:]
        if tag[:3] not in {k[:3] for k in TAGS}:
            continue
        n = int(float(r["nClicks"]))
        gaps = []
        for i in range(1, min(n, 41)):
            gap = round(float(r[f"ICI{i}"] or 0) * S)
            if gap <= 0:
                break
            gaps.append(gap)
        b = r["Focal"] == "1.0"
        valid = r["Focal"] in ("0.0", "1.0") and (int(r["Whale"]) == 1) == b
        c = Call(line, r["codaNUM2018"], tag, round(float(r["TsTo"])*S),
                 b, valid, tuple(gaps), n, r["Name"], r["IDN"])
        if b:
            focal[tag[:3], n].append(c)
        if tag in TAGS:
            work[tag, r["REC"]].append(c)

    def verify(b):
        if not b.valid or len(b.gaps) != b.count - 1:
            return "timing"
        if any(c.tag != b.tag and len(c.gaps) == len(b.gaps)
               and all(abs(x-y) <= 2*MS for x, y in zip(c.gaps, b.gaps))
               for c in focal[b.tag[:3], b.count]):
            return "disputed"
        m = meta.get(b.key)
        if (not m or not m["whale"] or m["whale"] != b.name
                or b.ident in ("", "0", "9999")
                or abs(round(float(m["Duration"])*S) - sum(b.gaps)) > MS):
            return "credit"
        f = spec[b.key]
        if sorted(f) != list(range(1, b.count+1)) or not all(f.values()):
            return "spectrum"
        return ""

    return work, verify, spec


def select(folder, sensor):
    work, verify, spec = inputs(folder)
    events = []
    flow = defaultdict(Counter)
    counts = Counter()

    def change(a, b):
        return abs(log(spec[b.key][1]/spec[a.key][a.count]))

    for tag in TAGS:
        x = motion(sensor, tag)
        n = flow[tag]
        # Post hoc quality audit only. Do not select or refit the planned sample here.
        marks = [(t, c.line) for (d, _), cs in work.items() if d == tag for c in cs
                 for t in accumulate(c.gaps, initial=c.start)]
        for (day, rec), calls in sorted(work.items()):
            if tag != day:
                continue
            calls.sort(key=lambda c: (c.start, c.line))
            bs = [c for c in calls if c.focal]
            counts.update(recordings=1, calls=len(calls), clicks=sum(c.count for c in calls),
                          focal=len(bs))
            for j, b in enumerate(bs):
                reason = verify(b)
                if reason or not b.third:
                    n["prior_"+(reason or "short")] += 1
                    continue
                q = bs[j+1] if j+1 < len(bs) else None
                # Never skip the next wearer start in search of a usable one.
                candidates = [c for c in calls if not c.focal and c.third
                              and b.end < c.start and c.third <= b.end+30*S
                              and (not q or c.start < q.start)]
                if not candidates:
                    n["no_prefix"] += 1
                    continue
                a = min(candidates, key=lambda c: (c.third, c.line))
                now = a.third
                if q and q.start <= now:
                    n["underway"] += 1
                    continue
                if (now-b.end < 300*MS or not a.valid or
                        any(c != a and a.start <= c.start <= now for c in calls)):
                    n["ambiguous_prefix"] += 1
                    continue
                k = (now-1)//(S//10)
                if k < 20 or k >= len(x) or not np.isfinite(x[k-20:k+1]).all():
                    n["sensor"] += 1
                    continue
                if not q or q.start > now+10*S:
                    n["no_followup"] += 1
                    continue
                reason = verify(q)
                if reason or q.name != b.name:
                    n["next_"+(reason or "identity")] += 1
                    continue

                prior = [c for c in calls if a.start-30*S <= c.start < a.start]
                other = [c.tempo for c in prior if not c.focal and c.third and c.third < a.start]
                b0 = bs[j-1] if j else None
                rev = (change(b0, b) if b0 and not verify(b0) and b0.end < b.start
                       and b0.name == b.name else None)
                history = [change(h, i) for h, i in zip(bs[:j-1], bs[1:j])
                           if h.end < i.start and i.end < b.start and not verify(h)
                           and not verify(i) and h.name == i.name == b.name]
                own = [log(spec[b.key][b.count]), b.tempo, log(sum(b.gaps)/S), b.count,
                       log((now-b.end)/S), sum(c.focal for c in prior),
                       median(history) if history else 0, bool(history),
                       *x[k], *(x[k] - x[k-20])]
                context = [*own, len(other), median(other) if other else 0, a.tempo]
                endpoints = [(b.end, b.line), (q.start, q.line)]
                endpoints.extend((t, a.line) for t in accumulate(a.gaps[:2], initial=a.start))
                conflict = any(abs(t-u) <= 2*MS and line != other_line
                               for t, line in endpoints for u, other_line in marks)
                events.append(dict(conflict=conflict, tag=tag, rec=rec, lines=(b.line, a.line, q.line),
                                   a=a.tempo, b=b.tempo, y=change(b, q), reverse=rev,
                                   clean=q.start-now >= S//4 and len(a.gaps)==a.count-1
                                   and q.start > a.end, own=own, context=context))
                n["kept"] += 1

    assert counts["focal"] == sum(sum(c.values()) for c in flow.values())
    print("inputs", dict(counts))
    for k, v in flow.items():
        print(k, dict(v))
    print("flow", dict(sum(flow.values(), Counter())))
    return events


MODELS = ("mean", "own", "context", "contrast", "sham")


def ridge(x, y, train):
    u, v = x[train], y[train]
    mean = u.mean(axis=0)
    scale = u.std(axis=0)
    z = (x - mean)/np.where(scale > 1e-10, scale, 1)
    m = z[train]
    beta = np.linalg.solve(m.T@m + 10*np.eye(x.shape[1]), m.T@(v - v.mean()))
    return (v.mean()+z[~train]@beta).clip(min=0), beta[-1]


def score(rows, name, key="y", omit=None, details=False):
    data = [r for r in rows if r["tag"] != omit and r[key] is not None]
    tags = np.array([r["tag"] for r in data])
    days = sorted(set(tags))
    if len(days) < 2:
        print(name, "insufficient dates", len(data))
        return
    y = np.array([r[key] for r in data])
    own = np.array([r["own"] for r in data])
    full = np.array([r["context"] for r in data])
    a, b = [np.array([r[c] for r in data]) for c in ("a", "b")]
    groups = defaultdict(list)
    for i, r in enumerate(data):
        groups[r["tag"], r["rec"]].append(i)
    sham = a.copy()
    for idx in groups.values():
        sham[idx] = np.roll(a[idx], 1)
    models = [own, full, np.column_stack((full, abs(a-b))), np.column_stack((full, abs(sham-b)))]
    pred = np.zeros((len(data), len(MODELS)))
    betas = []
    per_day = []
    for day in days:
        train = tags != day
        pred[~train, 0] = y[train].mean()
        for i, m in enumerate(models, 1):
            values, beta = ridge(m, y, train)
            pred[~train, i] = values
            if i == 3:
                betas.append(beta)
        mse = ((y[~train, None] - pred[~train])**2).mean(axis=0)
        if name == "full":
            print(day, (~train).sum(), mse.round(7), "beta", round(betas[-1], 6))
        per_day.append(mse)
    avg = np.mean(per_day, axis=0)
    print(name, len(data), len(days), "MSE", avg.round(7), "gain", round(avg[2]-avg[3], 8),
          "relative", round(1-avg[3]/avg[2], 5), "beta", round(np.mean(betas), 6))
    if name in ("full", "posthoc-clear"):
        delta = (pred[:, 2]-y)**2 - (pred[:, 3]-y)**2
        print("wins losses ties", (delta>0).sum(), (delta<0).sum(), (delta==0).sum())
        print("recordings", len(groups), "singletons", sum(len(g)==1 for g in groups.values()))
        indices = range(len(data)) if details else [np.argmin(delta), np.argmax(delta)]
        for i in indices:
            print("case" if name == "full" else "clear-case", *data[i]["lines"], "outcome", y[i], "pred", *pred[i])


def run(rows, details):
    print("order", MODELS)
    score(rows, "full", details=details)
    for day in TAGS:
        score(rows, "omit-"+day, omit=day)
    freq = Counter((r["tag"],r["rec"]) for r in rows)
    score([r for r in rows if freq[r["tag"],r["rec"]] > 1], "movable")
    score([r for r in rows if r["clean"]], "delayed+separate")
    score(rows, "reverse", key="reverse")
    score([r for r in rows if r["reverse"] is not None], "forward-on-reversible")
    # Post hoc checks only. Greedy disjoint triples and a smaller model
    # for the possibility that the larger models overfit these dates.
    seen, separate = set(), []
    for r in rows:
        if seen.isdisjoint(r["lines"]):
            separate.append(r)
            seen.update(r["lines"])
    score(separate, "posthoc-disjoint")
    print("posthoc conflicts", [r["lines"] for r in rows if r["conflict"]])
    score([r for r in rows if not r["conflict"]], "posthoc-clear", details=details)
    tags = np.array([r["tag"] for r in rows])
    y = np.array([r["y"] for r in rows])
    z = np.array([[abs(r["a"]-r["b"])] for r in rows])
    errors = []
    for t in sorted(set(tags)):
        p, _ = ridge(z, y, tags != t)
        errors.append(((p - y[tags == t])**2).mean())
    print("posthoc-mean-plus-contrast", np.mean(errors), "same bin", (y==0).sum())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("sensor", type=Path)
    cli.add_argument("--details", action="store_true")
    args = cli.parse_args()
    run(select(args.folder, args.sensor), args.details)

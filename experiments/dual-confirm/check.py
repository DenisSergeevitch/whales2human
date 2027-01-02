"""Two-receiver timing audit. Only the two cleared BLE dates enter."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
from hashlib import file_digest, sha256
from pathlib import Path
import sys

import numpy as np
import pyarrow.parquet as pq

DAYS = ("20191111", "20191112")
A, B = "BLE2018-384", "BLE2019-705"
CLICK = {A: "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
         B: "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8"}
QUALITY = {A: "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a",
           B: "3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627"}
STREAMS = {
    ("384", DAYS[0]): "2be9b67b6c24f724f24ba40ad83d468b0bd216ea3a0b2e133d4ac90a6e8d22cb",
    ("705", DAYS[0]): "08c0f576b6b8ba6d51dcba647fe040b2296ec7a7bdcd763441c6550642d1e56c",
    ("384", DAYS[1]): "aa75092c4e3d941de50c9680a5552a9167c04061d621aa669280e4166d2acf1a",
    ("705", DAYS[1]): "468704be8f6ab45dad35bf628b2729196309475cf6306e55386ca1295c5587f6",
}
HEADERS = "89fcb1272dd838f3373f7334a06ee39adb2970f955eeb6b7d2342184886a7283"
SEARCH = "98acf0974a75acd101a05336997099adfbda3ff633b9faf7dd8514a8d47df44e"
PACE = "f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4"
KIND = "fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82"
SOURCE = Path("experiments/whale-minutes")
ANGLE = np.cos(np.deg2rad(6))


def pin(path, value):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != value:
        raise ValueError(path.name)
    return data.decode()


def module(path, digest, stop):
    ns = {"__name__": path.stem, "__file__": str(path)}
    code = pin(path, digest).split(stop)[0]
    exec(compile(code, path.name, "exec"), ns)
    return ns


def table(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    return csv.DictReader(gzip.decompress(data).decode().splitlines())


def schedule(folder):
    inventory = module(folder/"headers.py", HEADERS, 'if __name__ == "__main__"')["inventory"]
    other = {(r["recorder"], r["day"]) for r in csv.DictReader(pin(SOURCE/"days.csv", KIND).splitlines())
             if r["kind"] == "other"}
    valid, spans = {}, defaultdict(dict)
    for name in (A, B):
        rows = table(SOURCE/"recordings"/(name+".csv.gz"), QUALITY[name])
        valid[name] = {r["recording"] for r in rows if r["fit"] and float(r["fit"]) >= 70
                       and (name, r["recording"][:8]) not in other}
        for d in DAYS:
            ident = name[-3:]
            durations, digest = inventory(folder, ident, d)
            assert digest == STREAMS[ident, d]
            for stamp, samples in durations.items():
                ts = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
                start = (ts-datetime(2019, 11, 11)).total_seconds() - 51*(name == A)
                spans[name][stamp] = (start, start + samples/16000)
    pairs = {}
    for d in DAYS:
        n = qa = qb = 0
        for a, (sa, ea) in spans[A].items():
            if a[:8] != d:
                continue
            for b, (sb, eb) in spans[B].items():
                start, end = max(sa, sb, 0.), min(ea, eb, 172800.)
                if end-start < 60:
                    continue
                n += 1
                if a in valid[A]:
                    qa += 1
                    if b in valid[B]:
                        qb += 1
                        assert a not in pairs and b not in [v[0] for v in pairs.values()]
                        pairs[a] = (b, start-sa, end-sa, sa-sb)
        print(d, "joint / A quality / both", n, qa, qb)
    return pairs


def recordings(folder, name, keys):
    path = folder/(name+".parquet")
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != CLICK[name]:
            raise ValueError(path.name)
    assert all(k[:8] in DAYS for k in keys)
    cols = ["recording", "second", "bearing", "height", "loud", "echo", "whale"]
    t = pq.read_table(path, columns=cols, filters=[("recording", "in", list(keys))])
    records = np.array(t.column(0).to_pylist())
    values = [z.to_numpy() for z in t.columns[1:]]
    values[0] = values[0].astype(float)
    for k in sorted(keys):
        ix = np.flatnonzero(records == k)
        if not len(ix):
            continue
        ix = ix[np.argsort(values[0][ix], kind="stable")]
        yield k, tuple(v[ix] for v in values)


def queries(source, search, unit):
    t, bearing, height, level, echo, whale = source
    direction = unit(bearing, height)
    runs = search(t, direction, level, echo)
    member = np.zeros(len(t), bool)
    for run in runs:
        member[run] = True
    out = []
    for run in runs:
        m = direction[run].sum(0)
        mid = np.median(level[run])
        like = ((direction @ (m/np.linalg.norm(m)) >= ANGLE) & (level >= mid-8) & ~member)
        if np.sum(like & (t >= t[run[0]]-3) & (t <= t[run[-1]]+3)) <= (16 if mid >= 20 else 8):
            out.append(run)
    return out, len(runs)


def lock(folder, pairs, core):
    pace = table(SOURCE/"whales"/(A+".csv.gz"), PACE)
    tracks = defaultdict(set)
    for r in pace:
        if r["recording"] in pairs and r["steady"] and r["uneven"]:
            if int(r["steady"]) >= 60 and .5 <= float(r["uneven"]) < 10:
                tracks[r["recording"]].add(int(r["whale"]))
    frozen = {}
    counts = {d: np.zeros(5, int) for d in DAYS}
    for k, source in recordings(folder, A, pairs):
        b, left, right, offset = pairs[k]
        runs, nr = queries(source, core["search"], core["unit"])
        t, _, _, level, echo, whale = source
        inside = lambda j: t[j[0]] >= left+38 and t[j[-1]] <= right-38
        used = {j for r in runs for j in r}
        trials = []
        for q in runs:
            if not inside(q):
                continue
            med = np.median(np.diff(t[q]))
            options = []
            for w in sorted(tracks[k]):
                pool = np.flatnonzero((whale == w) & ~echo)
                for i in range(len(pool)-len(q)+1):
                    s = pool[i:i+len(q)]
                    if not inside(s) or not used.isdisjoint(s):
                        continue
                    ratio = np.median(np.diff(t[s])) / med
                    diff = abs(np.median(level[q])-np.median(level[s]))
                    if .8 <= ratio <= 1.2 and diff <= 4:
                        options.append(((abs(np.log(ratio)), diff, t[s[0]], w), s))
            trial = [(t[q]+offset, np.median(level[q]))]
            if options:
                _, chosen = min(options, key=lambda pair: pair[0])
                used.update(chosen)
                trial.append((t[chosen]+offset, np.median(level[chosen])))
            trials.append(trial)
        counts[k[:8]] += [1, nr, len(runs), len(trials), sum(len(v) == 2 for v in trials)]
        frozen[b] = trials
    for d, nums in counts.items():
        print(d, "A represented / runs / quiet / with coverage / matched", *nums, flush=True)
    return frozen

def background(source, unit, want_echo):
    t, bearing, height, level, echo, _ = source
    mask = (echo == want_echo) & (level >= 6) & np.isfinite(bearing) & np.isfinite(height)
    return t[mask], level[mask], unit(bearing[mask], height[mask]), np.zeros(sum(mask), bool)


def add(bg, stamps):
    t, level, directions, marked = bg
    times = np.r_[t, stamps]
    sort = times.argsort(kind="stable")
    u = np.vstack((directions, np.tile([1., 0., 0.], (len(stamps), 1))))
    return (times[sort], np.r_[level, np.full(len(stamps), 20.)][sort],
            u[sort], np.r_[marked, np.ones(len(stamps), bool)][sort])


def confirm(bg, q, loud, radius):
    t, level, directions, marked = bg
    count, exact = 0, False
    for j in range(t.searchsorted(q[0]-radius), t.searchsorted(q[0]+radius, side="right")):
        wanted = t[j] + (q[1:]-q[0])
        if j+1 == len(t):
            continue
        right = np.clip(t.searchsorted(wanted), j+1, len(t)-1)
        left = np.maximum(right-1, j+1)
        indices = np.where(abs(t[left]-wanted) <= abs(t[right]-wanted), left, right)
        if np.any(abs(t[indices]-wanted) > .010):
            continue
        ix = np.r_[j, indices]
        if min(np.diff(t[ix])) <= 0 or abs(np.median(level[ix])-loud) > 8:
            continue
        vec = directions[ix]
        m = vec.sum(axis=0)
        if np.linalg.norm(m) > 0 and min(vec @ (m/np.linalg.norm(m))) >= ANGLE:
            count += 1
            exact = bool(marked[ix].all())
    return min(count, 2), int(count == 1 and exact)


def planted(bg, center, n, radius):
    gaps = np.r_[np.full(n-2, .12), .18]
    jitter = .3+.003*(-1.)**np.arange(n)
    q = center+np.r_[0., gaps.cumsum()]
    pos = q+jitter
    neg = center+np.r_[0., gaps[::-1].cumsum()]+jitter
    scenes = [bg, add(bg, pos), add(bg, np.delete(pos, n//2)), add(bg, neg)]
    return [confirm(s, q, 20., radius) for s in scenes]


def evaluate(folder, pairs, locked, unit):
    calibration = defaultdict(list)
    scored = defaultdict(Counter)
    stats = {d: np.zeros(3, int) for d in DAYS}
    spans = {b: (a[:8], .5*(start+end)+offset) for a, (b, start, end, offset) in pairs.items()}
    for b, source in recordings(folder, B, spans):
        day, center = spans[b]
        direct, echo = [background(source, unit, z) for z in (False, True)]
        trials = locked.get(b, [])
        stats[day] += [1, len(trials), sum(len(z) == 2 for z in trials)]
        for r in (1, 8):
            for n in (5, 8):
                calibration[day, n, r].append(planted(direct, center, n, r))
            for row in trials:
                for k, (q, loud) in enumerate(row):
                    for name, bg, shift in [("confirm", direct, 0.), ("echo", echo, 0.),
                                            ("early", direct, -30.), ("late", direct, 30.)]:
                        result, _ = confirm(bg, q+shift, loud, r)
                        if not k:
                            scored[day, r, "all", name][result] += 1
                        if len(row) == 2:
                            scored[day, r, ("paired", "hunt")[k], name][result] += 1
    for d in DAYS:
        print(d, "B represented / queries / pairs", *stats[d])
    print("natural: day radius set comparison missed unique ambiguous")
    for key in sorted(scored):
        print(*key, *(scored[key][i] for i in range(3)))
    print("calibration: day length radius pairs | unique/ambiguous for background injected drop reverse | exact")
    ok = True
    for key in sorted(calibration):
        rows = calibration[key]
        z = np.array(rows)
        outcomes = z[:, :, 0]
        exact = z[:, 1, 1].sum()
        print(*key, len(rows), *(f"{sum(s==1)}/{sum(s==2)}" for s in outcomes.T), exact)
        ok &= exact >= .9*len(rows) and all(sum(outcomes[:, j] == 1) <= .05*len(rows) for j in (0, 2, 3))
    data = True
    for d in DAYS:
        n = stats[d][2]
        if n < 5:
            data = False
            continue
        for r in (1, 8):
            found = scored[d, r, "paired", "confirm"][1]
            rival = max(scored[d, r, "paired", k][1] for k in ("echo", "late", "early"))
            rival = max(rival, scored[d, r, "hunt", "confirm"][1])
            data &= (found >= .6*n and found-rival >= .2*n) if r == 1 else found > rival
    print("calibration supported", bool(ok and len(calibration) == 8), "natural supported", bool(data))


def main(folder):
    core = module(folder/"codas.py", SEARCH, "def one(")
    empty = (np.empty(0), np.empty(0), np.empty((0, 3)), np.empty(0, bool))
    for n in (5, 8):
        for r in (1, 8):
            assert planted(empty, 100., n, r) == [(0, 0), (1, 1), (0, 0), (0, 0)]
    pairs = schedule(folder)
    if pairs:
        frozen = lock(folder, pairs, core)
        evaluate(folder, pairs, frozen, core["unit"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main(Path(sys.argv[1]))

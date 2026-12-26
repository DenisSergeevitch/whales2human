"""Second reconstruction. Run python3 -I experiments/delayed-roles/check.py INPUT_DIR.

Enumerate a complete tick grid per recorder and solve the penalized likelihood
equations. O adds any opening to B. L adds two recent role flags to C.
The May check needs xlrd and reads durations directly from FLAC STREAMINFO.
"""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import root
from scipy.special import expit
from scipy.stats import binom

TRAIN = "106a 114b 119a 061b 078a 085a 090b".split()
TEST = "091a 097a 100a 103a 115b 133a 134a".split()
SEC, STEP = 1_000_000, 200_000
HERE = Path("experiments")
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BOUNDS = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def verified(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Input changed: {path.name}")
    return path


def micros(x):
    return round(float(x)*SEC)


def sources(folder, options):
    limits = verified(HERE/"behaviour-labels/deployments.csv", BOUNDS)
    with limits.open() as f:
        bounds = {r["tag"][-4:]: (micros(r["on_whale_s"]), micros(r["off_whale_s"]))
                  for r in csv.DictReader(f)}
    data = verified(folder/"S19A/dswp-2014-2016-retagged-maor-2025.csv", S19)
    calls = defaultdict(list)
    with data.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"][2:]
            if tag not in TRAIN + TEST:
                continue
            start = micros(r["TsTo"])
            if not bounds[tag][0] <= start < bounds[tag][1]:
                continue
            assert r["Focal"] in {"0.0", "1.0"}
            times = [start]
            for j in range(1, min(40, int(r["nClicks"]))):
                gap = float(r[f"ICI{j}"] or 0)
                if not gap > 0:
                    break
                times.append(times[-1] + micros(gap))
            pulses = [float(r[f"IPI{j+1}"] or 0) for j in range(len(times))]
            ipi = [micros(x) if 0 < x < 20 else 0 for x in pulses]
            calls[tag].append((start, int(float(r["Focal"])), times, ipi))
    for tag in TRAIN + TEST:
        yield tag, schedule(calls[tag], bounds[tag][1], options[tag])


def schedule(rows, end, options=None):
    # Generate the entire clock. Search only already revealed starts for the anchor.
    rows.sort(key=lambda row: row[0])
    starts = np.array([r[0] for r in rows], dtype=np.int64)
    roles = np.array([r[1] for r in rows], dtype=bool)
    w, o = starts[roles], starts[~roles]
    click = sorted((x, p) for _, _, times, ipis in rows for x, p in zip(times, ipis, strict=True))
    times = np.array([x for x, _ in click], dtype=np.int64)
    t = np.arange(0, end - STEP + 1, STEP, dtype=np.int64)
    hi = w.searchsorted(t-SEC, side="right")
    lo = w.searchsorted(t-8*SEC)
    t, k, lo = (v[hi > lo] for v in (t, hi, lo))
    age = t-w[k-1]
    gap = np.diff(w, prepend=w[0]-10*SEC)[k-1]
    known_o = o.searchsorted(t-SEC, "right") - o.searchsorted(t-8*SEC)
    h = np.column_stack([np.ones(len(t)), np.eye(14)[np.minimum((age-SEC)//500000, 13)],
                         np.minimum(gap, 10*SEC)/(10*SEC), (k > 1) & (abs(age-gap) <= 500000),
                         np.minimum(k-lo, 5), np.minimum(known_o, 5)])
    y = (w.searchsorted(t+STEP, "right") > w.searchsorted(t, "right")).astype(int)

    def bands(a):
        return a.searchsorted(t[None, :] - STEP*np.array([[0], [1], [4], [5]]), "right")

    a, b, c, d = bands(times)
    e, f, g, j = bands(starts)
    base = np.column_stack([h, np.minimum(a-b, 5), np.minimum(b-c, 5), np.minimum(c-d, 5),
                            b > c, e > f, g > j])
    # Twice the median avoids rounding an even-sample half unit.
    seen, refs = [], [None]
    for _, own, _, ipi in rows:
        if own:
            if ipi[0]:
                seen.append(ipi[0])
            refs.append(int(2*median(seen)) if len(seen) >= 3 else None)
    info = np.zeros((len(t), 3))
    split = np.zeros((len(t), 3))
    role = np.zeros((len(t), 2))
    for i, n in enumerate(k):
        ref = refs[n]
        if options is not None:
            pulse_subsets(options, i, t[i], ref, click[c[i]:b[i]], rows[g[i]:f[i]])
        if ref is not None:
            valid = [p for _, p in click[c[i]:b[i]] if p]
            info[i] = min(5, len(valid)), min(5, sum(abs(2*p-ref) > 200000 for p in valid)), 1
        for _, own, _, pulses in rows[g[i]:f[i]]:
            p = pulses[0]
            category = 2 if not p or ref is None else int(abs(2*p-ref) <= 200000)
            split[i, category] = 1
            role[i, 1-own] = 1
    assert np.array_equal(split.any(1), f > g)
    B = np.column_stack([base, info])
    return y, dict(C=base, A=np.column_stack([base, f > g]), B=B,
                   P=np.column_stack([B, split]), R=np.column_stack([B, role]),
                   O=np.column_stack([B, f > g]), L=np.column_stack([base, role]))


def train(data):
    y = np.concatenate([data[t][0] for t in TRAIN])
    for name in data[TRAIN[0]][1]:
        x = np.vstack([data[t][1][name] for t in TRAIN])
        penalty = np.eye(x.shape[1])
        penalty[0, 0] = 0

        def equations(theta):
            p = expit(x @ theta)
            return x.T @ (p-y) + penalty @ theta, (x.T * (p*(1-p))) @ x + penalty

        fit = root(equations, np.zeros(len(penalty)), method="lm", jac=True, tol=1e-12)
        assert fit.success and np.max(abs(fit.fun)) < 1e-7
        print("last slopes", name, fit.x[-3:])
        yield name, fit.x


def boundary_check():
    # At 1 s, the mark at .8 s is exactly old enough for the cue band.
    # The mark at 1.2 s counts as a hit once. Only the hidden role varies.
    def make(focal):
        return schedule([(t, role, [t], [3000000]) for t, role in
                         [(0, 1), (800000, focal), (1200000, 1)]], 1400000)

    y, a = make(0)
    z, b = make(1)
    assert list(y) == list(z) == [1, 0]
    assert a["A"][0, -1] == 1
    assert all(np.array_equal(a[name], b[name]) for name in ("C", "A", "B", "P", "O"))
    assert not np.array_equal(a["R"], b["R"])


def compare(batch, weights, pairs):
    y = np.concatenate([a for a, _ in batch])
    losses = {}
    for name in set("".join(pairs)):
        z = np.vstack([x[name] for _, x in batch]) @ weights[name]
        losses[name] = np.logaddexp(0, (1-2*y)*z).mean()
    flags = np.vstack([np.column_stack([x["A"][:, -1], x["P"][:, -3:], x["R"][:, -2:]])
                       for _, x in batch])
    return len(y), y.sum(), flags.sum(0).astype(int), (y @ flags).astype(int), np.array(
        [1000*(losses[a]-losses[b]) for a, b in pairs])


def may(folder):
    import xlrd
    pins = {}
    for file in ["inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"]:
        for line in (HERE/file).read_text().splitlines():
            sha, path = line.split()
            if path.startswith("S04/") or file == "sensor-shape.sha256":
                pins[Path(path).name] = sha
    for name, digest in sorted(pins.items()):
        if not name.endswith(".xls"):
            continue
        book = verified(folder/"S04"/name, digest)
        sheet = xlrd.open_workbook(str(book)).sheet_by_index(0)
        if book.stem in {"sw140b_Coda_"+k for k in ("19","21","26","27")} | {"sw143a_Coda_8"}:
            continue
        if set(sheet.col_values(1)[1:]) - {0, 1}:
            continue
        audio = book.with_suffix(".flac")
        with verified(audio, pins[audio.name]).open("rb") as stream:
            head = stream.read(26)
        assert head[:4] == b"fLaC" and head[4] & 127 == 0
        bits = int.from_bytes(head[18:26], "big")
        frames, rate = bits % (1 << 36), bits >> 44
        assert rate == 60000 and frames > 0
        calls = []
        for i in range(1, sheet.nrows):
            seq = [micros(x) for x in sheet.row_values(i)[4:] if x != ""]
            calls.append((seq[0], int(sheet.cell_value(i, 1)), seq, [0]*len(seq)))
        yield book.stem, schedule(calls, frames*SEC//rate)


def pulse_subsets(options, i, t, ref, clicks, starts):
    """Keep every occurrence of a pulse, even when values repeat."""
    from collections import Counter
    from itertools import combinations

    def kind(p):
        return 2 if not p or ref is None else int(abs(2*p - ref) <= 200000)

    m, k = len(clicks), len(starts)
    if not 0 < k < m:
        return
    classes = [kind(p) for _, p in clicks]
    counts = Counter(tuple(int(j in choice) for j in range(3))
                     for choice in combinations(classes, k))
    if len(counts) > 1:
        options.append((i, int(t), m, k, counts))


def subset_scores(data, weights, options):
    """Average loss using the fitted P coefficients. The refits are separate."""
    for tag in TRAIN + TEST:
        y, x = data[tag]
        soft = x["P"][:, -3:].copy()
        for i, _, _, _, counts in options[tag]:
            assert tuple(soft[i]) in counts
            soft[i] = np.average(list(counts), axis=0, weights=list(counts.values()))
        x["M"] = np.column_stack([x["B"], soft])
        x["T"] = np.column_stack([x["M"], x["P"][:, -3:]])
    extra = {t: (y, {key: x[key] for key in ("M","T")}) for t, (y,x) in data.items()}
    weights.update(train(extra))
    print("V varies: clocks, hits, assignment loss minus P (all, positive), BM, MT")
    totals = []
    for tag in TEST:
        y, x = data[tag]
        coefs = weights["P"]
        actual = x["P"] @ coefs
        difference = np.zeros(len(y))
        hits = 0
        for i, t, m, k, counts in options[tag]:
            v = x["P"][i, -3:]
            alt = actual[i] + (np.array(list(counts)) - v) @ coefs[-3:]
            loss = np.logaddexp(0, (1-2*y[i])*alt)
            difference[i] = (np.average(loss, weights=list(counts.values()))
                             - np.logaddexp(0, (1-2*y[i])*actual[i]))
            if y[i]:
                hits += 1
                print("positive", tag, t, m, k, v.astype(int), dict(counts), difference[i])
        gains = compare([data[tag]], weights, ["BM","MT"])[-1]
        values = np.array([1000*difference.mean(), 1000*(y @ difference)/len(y), *gains])
        print(tag, len(options[tag]), hits, values)
        totals.append(values)
    print("mean by date", np.mean(totals, axis=0))


def report(folder):
    boundary_check()
    options = defaultdict(list)
    data = dict(sources(folder, options))
    weights = dict(train(data))
    subset_scores(data, weights, options)
    pairs = ["BP", "CA", "BR", "OP"]
    print("n hits, flags and hits [any different similar unknown wearer other], gains", pairs)
    results = []
    for tag in TRAIN + TEST:
        result = compare([data[tag]], weights, pairs)
        print(tag, *result)
        if tag in TEST:
            results.append(result[-1])
    for label, tags in (("train", TRAIN), ("test", TEST)):
        print(label, "totals", *compare([data[t] for t in tags], weights, pairs)[:4])
    scores = np.array(results)
    print("mean", scores.mean(0), "positive", (scores > 0).sum(0))
    print("worst omission", (scores.sum(0)-scores.max(0))/6)
    p = binom.sf((scores[:, :3] > 0).sum(0)-1, 7, .5)
    order = p.argsort()
    adjusted = np.minimum(1, np.maximum.accumulate(p[order]*[3, 2, 1]))
    print("Holm BP CA BR", adjusted[order.argsort()])
    draws = np.indices((7,)*7, dtype=np.int8).reshape(7, -1)
    for pair, values in zip(pairs, scores.T):
        print(pair, "one-sided sign", binom.sf((values > 0).sum()-1, 7, .5),
              "all date resamples", np.quantile(values[draws].mean(0), [.025, .975]))
    if (folder/"S04").is_dir():
        clips = dict(may(folder))
        assert len(clips) == 17
        print("May: CA and C to C + roles")
        for tag, batch in clips.items():
            print(tag, *compare([batch], weights, ["CA","CL"]))
        for prefix in ["sw140", "sw143"]:
            batch = [v for k, v in clips.items() if k.startswith(prefix)]
            print(prefix, *compare(batch, weights, ["CA","CL"]))


if __name__ == "__main__":
    report(Path(sys.argv[1]))

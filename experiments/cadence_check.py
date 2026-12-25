"""Rebuild the cadence grid starting from coda ends and raw MAT slices."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.io import loadmat

from .deep_cadence import FILES


def read(path, tag):
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            if r.get("Tag", r["REC"][:6]) != "sw"+tag:
                continue
            k = int(r["nClicks"])
            u = float(r["TsTo"])
            stop = u+sum(float(r[f"ICI{j}"]) for j in range(1, k))
            yield stop, int(r["Whale"]), i, u, k


def check(root, name, log):
    tag = name[5:9]
    extra = root/"dswp-2014-2016-retagged-maor-2025.csv"
    file = extra if tag == "103a" else root/"sperm-whale-dialogues.csv"
    data = list(read(file, tag))
    marks = [r for r in data if r[1] > 1]
    src = loadmat(root/name, squeeze_me=True, variable_names=["fs", "pitch", "p"])
    hz = src["fs"]
    p = src["p"]
    def z(i):
        return median(p[i-4:i+1])
    end = len(p)
    while end >= 5 and z(end-1) <= 10:
        end -= 1
    if tag == "061b":
        end = min(end, 268000)
    def history(t):
        i = int(t*hz)
        j = i-int(10*hz)
        d = z(i)
        speed = (d-z(i-int(30*hz)))/30
        def pitch(k):
            return np.degrees(median(src["pitch"][k-4:k+1]))
        counts = Counter(w == 1 for u, w, *_ in data if t-30 < u <= t)
        return d, (d-z(j))/10, speed, pitch(i), pitch(i)-pitch(j), counts[True], counts[False]
    # Enumerate candidate decisions forward from each individual nonwearer.
    candidates = {int(t) for u, *_ in marks for t in (np.ceil(u/10)*10+np.arange(0, 30, 10))
                  if t >= 40 and (t+60)*hz < end}
    eligible = [t for t in sorted(candidates)
                if z(int(t*hz)) >= 50 and -.1 <= history(t)[2] <= .3]
    assert eligible == sorted(log)
    print(tag, "marked candidate times, retained", len(candidates), len(eligible))
    if not eligible:
        return
    controls = {t: history(t) for t in range(40, max(eligible)-179, 10)
                if z(int(t*hz)) >= 50}
    def rise(t):
        d = z(int(t*hz))
        return int(any(z(k) <= d-10 for k in range(int(t*hz)+1, int((t+60)*hz)+1)))
    outcomes = {t: rise(t) for t in controls}
    scales = (100, .3, .3, 15, 15, 3, 5)
    ipi = []
    with extra.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["Tag"] != "sw"+tag or int(r["nClicks"]) > 41:
                continue
            n = int(r["nClicks"])
            if any(float(r[f"ICI{k}"]) <= 0 for k in range(1, n)):
                continue
            v = [float(r[f"IPI{k}"]) for k in range(1, n+1)
                 if r[f"IPI{k}"] and float(r[f"IPI{k}"]) > 0]
            if len(v) >= 3:
                ipi.append((float(r["TsTo"]), n, median(v[:3])))
    errors = []
    residual = []
    for t in eligible:
        x = history(t)
        pred = []
        for width in (5, 7):
            def distance(j):
                return sum(((x[k]-controls[j][k])/scales[k])**2 for k in range(width))
            times = sorted((j for j in controls if j+180 <= t), key=distance)
            chosen = []
            for j in times:
                if all(abs(j-h) >= 60 for h in chosen):
                    chosen.append(j)
                    if len(chosen) == 12:
                        break
            assert len(chosen) >= 4
            pred.append((sum(outcomes[h] for h in chosen)+1)/(len(chosen)+2))
        motion, b = pred
        recent = [r for r in marks if t-30 < r[0] <= t]
        dif = Counter()
        for u, w, *_ in recent:
            dif[w] += 1 if u > t-15 else -1
        flag = sum(dif.values()) >= 2
        one = max(dif.values()) >= 2
        only = one and len(dif) == 1
        y = rise(t)
        _, _, obs, a, own, change, *_ = log[t]
        assert (y, x[-1], x[-2], sum(dif.values())) == tuple(map(int, (obs, a, own, change)))
        assert np.allclose(pred, np.array(log[t][-2:], float), rtol=0, atol=6e-8)
        errors.append([y, flag, one, only, (motion-y)**2, (b-y)**2,
                       *((min(1, b+.15*f)-y)**2 for f in (flag, one, only))])
        if flag:
            residual.append(y-b)
            pulses = {}
            for _, role, _, u, n in recent:
                values = [v for a, k, v in ipi if k == n and abs(a-u) <= .001]
                if len(values) == 1:
                    pulses.setdefault(role, []).append(values[0])
            desc = [(w, len(zs), round(median(zs), 4)) for w, zs in sorted(pulses.items())]
            print("flag", t, "rise", y, "change by role", dict(dif), "IPI", desc)
    result = np.array(errors)
    print("rises, flags", result[:, :4].sum(0), "cued rises", result[:, 0]@result[:, 1:4])
    print("scores motion, context, pooled, any, alone", result[:, 4:].mean(0))
    k = max(0, np.mean(residual))
    print("best common increment before clipping", k, "gain", k*k*len(residual)/len(errors))


def main(root, path):
    groups = {}
    for line in path.read_text().splitlines():
        if line.startswith("tag "):
            key = line.split()[1]
            groups[key] = {}
        if line.startswith("trial "):
            row = line.split()[1:]
            groups[key][int(row[0])] = row
    for name, digest in FILES.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest
    for name in FILES:
        if name.endswith(".mat"):
            check(root, name, groups[name[5:9]])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

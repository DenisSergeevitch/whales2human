"""Drop the same offsets around both real and reflected pairs of starts."""
import csv
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
V = runpy.run_path(str(HERE/"verify.py"))
K = np.arange(-100, 101)
W = np.hanning(201)/100
C = np.sqrt(2)*np.exp(2j*np.pi*.2*K/10)
X = np.column_stack([np.ones(201), C.real, C.imag])
RADIUS = [-1, 0, 1, 2]  # -1 uses the entire signal


def score(y, weights):
    gram = X.T@(weights[:, None]*X)
    if np.linalg.eigvalsh(gram)[0] < .01:
        return None
    b = np.linalg.solve(gram, X.T@(weights[:, None]*y))
    s = np.sqrt(weights[:, None])
    other = np.linalg.lstsq(X*s, y*s, rcond=None)[0]
    assert abs(b-other).max() < 1e-9
    # Each row contains four sets of one or two three-axis sensor readings.
    z = ((b[1]-1j*b[2])/np.sqrt(2)).reshape(4, -1, 3)
    d = np.linalg.norm(z, axis=2, keepdims=True)
    u = z/np.where(d < 1e-12, np.inf, d)
    return (u[0]*u[1].conj()-u[2]*u[3].conj()).real.sum(axis=1)


def compare(t, offsets, samples, masks):
    n = len(t)*(len(t)-1)//2
    accepted = np.zeros(len(masks), int)
    values = np.zeros((len(masks), 2, samples.shape[1]//3))
    for i, j in combinations(range(len(t)), 2):
        centres = np.array([t[i], t[j], t[0]+t[-1]-t[j], t[0]+t[-1]-t[i]])
        idx = centres[:, None]+offsets
        block = samples[idx].transpose(1, 0, 2).reshape(len(offsets), -1)
        full = score(block, W)
        for k, mask in enumerate(masks):
            v = full if mask is None else score(block, W*(~mask[idx].any(axis=0)))
            if v is not None:
                accepted[k] += 1
                values[k, 0] += full
                values[k, 1] += v
    return n, accepted, values/n


def artificial():
    x = np.arange(-100, 601)/10
    for name, phi in [("steady", lambda t:t/5), ("linear", lambda t:t*(150+t)/1000),
                     ("symmetric", lambda t:t/5+np.sin(t*np.pi/25)/np.pi)]:
        t = np.searchsorted(phi(x+.05), np.arange(11), side="right")
        y = np.outer(np.cos(2*np.pi*phi(x)), [1., 0., 0.])
        mask = np.zeros(len(x), bool)
        mask[t[:, None]+np.arange(-1, 2)] = True
        n, keep, q = compare(t, K, y, [mask])
        y[mask] += np.array([200., -900., 117.])
        check = compare(t, K, y, [mask])[-1]
        d = q[0, 1, 0]
        assert abs(d-check[0, 1, 0]) < 1e-12
        assert (d > .5 if name == "linear" else abs(d) < 1e-9)
        print(name, f"{keep[0]}/{n}", V["fmt"]([q[0, 0, 0], d, check[0, 1, 0]]))


def marks(file):
    out = {t:set() for t in V["TAGS"]}
    with file.open() as src:
        for row in csv.DictReader(src):
            tag = row["Tag"][-4:]
            if tag not in out:
                continue
            t = Decimal(row["TsTo"])
            for k in range(min(max(1, int(row["nClicks"])), 41)):
                if k:
                    gap = Decimal(row[f"ICI{k}"] or 0)
                    if gap <= 0:
                        break
                    t += gap
                out[tag].add(int(10*t+Decimal(".5")))
    return out


def evaluate(file, records, limit, marked):
    mat = loadmat(file, variable_names=["A", "M", "fs"], squeeze_me=True)
    assert mat["fs"] == 10
    data = np.column_stack([mat["A"], mat["M"]])
    flag = np.zeros(len(data), bool)
    flag[[t for t in marked if 0 <= t < len(data)]] = True
    masks = [None]+[np.convolve(flag, np.ones(2*k+1), mode="same") > 0 for k in [0, 1, 2]]
    for role, cases in enumerate(records):
        for case in cases:
            if not case.wear:
                continue
            t = case.ticks
            assert limit[0]*10 <= t[0]-270 and t[-1]+270 < limit[1]*10
            n, keep, q = compare(t, K, data, masks)
            assert np.max(abs(q[0, 1]-case.original[2:])) < 1e-9
            yield role, n, keep, q


def show(results):
    fmt = V["fmt"]
    for role, label in enumerate(["wearer", "other"]):
        print(label, "samples dates kept/possible weight unmasked A masked A unmasked M masked M")
        for k, h in enumerate(RADIUS):
            days = []
            total = count = 0
            for t, records in results.items():
                bouts = []
                for r, n, keep, q in records:
                    if role == r:
                        total += n
                        count += keep[k]
                        bouts.append(np.r_[keep[k]/n, q[k].T.ravel()])
                days.append(np.mean(bouts, axis=0))
            y = np.array(days)
            if h == 1:
                for t, v in zip(results, y):
                    print(t, fmt(v))
            print(h, len(days), f"{count}/{total}", fmt(y.mean(axis=0)))
            print("A sign reference and omissions", V["tail"](y[:, 2]), V["leave"](y[:, 2]))


if __name__ == "__main__":
    artificial()
    source, directory = map(Path, sys.argv[1:])
    files, limits = V["catalog"](source, directory)
    _, scenes = V["read"](source)
    pulses = marks(source)
    results = {}
    for tag in V["TAGS"]:
        rows = V["cases"](tag, files[tag], scenes, limits[tag])
        if min(sum(c.wear for c in seq) for seq in rows) >= 2:
            results[tag] = list(evaluate(files[tag], rows, limits[tag], pulses[tag]))
    show(results)

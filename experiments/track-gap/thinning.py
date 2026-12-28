"""Independent paired forecast check and exact count-matched controls."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DEV = {"ble384", "ble705"}
TEST = set("ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532".split())


def setup(name, which, site):
    with (HERE.parent/name).open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r['deployment'] in which]
    dep = np.array([r['deployment'] for r in rows])
    y, r, a, start, end = np.array([[q[k] for q in rows] for k in
                                    ('depth', 'range', 'bearing', 'first', 'last')], float)
    a = np.deg2rad(a)
    file = np.array([q['file'] for q in rows])
    day = np.array([d+f[:8] for d, f in zip(dep, file)])
    ts = np.array([np.datetime64(f[:4]+'-'+f[4:6]+'-'+f[6:11]+':'+f[11:13]+':'+f[13:]).astype('int64')
                   for f in file])
    groups = np.array([d[:3] if site else d for d in dep])
    z = np.empty(len(rows))
    for g in set(groups):
        m = groups == g
        dummies = np.equal.outer(dep[m], np.unique(dep[m]))
        X = np.column_stack((dummies, r[m]/1000, (r[m]/1000)**2, np.sin(a[m]), np.cos(a[m])))
        Q = np.linalg.qr(X)[0]
        res = y[m] - Q@(Q.T@y[m])
        z[m] = res/res.std()
    matrix = defaultdict(list)
    u = 2.5/(1-2.5/1500)
    length = u*(end-start+1)
    slack = np.where(r-.5 > length, length/np.cos(.5*np.arcsin(
        np.clip(length/np.maximum(r-.5, .01), 0, 1))), 2*length)
    slack += .5 + 2*r*np.sin(np.deg2rad(.025))
    pts = r*np.exp(1j*a)
    for d in sorted(which):
        ix = np.where(dep==d)[0]
        gap = (ts+start)[ix, None]-(ts+end)[ix]
        sep = abs(pts[ix, None]-pts[ix])
        j, i = np.where((gap >= 60) & (gap < 2700) & (sep > 2.5*gap+300))
        keep = sep[j, i] > u*(gap[j, i]+1)+slack[ix[i]]+slack[ix[j]]+300
        cell = (gap[j, i]<720).astype(int) + 2*(file[ix[j]]==file[ix[i]])
        for h, k, flag, c in zip(ix[j], ix[i], keep, cell):
            matrix[h].append((z[k], flag, c))
    return matrix, z, day


def moments(cues, strata):
    groups = defaultdict(list)
    total = sum(k for x,k,c in cues)
    for x, k, c in cues:
        groups[c if strata else 0].append((x, k))
    mean, var = 0., 0.
    for group in groups.values():
        v, flags = zip(*group)
        n, k = len(v), sum(flags)
        mean += k*np.mean(v)
        if n > 1:
            var += k*(n-k)/(n-1)*np.var(v)
    return mean/total, var/total**2


def examples():
    for n in range(2, 8):
        for mask in product((0, 1), repeat=n):
            if not sum(mask):
                continue
            rows = [(q*q, k, q % 3) for q, k in enumerate(mask)]
            for strata in (True, False):
                mu, var = moments(rows, strata)
                brute = []
                for draw in combinations(rows, sum(mask)):
                    if strata and sorted(c for _,_,c in draw) != sorted(c for _,k,c in rows if k):
                        continue
                    brute.append(np.mean([x for x,_,_ in draw]))
                assert abs(mu-np.mean(brute)) < 1e-10 and abs(var-np.var(brute)) < 1e-10
    print("All nonempty masks passed for n = 2 through 7")


def compare(name, site):
    A, dev, _ = setup(name, DEV, site)
    B, test, day = setup(name, TEST, site)
    x = np.array([np.mean([z for z, k, c in cues]) for cues in A.values()])
    b = x@dev[list(A)] / (x@x)
    full = []
    common = []
    dates, basis, changed = [], [], []
    for i, partners in B.items():
        y = test[i]
        before = b*np.mean([z for z,k,c in partners])
        full.append((y*y, (y-before)**2))
        if not any(k for z,k,c in partners):
            continue
        after = b*np.mean([z for z,k,c in partners if k])
        basis.append((y, before/b, after/b))
        losses = [y*y, (y-before)**2, (y-after)**2]
        for strata in (False, True):
            mu, var = moments(partners, strata)
            losses.append((y-b*mu)**2+b*b*var)
        common.append(losses)
        dates.append(day[i])
        if not all(k for z,k,c in partners):
            changed.append(day[i])
    den, err = np.sum(full, axis=0)
    print(name, "site" if site else "recorder", "b", f"{b:.10f}", "initial", len(full),
          f"{1-err/den:+.8f}", "later with retained partners", len(common))
    days, which = np.unique(dates, return_inverse=True)
    byday = np.zeros((len(days), 5))
    np.add.at(byday, which, common)
    n = len(days)
    draws = np.random.default_rng(1).integers(0, n, size=(4000, n))
    totals = np.vstack([byday.sum(axis=0), byday[draws].sum(axis=1)])
    assert np.all(totals[:, 0] > 0)
    original, observed, random, strat = (1-totals[:, 1:]/totals[:, :1]).T
    for label, values in [("original/common", original), ("observed", observed),
                          ("observed minus original", observed-original),
                          ("uniform", random), ("observed minus uniform", observed-random),
                          ("stratified", strat), ("observed minus stratified", observed-strat)]:
        print(label, f"{values[0]:+.8f}", *(f"{z:+.8f}" for z in np.percentile(values[1:], [2.5,97.5])))
    print("undefined 0")
    # Additional diagnostic selected after inspecting the forecast scores.
    y, old, new = np.array(basis).T
    den = y@y
    print("post hoc ceiling on same targets (original, duration)",
          *(f"{(z@y)**2/((z@z)*den):.8f}" for z in (old,new)))
    print("changes to normalized cross-product and square",
          f"{(new-old)@y/den:+.10f}", f"{(new@new-old@old)/den:+.10f}")
    print("affected targets, dates, on two busy dates", len(changed), len(set(changed)),
          sum(d in ("ble50820180910", "ble50820180911") for d in changed))
    balanced = byday / np.bincount(which)[:, None]
    S = np.vstack([balanced.sum(axis=0), balanced[draws].sum(axis=1)])
    contrast = (S[:, 1]-S[:, 2])/S[:, 0]
    print("equal date weights", f"{contrast[0]:+.8f}",
          *(f"{z:+.8f}" for z in np.percentile(contrast[1:], [2.5,97.5])))
    leave = byday.sum(axis=0) - byday
    delta = (leave[:, 1]-leave[:, 2])/leave[:, 0]
    print("omit one date", f"{min(delta):+.8f}", f"{max(delta):+.8f}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    examples()
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        checksum, path = line.split()
        assert sha256((HERE.parent/path).read_bytes()).hexdigest() == checksum
        compare(path, False)
        if path.startswith("lander-moved/"):
            compare(path, True)

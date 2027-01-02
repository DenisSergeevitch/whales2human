"""Test both requirements of the planned 200 ms comparison in #5825."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np

TABLE = "779ad9f31743b83cd535c0918aebd5ec5155d030d81fa17103b6612b632455b9"
TRIALS, INNER = 2000, 1000


def panel(rows, sea, replay=True):
    # Columns: paired difference, paired n, hits with 200 ms, known n, total n.
    a = defaultdict(lambda: np.zeros(5, dtype=int))
    dates = defaultdict(set)
    kinds = Counter()
    old = new = only_old = only_new = 0
    for r in rows:
        if r["sea"] != sea:
            continue
        day, key = r["file"][:8], r["encounter"]
        assert r["deployment"] != "dep04_s9" or day < "20200402"
        dates[day].add(key)
        kinds[r["kind"]] += 1
        v = a[key]
        v[4] += 1
        if r["kind"] == "lost":
            assert not r["left_200"] and not r["w01_left"]
            continue
        s = int(r["left_200"]) <= 2
        v[2] += s
        v[3] += 1
        if r["w01_left"]:
            assert r["kind"] == "table"
            w = int(r["w01_left"]) <= 2
            only_old += w and not s
            only_new += s and not w
            old += w
            new += s
            v[0] += s-w
            v[1] += 1
    keys = sorted(a)
    matrix = np.stack([a[k] for k in keys])
    d, n, hits, known, total = matrix.sum(axis=0)
    assert d == only_new-only_old == new-old
    if replay:
        assert (n, old, new) == ((910, 760, 803) if sea == 'gulf' else (903, 708, 806))
    print(sea, dict(kinds), 'paired n, W01, 200 ms', n, old, new)
    print('Only W01 / only 200 ms', only_old, only_new, 'hits/known/total', hits, known, total)
    print('Encounters, informative, dates, shared dates', len(keys),
          np.count_nonzero(matrix[:, 1]), len(dates), sum(len(v)>1 for v in dates.values()))
    print('Largest by paired n', keys[matrix[:, 1].argmax()], matrix[:, 1].max())
    return matrix


def parent(a):
    """Reproduce #5825. Keep the 150 and 300 draws before doing 600."""
    rng = np.random.default_rng(2)
    g = a[a[:, 1] > 0, :2]
    for n in (150, 300, 600, 900):
        hits, sizes = 0, []
        for _ in range(400):
            picked, count = [], 0
            while count < n:
                i = rng.integers(len(g))
                picked.append(i)
                count += g[i, 1]
            m = len(picked)
            sizes.append(m)
            x = g[picked][rng.integers(m, size=(400, m))].sum(axis=1)
            hits += np.quantile(x[:, 0] / x[:, 1], .025) > 0
        print('Parent', n, 'median', np.median(sizes), 'passes', hits, '/400')


def limits(a, draws, check=False):
    # Shape of draws: number of inner replicates by encounter draw count.
    d, paired, h, known, total = [v[draws].sum(axis=1) for v in a.T]
    z = np.array([np.where(paired, d/np.maximum(paired, 1), -1),
                  h/np.maximum(known, 1), h/total])
    q = np.quantile(z, .025, axis=1)
    if check:
        # Independent frequency tally and linear percentile.
        vals = []
        for ids in draws:
            b = np.bincount(ids, minlength=len(a)) @ a
            vals.append([b[0]/b[1] if b[1] else -1, b[2]/b[3] if b[3] else 0, b[2]/b[4]])
        t = .025*(len(vals)-1)
        i = int(t)
        for x, col in zip(q, zip(*vals)):
            s = sorted(col)
            assert abs(x - (s[i]+(t-i)*(s[i+1]-s[i]))) < 1e-12
    return q, int((paired == 0).sum()), int((known == 0).sum())


def decision(low):
    win = low[0] > 0
    return [win, win and low[1] >= .80, win and low[2] >= .80]


def verify():
    idx = np.array([[0, 0], [0, 1], [1, 1]])
    for known, total, expected in [(10, 10, True), (10, 11, False)]:
        a = np.array([[2, 4, 8, known, total]]*2)
        assert decision(limits(a, idx, True)[0]) == [True, True, expected]
    assert decision(limits(np.array([[0, 1, 1, 1, 1]]*2), idx)[0]) == [False]*3


def wilson(k):
    z = 1.96
    n, p = TRIALS, k/TRIALS
    mid = (p+z*z/(2*n))/(1+z*z/n)
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/(1+z*z/n)
    return f'{k}/{n} = {p:.4f} [{mid-half:.4f},{mid+half:.4f}]'


def simulation(a, label):
    print(label)
    outer, inner, swap = [np.random.default_rng(k) for k in (5825, 5826, 5827)]
    out, missing, sample = [], np.zeros(2, dtype=int), []
    example = False
    for trial in range(TRIALS):
        ids = []
        pairs = positive = 0
        while pairs < 600 or positive < 30:
            i = outer.integers(len(a))
            ids.append(i)
            pairs += a[i, 1]
            positive += int(a[i, 1] > 0)
        b = a[ids]
        if label == 'paired null':
            change = swap.random(len(ids)) < .5
            b[change, 2] -= b[change, 0]
            b[change, 0] *= -1
        m = len(b)
        low, empty, lost = limits(b, inner.integers(m, size=(INNER, m)), trial == 0)
        missing += [empty, lost]
        sample.append([m, positive, pairs])
        passes = decision(low)
        out.append(passes)
        if passes[0] and not passes[2] and not example:
            print('First divergence: trial, draws, paired, three lower limits',
                  trial+1, m, pairs, ' '.join(f'{x:.6f}' for x in low))
            example = True
    print('Median draws, informative, paired', *np.median(sample, axis=0))
    print('Undefined inner draws paired / known', *missing)
    for gate, hits in zip(('paired', 'paired + known', 'paired + all'), np.sum(out, axis=0)):
        print(gate, wilson(hits), flush=True)



def timing_check(rows):
    """Post hoc after #5869. Change only hits forced across the threshold.
    The third-last assigned click decides whether at most two remain.
    """
    def key(r):
        return (r["sea"], r["deployment"], r["file"])

    calls, candidates = defaultdict(list), defaultdict(list)
    for i, digest in enumerate(["654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f",
                                "ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5"], 1):
        raw = Path(f"experiments/own-clicks/calls-{i}.csv").read_bytes()
        assert sha256(raw).hexdigest() == digest
        for c in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
            calls[key(c)].append(c)
    for r in rows:
        candidates[key(r)].append(r)

    def matches(table, r):
        return [q for q in table[key(r)]
                if abs(Decimal(q["start"])-Decimal(r["start"])) <= Decimal(".0021")]

    changed, linked = Counter(), Counter()
    alternate = [r.copy() for r in rows]
    for r in alternate:
        if r["kind"] != "table" or len(matches(candidates, r)) != 1:
            continue
        link = matches(calls, r)
        if len(link) != 1:
            continue
        c = link[0]
        if any(r[k] != c[k] for k in ("start", "encounter", "clicks")):
            continue
        g = list(map(Decimal, c["gaps_ms"].split()))
        if min(g) <= 0 or len(g) != int(c["clicks"])-1:
            continue
        linked[r["sea"]] += 1
        diff = sum(g[:-2]) - Decimal(r["said_200"])*1000
        radius = Decimal(".6")+Decimal(".05")*(len(g)-2)
        old = int(r["left_200"]) <= 2
        if (not old and diff+radius <= 0) or (old and diff-radius > 0):
            changed[r["sea"]] += 1
            # Only the binary hit is used. These are category codes.
            r["left_200"] = "3" if old else "2"
    print("Post hoc #5869. Linked, forced changes", dict(linked), dict(changed))
    return alternate


if __name__ == '__main__':
    verify()
    data = Path(sys.argv[1]).read_bytes()
    if sha256(data).hexdigest() != TABLE:
        raise ValueError('Use words.csv at the revision in the plan')
    rows = list(csv.DictReader(data.decode('utf-8-sig').splitlines()))
    for sea in ('gulf', 'pacific'):
        a = panel(rows, sea)
        parent(a)
        simulation(a, 'all encounters')
        simulation(np.delete(a, a[:, 1].argmax(), axis=0), 'drop largest')
        simulation(a, 'paired null')
    alternate = timing_check(rows)
    for sea in ('gulf', 'pacific'):
        a = panel(alternate, sea, replay=False)
        simulation(a, 'timing sensitivity')
        simulation(np.delete(a, a[:, 1].argmax(), axis=0), 'timing without largest')

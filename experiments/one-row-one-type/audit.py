"""Reconstruct the T-5543 primary roster with standard-library Python."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from math import exp, sqrt
from pathlib import Path
from sys import argv

TYPES = ("1+1+3", "2+3", "5R1", "5R2")


def read(path, digest):
    assert path.stat().st_size < 3000000
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def solve(matrix, rhs):
    a = [row + [v] for row, v in zip(matrix, rhs)]
    for i in range(len(a)):
        k = max(range(i, len(a)), key=lambda j: abs(a[j][i]))
        a[i], a[k] = a[k], a[i]
        a[i] = [x/a[i][i] for x in a[i]]
        for j in range(len(a)):
            if j != i:
                a[j] = [x-a[j][i]*y for x, y in zip(a[j], a[i])]
    return [row[-1] for row in a]


def features(r):
    gaps = [float(r[f"ICI{k}"]) for k in range(1, 5)]
    return [g/sum(gaps) for g in gaps] + [float(r["Duration"])]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def lbfgs(train):
    # Mean penalized gradient. Include all four intercepts, starting at zero.
    def gradient(coef):
        g = [0. if i%6 == 5 else v for i, v in enumerate(coef)]
        for z, y, w in train:
            scores = [dot(z, coef[i:i+6]) for i in range(0, 24, 6)]
            peak = max(scores)
            probs = [exp(v-peak) for v in scores]
            denom = sum(probs)
            for k, v in enumerate(probs):
                d = w*(v/denom-(k == y))
                for j, a in enumerate(z):
                    g[6*k+j] += d*a
        return [v/len(train) for v in g]

    b = [0.]*24
    g = gradient(b)
    memory = []
    for _ in range(100):
        if max(map(abs, g)) <= .0001:
            return b
        q, alphas = g, []
        for s, y, sy in reversed(memory):
            a = dot(s, q)/sy
            alphas.append(a)
            q = [v-a*d for v, d in zip(q, y)]
        scale = 1/sqrt(dot(g, g)) if not memory else memory[-1][2]/dot(memory[-1][1], memory[-1][1])
        q = [v*scale for v in q]
        for (s, y, sy), a in zip(memory, reversed(alphas)):
            factor = a-dot(y, q)/sy
            q = [v+factor*d for v, d in zip(q, s)]
        new = [v-d for v, d in zip(b, q)]
        h = gradient(new)
        ratio = dot(q, h)/dot(q, g)
        if ratio < -.9:
            q = [v/(1-ratio) for v in q]
            new = [v-d for v, d in zip(b, q)]
            h = gradient(new)
        s, y = [-d for d in q], [u-v for u, v in zip(h, g)]
        assert dot(s, y) > 0
        memory = memory[-9:] + [(s, y, dot(s, y))]
        b, g = new, h
    raise ArithmeticError("no convergence")


def classifier(table, newton):
    # Same balanced fit as the parent check. Fix only the last intercept
    # at zero for identifiability. Penalize slopes of all four classes.
    data = [(features(r), TYPES.index(r["CodaType"])) for r in table
            if r["Clan"] == "EC1" and r["CodaType"] in TYPES]
    cols = list(zip(*(x for x, y in data)))
    centers = [sum(c)/len(c) for c in cols]
    widths = [sqrt(sum((v-u)**2 for v in c)/len(c)) for c, u in zip(cols, centers)]
    limits = [(min(c), max(c)) for c in cols]
    counts = Counter(y for x, y in data)

    def design(x):
        return [(v-u)/w for v, u, w in zip(x, centers, widths)] + [1.]

    def prob(z):
        logits = [sum(a*b for a, b in zip(z, beta[i:i+6])) for i in range(0, 24, 6)]
        e = [exp(v-max(logits)) for v in logits]
        return [v/sum(e) for v in e]

    train = [(design(x), y, len(data)/(4*counts[y])) for x, y in data]
    if newton:
        beta = [0.]*23
        for _ in range(40):
            g = [0. if i%6 == 5 else b for i, b in enumerate(beta)]
            h = [[0.]*23 for _ in beta]
            for i in range(23):
                h[i][i] = float(i%6 != 5)
            for z, y, w in train:
                p = prob(z)
                for i in range(23):
                    k = i//6
                    v = w*z[i%6]
                    g[i] += v*(p[k]-(k == y))
                    for j in range(i+1):
                        h[i][j] += v*p[k]*((k == j//6)-p[j//6])*z[j%6]
            for i in range(23):
                for j in range(i):
                    h[j][i] = h[i][j]
            delta = solve(h, g)
            beta = [b-d for b, d in zip(beta, delta)]
            if max(map(abs, delta)) < 1e-8:
                break
        else:
            raise ArithmeticError("fit did not converge")
    else:
        beta = lbfgs(train)

    def label(r):
        if r["nClicks"] == "5":
            x = features(r)
            p = prob(design(x))
            if max(p) >= .95 and all(lo <= v <= hi for v, (lo, hi) in zip(x, limits)):
                return p.index(max(p))
        return 4
    return label


def roster(folder, ledger, newton=False):
    label = classifier(read(folder/"DominicaCodas.csv",
                            "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"), newton)
    raw = read(folder/"sperm-whale-dialogues.csv",
               "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    other = read(folder/"retag.csv",
                 "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    secondary = {int(r["line"] if r["line"] == r["click_twice"] else r["other_line"])
                 for r in read(ledger, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
                 if r["table"] == "dialogues"}
    times = defaultdict(list)
    for r in other:
        times[r["Tag"], r["nClicks"], r["ICI1"]].append((float(r["TsTo"]), r["Bout"]))
    files = defaultdict(list)
    types = {None: 5}
    for line, r in enumerate(raw, 2):
        file = r["REC"].split("_")[0]
        t, tag = float(r["TsTo"]), file[:6]
        offset = 7446.3355 if tag == "sw133a" else 0
        near = [(abs(u-t+offset), b) for u, b in times[tag, r["nClicks"], r["ICI1"]]]
        d, bout = min(near, default=(1, None), key=lambda x: x[0])
        files[file].append((t, line, r["Whale"], t+float(r["Duration"]), bout if d < .05 else None))
        types[line] = label(r)
    cases = []
    for file, calls in files.items():
        calls.sort()
        recent, local = {}, {}
        for i, (t, line, who, end, bout) in enumerate(calls):
            if not bout:
                left = next((x[4] for x in reversed(calls[:i]) if x[4]), None)
                right = next((x[4] for x in calls[i+1:] if x[4]), None)
                bout = left if left == right else None
            if i and t-calls[i-1][0] > 20:
                recent.clear()
            prior = recent.get(who) if who == "1" else local.get((bout, who))
            if i and (who == "1" or bout):
                _, cue, speaker, stop, _ = calls[i-1]
                copies = int(cue in secondary) + int(line in secondary)
                if (speaker != who and -2 <= t-stop <= 5 and copies < 2
                        and max(types[cue], types[line]) < 4):
                    key = (file, who, None if who == "1" else bout, types[prior])
                    cases.append((key, cue, line, prior, copies))
            recent[who] = local[bout, who] = line
    return cases, types


def orders(stock, size):
    if not size:
        yield ()
    for k in stock:
        if stock[k]:
            stock[k] -= 1
            for tail in orders(stock, size-1):
                yield (k,) + tail
            stock[k] += 1


def table(pairs):
    counts = Counter(4*a+b for a, b in pairs)
    return tuple(counts[i] for i in range(16))


def merit(counts):
    # With both margins fixed, compare sum(c log c) by exact integer
    # products. This includes exact ties without a floating tolerance.
    result = 1
    for n in counts:
        if n:
            result *= n**n
    return result


def audit(cases, types, locks):
    groups = defaultdict(list)
    fixed = []
    for key, a, b, _, _ in cases:
        pair = types[a], types[b]
        (fixed if b in locks else groups[key]).append(pair)
    moving = []
    for group in groups.values():
        x, y = zip(*group)
        if min(len(set(x)), len(set(y))) > 1:
            moving.append((x, y))
        else:
            fixed.extend(group)
    dist = Counter({table(fixed): 1})
    for x, y in moving:
        local = Counter(table(zip(x, order)) for order in orders(Counter(y), len(y)))
        updated = Counter()
        for u, m in dist.items():
            for v, n in local.items():
                updated[tuple(a+b for a, b in zip(u, v))] += m*n
        dist = updated
    observed = table((types[a], types[b]) for _, a, b, _, _ in cases)
    threshold = merit(observed)
    high = sum(n for t, n in dist.items() if merit(t) >= threshold)
    return len(cases)-len(fixed), high, sum(dist.values()), len(dist)


def run(data, labels, expected):
    original = audit(data, labels, set())
    assert (len(data), *original) == (expected, 61, 4405440, 89413632, 140)
    assert sum(labels[a] == labels[b] for k, a, b, _, _ in data) == expected-140
    assert sum(k[1] == "1" for k, *_ in data) == 421
    for strict in (False, True):
        sample = [p for p in data if not strict or p[4] == 0]
        cues = {p[1] for p in sample}
        history = {p[3] for p in sample}
        print("pairs", len(sample))
        for name, frozen in [("original", set()), ("cue", cues), ("prior", history),
                             ("both", cues | history)]:
            active, high, ways, tables = audit(sample, labels, frozen)
            print(name, active, high, ways, tables, high/ways)


if __name__ == "__main__":
    folder, ledger = map(Path, argv[1:])
    first, labels = roster(folder, ledger)
    second, converged = roster(folder, ledger, True)
    changed = sorted(i for i in labels if labels[i] != converged[i])
    print("changed classifications", changed)
    assert changed == [1909, 2862]
    run(first, labels, 1095)
    run(second, converged, 1094)

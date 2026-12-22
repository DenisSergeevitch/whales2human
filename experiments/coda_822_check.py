"""Independent counting route for T-822 using the same S120 workbook."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import fmean
import sys

from openpyxl import load_workbook


def files(path):
    if sha256(path.read_bytes()).hexdigest() != "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e":
        raise ValueError("Expected S120")
    book = load_workbook(path, read_only=True, data_only=True)
    mapping = defaultdict(set)
    rows = defaultdict(list)
    for sheet in book:
        stream = sheet.values
        next(stream)
        for y, kind, date, name, t, p, c, a in stream:
            name = name.strip()
            mapping[name].add((sheet.title, y, kind, date))
            rows[name].append(tuple(float(v) if v not in (None, "NA") else float("nan")
                                    for v in (t, p, c, a)))
    book.close()
    for name, keys in mapping.items():
        if len(keys) != 1:
            continue
        sheet, y, kind, d = next(iter(keys))
        if kind != "systematic recordings":
            continue
        times = Counter(r[0] for r in rows[name] if isfinite(r[0]))
        good = sorted(r for r in rows[name] if all(map(isfinite, r)) and times[r[0]] == 1
                      and 1.5 <= r[1] <= 4.5 and min(r[2:]) > 0)
        yield y < 2022, d, name, good


def check(path):
    groups = defaultdict(list)
    for early, d, name, data in files(path):
        for i in range(0, len(data)-SIZE+1, SIZE):
            for h, v in compare(*zip(*data[i:i+SIZE])):
                groups[early, h, d, name].append(v)
    nd = Counter((e, h) for e, h, d in {k[:3] for k in groups})
    nf = Counter(k[:3] for k in groups)
    totals = defaultdict(Counter)
    counts = Counter()
    for (e, h, d, name), values in groups.items():
        counts[e, h] += len(values)
        for j, col in enumerate(zip(*values)):
            totals[e, h][j] += fmean(col)/(nd[e,h]*nf[e,h,d])
    for key in sorted(totals, key=lambda x: (not x[0], x[1])):
        print("early" if key[0] else "late", key[1], counts[key], nd[key],
              *(f"{v:.8f}" for v in totals[key].values()))


from math import exp, log, pi, sqrt
from statistics import median, pstdev

SIZE = 128


def ln_mix(x, models):
    vals = [log(w/sqrt(2*pi)/s) - (x-u)**2/(2*s*s) for w, u, s in models]
    m = max(vals)
    return m + log(sum(exp(v-m) for v in vals))


def transitions(seq):
    pairs = Counter(zip(seq, seq[1:]))
    return [(pairs[b, 1]+1)/(pairs[b, 0]+pairs[b, 1]+2) for b in (0, 1)]


def compare(t, p, c, a):
    u = sorted(p[:64])
    loss = []
    for j in range(12, 53):
        if u[j] != u[j-1]:
            ss = sum(sum(v*v for v in g)-sum(g)**2/len(g) for g in (u[:j], u[j:]))
            loss.append((round(ss, 10), j))
    if not loss:
        return
    cut = min(loss)[1]
    low, high = u[:cut], u[cut:]
    d1, d2 = fmean(low), fmean(high)
    if round(d2-d1, 13) < .4:
        return
    two = [(len(z)/64, fmean(z), max(.05, pstdev(z))) for z in (low, high)]
    one = [(1, fmean(u), max(.05, pstdev(u)))]
    smooth = [(1/64, center, .1) for center in u]
    labels = [int(abs(x-d1) > abs(x-d2)+2e-13) for x in p]
    train = labels[:64]
    fwd, back = transitions(train), transitions(train[::-1])
    gaps = []
    for b in (0, 1):
        tt = [z for z, label in zip(t, train) if label == b]
        gaps.append(median(v-u for u, v in zip(tt, tt[1:])))
    for i in range(64, 128):
        yield 1, [ln_mix(p[i], model) for model in (two, one, smooth)]
        last = labels[i-1]
        preds = (fwd[last], (train.count(1)+1)/66, back[last])
        yield 2, [(q-labels[i])**2 for q in preds]+[abs(preds[0]-preds[-1])]
        distance = []
        for b in (last, 1-last):
            k = next(k for k in range(i-1, -1, -1) if labels[k] == b)
            distance.append(abs(log(t[i]-t[k])-log(gaps[b])))
        choose = 1-last if distance[1]+1e-12 < distance[0] else last
        yield 3, [int(v == labels[i]) for v in (choose, last, 1-last)]
        if i%16 == 0:
            y = sum(labels[i:i+16])/16
            yield 4, [abs(y-fmean(v)) for v in (labels[i-16:i], train, labels[:i])]


if __name__ == "__main__":
    check(Path(sys.argv[1]))

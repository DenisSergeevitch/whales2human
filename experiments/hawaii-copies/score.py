"""Read T-2848 tables, run the integer sweep and score its frozen fits."""
import bisect
import collections
import csv
from decimal import Decimal
from fractions import Fraction as F
import gzip
import hashlib
import itertools
from pathlib import Path
import random
import statistics
import subprocess
import sys

DATA = Path(__file__).resolve().parent.parent / "head-and-direction"
DIGESTS = {
    "groups": "c9ebd0b4ce106396a4be7139221bd4157808939212054ee4925f482fbcee0bfb",
    "whale_clicks": "a97aa999d5619a015a1c04a75a5b40d24bd2be7bd5a6a76bc86c15604986c8c3",
}
# All times and offsets below are microseconds, direction in 0.0001 units.
END, MIN, MAX, ERR = 60_000_000, 12_000, 5_900_000, 5_000
OFF = [0] + [s*t*1000 for t in (31, 67, 113, 191, 299, 421) for s in (-1, 1)]
Case = collections.namedtuple("Case", "kind minute i j a b")


def rows(name):
    file = DATA / (name + ".csv.gz")
    assert hashlib.sha256(file.read_bytes()).hexdigest() == DIGESTS[name]
    with gzip.open(file, "rt", newline="") as f:
        yield from csv.DictReader(f)


def window(x, h):
    return [t for t in x if (t >= 33_000_000 if h else t < 27_000_000)]


def eligible(x):
    return all(len(window(x, h)) >= 8 for h in [0, 1])


def read():
    groups = collections.defaultdict(list)
    for r in rows("groups"):
        groups[r["minute"], int(r["line"])].append(r)
    marks = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows("whale_clicks"):
        t = Decimal(r["t_s"]) * 1_000_000
        assert t == int(t) and 0 <= t < END
        marks[r["minute"]][int(r["line"])].append(int(t))
    out, labels = [], {}
    for minute, lines in sorted(marks.items()):
        entire = sorted(itertools.chain.from_iterable(lines.values()))
        assert all(y-x >= MIN for x, y in itertools.pairwise(entire))
        for i, times in lines.items():
            assert times == sorted(times)
            g = groups[minute, i]
            u = statistics.median(Decimal(r["direction"]) * 10_000 for r in g)
            peak = max((r for r in g if Decimal(r["gap_s"]) >= Decimal("0.2")),
                       key=lambda r: Decimal(r["head_score"]))
            labels[minute, i] = u, Decimal(peak["head_ms"])
        for i, j in itertools.combinations(sorted(lines), 2):
            a, b = lines[i], lines[j]
            if not (eligible(a) and eligible(b)):
                continue
            if abs(labels[minute, i][0]-labels[minute, j][0]) < 250:
                continue
            kind = "July" if minute.startswith("1706_201707") else "survey"
            out.append(Case(kind, minute, i, j, a, b))
    print("Input minutes, lines, peaks", len(marks), sum(map(len, marks.values())),
          sum(len(v) for m in marks.values() for v in m.values()))
    return out, labels


def clear(A, y):
    i = bisect.bisect_right(A, y-MIN)
    return i == len(A) or A[i] >= y+MIN


def clock(name):
    t, ms = name.split("_")[2:4]
    return (3600*int(t[:2]) + 60*int(t[2:4]) + int(t[4:6])) * 1000 + int(ms)


def controls(survey):
    chosen = {}
    for c in survey:
        if c.kind == "survey":
            chosen.setdefault(c.minute, c)
    rng = random.Random(2848)
    print("Control minutes", len(chosen))
    donor = []
    for name, c in chosen.items():
        for tag, offset, drift, curve in (("near",120000,500,0), ("far",3000000,-2000,0),
                                          ("bent",120000,500,50)):
            for noisy in ([False] if curve else [False, True]):
                b = []
                for x in c.a:
                    d = F(x, 1_000_000)
                    y = round(x + offset + drift*d + curve*d*d)
                    if noisy:
                        keep = rng.random() >= .2
                        y += rng.randint(-700, 700)
                        if not keep:
                            continue
                    if 0 <= y < END and clear(c.a, y) and clear(b, y):
                        b.append(y)
                if eligible(b):
                    yield c._replace(kind=tag + ("-loss" if noisy else ""), b=b)
        offers = [z for z in chosen.values()
                  if z.minute[:13] == name[:13] and abs(clock(z.minute)-clock(name)) >= 90000]
        if offers:
            d = min(offers, key=lambda z:(abs(len(z.b)-len(c.b)), z.minute))
            donor.append(d.minute)
            b = [y for y in d.b if clear(c.a, y)]
            if eligible(b):
                yield c._replace(kind="other-time", b=b)
    print("Other-time donors before count filter", len(donor), "distinct", len(set(donor)))


def solve(program, cases):
    def stream():
        for c in cases:
            yield " ".join(map(str, [len(c.a), len(c.b), *c.a, *c.b])) + "\n"
    r = subprocess.run([program], input="".join(stream()), text=True,
                       stdout=subprocess.PIPE, check=True)
    return [list(map(int, line.split())) for line in r.stdout.splitlines()]


def hits(A, B, a, b, offset=0):
    p, q = a.denominator, b.denominator
    den = p*q
    lag, rate = a.numerator*q + offset*den, b.numerator*p
    out = []
    i = 0
    for x in A:
        t = x*den + lag + rate*x
        while i < len(B) and B[i]*den < t-ERR*den:
            i += 1
        if i < len(B) and B[i]*den <= t+ERR*den:
            out.append((x, B[i]-x))
    return out


def allowed(a, b):
    z = a + END*b
    return (abs(b) <= F(3,250) and a*z > 0 and
            all(MIN <= abs(t) <= MAX for t in [a,z]))


def fit(p, A, B, fixed):
    n, k, l, den = p
    a, b = F(k,den), F(l,den)
    matched = hits(A, B, a, b)
    assert allowed(a, b) and len(matched) == n and (not fixed or not b)
    if not matched:
        return a,b
    sx = sum(x for x,d in matched)
    sd = sum(d for x,d in matched)
    xx = n*sum(x*x for x,d in matched) - sx*sx
    xy = n*sum(x*d for x,d in matched) - sx*sd
    slope = F(xy,xx) if (xx and not fixed) else F(0)
    lag = (sd-slope*sx)/n
    if allowed(lag,slope) and hits(A, B, lag, slope) == matched:
        return lag,slope
    return a,b


def quota(A, B):
    return max(7, (min(len(A),len(B))+1)//2)


def score(c, result, labels):
    L, R = window(c.a,0), window(c.b,0)
    X, Y = window(c.a,1), window(c.b,1)
    a, b = fit(result[:4], L, R, False)
    fixed, _ = fit(result[4:8], L, R, True)
    train = result[0] >= quota(L,R)
    need = quota(X,Y)
    shifted = [len(hits(X,Y,a,b,t)) for t in OFF]
    verdicts = [int(train and k >= need) for k in shifted]
    stable = result[4] >= quota(L,R) and len(hits(X,Y,fixed,F(0))) >= need
    assert result[8] >= max(verdicts[0], stable)
    interior = [x for x in X if all(33_000_000 <= x+a+b*x+t < END and
                                      abs(a+b*x+t) >= MIN for t in OFF)]
    phases = [len(hits(interior,Y,a,b,t)) for t in OFF]
    if c.kind in ("survey","July") and verdicts[0]:
        u, d = labels[c.minute,c.i]
        v, e = labels[c.minute,c.j]
        angle = u*v > 0 and ((abs(u)>abs(v)) if a>0 else (abs(v)>abs(u)))
        print("Pass", c.minute, c.i, c.j, "fit", result[0], "later", shifted[0],
              "need", need, "lag_ms", round(float(a)/1000,3), "drift_ms/s",
              round(float(b)*1000,4), "pulse", abs(d-e) <= Decimal(".2"),
              "direction", angle)
    return (c.kind, c.minute, [int(train), verdicts[0], int(stable), *result[8:]],
            verdicts, phases, len(interior), shifted[0], need)


def summary(results):
    print("Group | pairs minutes | train pass fixed any50 any30 any15 | distinct minutes")
    def show(name, part):
        counts = [sum(z) for z in zip(*(r[2] for r in part))]
        files = [len({r[1] for r in part if r[2][k]}) for k in range(6)]
        print(name, len(part), len({r[1] for r in part}), "|", *counts, "|", *files)
    for kind in sorted({r[0] for r in results}):
        data = [r for r in results if r[0] == kind]
        show(kind, data)
        if kind not in ("survey","July"):
            continue
        for date in sorted({r[1][:13] for r in data}):
            show(date, [r for r in data if r[1][:13]==date])
            if kind == "survey":
                show("omit-"+date, [r for r in data if r[1][:13]!=date])
        passing = [r for r in data if r[2][0]]
        counts = [len({r[1] for r in passing if r[3][k]}) for k in range(len(OFF))]
        print("Phase minutes", *counts)
        print("Train-qualified interior", sum(r[5] for r in passing), "hits",
              *(sum(r[4][k] for r in passing) for k in range(len(OFF))))
        print("Best held fraction of quota after train",
              max((F(r[6],r[7]) for r in passing), default="no fits"))


def main():
    survey, labels = read()
    cases = survey + list(controls(survey))
    fits = solve(sys.argv[1], cases)
    prefix = [c._replace(a=window(c.a,0),b=window(c.b,0)) for c in cases]
    for x, y in zip(fits, solve(sys.argv[1], prefix), strict=True):
        assert x[:8] == y[:8]
    print("Prefix-only fits identical", len(fits))
    summary([score(c,z,labels) for c,z in zip(cases,fits,strict=True)])


if __name__ == "__main__":
    main()

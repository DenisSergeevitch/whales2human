"""Independent T-4933 reconstruction. Only the file names and hash checker are shared."""
from collections import defaultdict, namedtuple
from csv import reader
from datetime import datetime, timezone
from decimal import Decimal as D, ROUND_CEILING, localcontext
from fractions import Fraction as Q
from io import StringIO
from itertools import product
from math import exp, fsum
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tables import source

Episode = namedtuple("Episode", "year week later hist early late prefix")
BASE = 10**6


def records(year, repo=None):
    def read(name):
        raw = reader(StringIO(source(year, name, repo)))
        next(raw)
        return list(raw)
    tags = defaultdict(list)
    seen = defaultdict(list)
    for name, onset, finish, *_ in read("bouts"):
        # In seconds. Blocks start 65 s before the onset bin, end 40 s after the final bin starts.
        tags[name].append(((Q(onset)//5)*5-65, (Q(finish)//5)*5+40))
    for filename, role, _, code, pace in read("listeners"):
        if role == "listener":
            seen[filename].append(([int(c, 36) for c in code], list(map(int, pace.split()))))
    dates = set()
    for name, n, *_ in sorted(read("recordings")):
        dt = datetime.fromisoformat(name.split(".")[1])
        assert dt.tzinfo == timezone.utc
        if dt.date() in dates or len(tags[name]) != 1 or not seen[name]:
            continue
        a, b = tags[name][0]
        width = b-a
        first = list(range(0, int(n)-width+1, 5))
        distance = max(width+60, 5*((len(first)+1)//2))
        links = [(s, s+distance) for s in first if s+distance in first]
        possible = [edge for edge in links if a in edge]
        if not possible:
            continue
        (left, right), = possible
        assert left+width+60 <= right
        dates.add(dt.date())
        before = (left+60)//5
        certified = [sum(clicks[:before]) >= 30 and sum(bool(x) for x in pace[:before//2]) >= 7
                     for clicks, pace in seen[name]]
        def activity(start):
            last, h = [], [0, 0, 0]
            for counts, _ in seen[name]:
                active = [5*i for i, v in enumerate(counts) if v > 1]
                last.append(sum(start+width-30 <= t < start+width for t in active))
                for k, (lo, hi) in enumerate(((0, 60), (45, 60), (0, 15))):
                    h[k] += sum(start+lo <= t < start+hi for t in active)
            return last, h
        early, u = activity(left)
        late, v = activity(right)
        hist = tuple(x-y for x, y in zip(u, v))
        yield Episode(year, int(dt.timestamp())//604800, a == right, hist, early, late, certified)


def radius(d):
    m, s, _ = d.hist
    return Q(15*abs(m)+41*abs(s), 300*len(d.early))


def odds(d, t):
    m, s, _ = d.hist
    z = t*(15*m+41*s)/(300*len(d.early))
    return exp(z)/(1+exp(z))


def cap(d, k=1):
    # Check the upward-rounded assignment probabilities by directly evaluating exp.
    x = k*radius(d)
    with localcontext(prec=50):
        a = (D(x.numerator)/D(x.denominator)).exp()
        return int((BASE*a/(1+a)).to_integral_value(rounding=ROUND_CEILING))


def chance(deltas, ps):
    # Signed excess, both tails retained in a map of integer coefficients.
    mass = {0: 1}
    for x, p in zip(deltas, ps, strict=True):
        nxt = defaultdict(int)
        for u, n in mass.items():
            nxt[u+abs(x)] += n*p
            nxt[u-abs(x)] += n*(BASE-p)
        mass = nxt
    assert sum(mass.values()) == BASE**len(deltas)
    return Q(sum(n for k, n in mass.items() if k >= sum(deltas)), sum(mass.values()))


def check(data):
    # Positive differences here mean fewer active bins after the actual series.
    obs = [sum(d.late if d.later else d.early) for d in data]
    cmp = [sum(d.early if d.later else d.late) for d in data]
    delta = [y-x for x, y in zip(obs, cmp)]
    lead = [(d.hist[1]-d.hist[2])*(1 if d.later else -1) for d in data]
    n = sum(len(d.early) for d in data)
    print("dates weeks directions actual paired possible",
          len(data), len({d.week for d in data}), n, sum(obs), sum(cmp), 6*n)
    print("chronological totals", *(sum(sum(d[j]) for d in data) for j in (4, 5)))
    print("earlier comparison",
          *(sum(x for d, x in zip(data, col) if d.later) for col in (obs, cmp)))
    print("prefix", sum(sum(d.prefix) for d in data))
    print("p", *(f"{float(chance(delta, [cap(d, k) for d in data])):.12f}" for k in range(3)))
    print("lead p", f"{float(chance(lead, [cap(d) for d in data])):.12f}")


def probe(data, t):
    # Enumerate every erased subset directly, instead of multiplying count polynomials.
    ps = [odds(d, t) for d in data]
    bias = [2*cap(d)/BASE-1 for d in data]
    mu = sum((1-2*p)*(sum(d.early)-sum(d.late)) for d, p in zip(data, ps))
    mean_a = sum(p*sum(d.early)+(1-p)*sum(d.late) for d, p in zip(data, ps))
    hurdle = 1-sum((1-p)*sum(d.early) for d, p in zip(data, ps))/sum(
        (1-p)*sum(d.late) for d, p in zip(data, ps))
    # Group by subset size to evaluate the same finite sum at several r.
    sums = defaultdict(float)
    for d, p, b in zip(data, ps, bias):
        for a, c, freq in [(d.early, d.late, p), (d.late, d.early, 1-p)]:
            for keep in product((0, 1), repeat=len(a)):
                x = sum(c)-sum(v for v, ok in zip(a, keep) if ok)
                sums[len(a)-sum(keep), sum(keep)] += freq*b*abs(x)
    def margin(r):
        return mu+mean_a*r-fsum(v*r**k*(1-r)**j for (k, j), v in sums.items())
    first = next(i for i in range(10001) if margin(i/10000) > 0)
    print("tilt", t, "margins", *(f"{margin(x):+.6f}" for x in (0, .1, .2)),
          "first tail bp", first, "earlier control threshold", f"{hurdle:.9f}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    root = sys.argv[1] if len(sys.argv) > 1 else None
    main = [*records(2022, root), *records(2024, root)]
    check(main)
    for t in (0, 1, -1):
        probe(main, t)
    print("2023 diagnostic")
    check(list(records(2023, root)))

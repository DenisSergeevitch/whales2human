"""Check the short identities and the integer certificates in the public tables."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations


S = 10**16
T = S//10
R = 15*S//100


def single(a):
    """The shared interval identities in #3439 also apply under half retention."""
    return (a.d <= R or abs(a.d-a.p) <= R or
            (a.p <= S and abs(2*a.d-a.p) <= 2*R))


def exchange(durations):
    """Two ways to score the same pair of intervals after onset removal."""
    for center, shift in ((9*T, 6*T), (10*T, 5*T)):
        if not all(min(abs(d-center), abs(d-center-shift//2)) <= R for d in durations):
            continue
        # Coordinates relative to three seconds. The signed onset cancels.
        low = [(-shift, shift+2*center), (0, 2*center)]
        high = [(shift, 2*center), (0, shift+2*center)]
        assert all(S <= b-a <= 3*S for a, b in low+high)
        assert all(a+b == 2*center for a, b in low)
        assert all(a+b == 2*center+shift for a, b in high)
        left = Counter()
        for a, b in low:
            left[a] += 1
            left[b] -= 1
        for a, b in high+[(-shift, shift)]:
            left[a] -= 1
            left[b] += 1
        assert not any(left.values())
        return True
    return False


def simple(group):
    """A whole-class witness blocks every subset, including a single cluster."""
    d = sorted(a.d for a in group)
    if len(d) < 2:
        return "size"
    if d[-1]-d[0] <= 2*R:
        return "common"
    for cut in range(1, len(d)):
        length = max(S//2, d[cut-1]-R)
        t = max(S//2, d[-1]-R-length)
        if (t+length <= 3*S//2 and
                all(abs(x-length) <= R for x in d[:cut]) and
                all(abs(x-length-t) <= R for x in d[cut:])):
            # Short pulses [-t,t+2L] minus onset [-t,t] leave [t,t+2L].
            return "nested"
    if exchange(d):
        return "exchange"
    return None


def pulse(a, b):
    return [max(0, min(b, (j+5)*T) - max(a, (j-5)*T)) for j in range(15, 76)]


@cache
def verts(d):
    """Sorted rectangle endpoints via generic two-line determinants."""
    lines = [(1, 1, 2*d+k*T) for k in (57, 63)] + [(-1, 1, S), (-1, 1, 3*S)]
    lines += [(x, 1-x, k*T) for x in (0, 1) for k in range(10, 81)]
    points = set()
    for (x, y, z), (p, q, r) in combinations(lines, 2):
        det = x*q-y*p
        if det:
            a = (z*q-y*r)//det
            b = (x*r-z*p)//det
            assert x*a+y*b == z and p*a+q*b == r
            if S <= b-a <= 3*S and abs(a+b-6*S-2*d) <= 2*R:
                points.add((a, b))
    assert points
    return [pulse(a, b) for a, b in sorted(points)]


def controls(p):
    return ([[S]*61, [j*T for j in range(15, 76)]] +
            [pulse(3*S-k*T, 3*S+k*T) for k in range(5, 16)] +
            [pulse(p+2*S, p+4*S)])


def decode(pairs, n, nonnegative=False):
    out = [0]*n
    for i, x in pairs:
        assert type(i) is int and 0 <= i < n and out[i] == 0
        assert type(x) is int and x != 0 and (not nonnegative or x > 0)
        out[i] = x
    return out


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def mixtures(group, obj):
    """Rebuild each vertex mixture and the proposed nuisance adjustment."""
    common = decode(obj["b"], 61)
    assert group and sorted(map(int, obj["r"])) == sorted(c.line for c in group)
    for c in group:
        coeff, multipliers = obj["r"][str(c.line)]
        u = decode(coeff, 14)
        targets = verts(c.d)
        weights = decode(multipliers, len(targets), True)
        m = [0]*61
        for idx, weight in multipliers:
            for j, x in enumerate(targets[idx]):
                m[j] += weight*x
        cols = zip(*controls(c.p), strict=True)
        profile = [common[j]*S+dot(u, col) for j, col in enumerate(cols)]
        yield c.line, sum(weights), m, profile


def check_cover(group, obj, divisor):
    """Check a common profile and positive mixture mass for every remaining call."""
    assert divisor in (1, 2)
    for _, mass, m, profile in mixtures(group, obj):
        assert mass > 0
        for x, center in zip(m, profile, strict=True):
            assert (10000//divisor)*x-mass*S <= 10000*center <= 10000*x+mass*S


def check_set(by_line, obj, divisor):
    """A lower certificate uses one common integer denominator for all rows."""
    assert divisor in (1, 2)
    den = obj["den"]
    assert type(den) is int and den > 0
    rows = [decode(row, 61) for row in obj["w"]]
    lines = obj["lines"]
    assert len(set(lines)) == len(lines) == len(rows) >= 2
    calls = [by_line[i] for i in lines]
    assert len({(a.tag, a.n) for a in calls}) == 1
    assert all(sum(col) == 0 for col in zip(*rows, strict=True))
    minima = []
    for c, row in zip(calls, rows, strict=True):
        assert sum(abs(x) for x in row) <= den
        assert all(dot(row, column) == 0 for column in controls(c.p))
        worst = [min(x, divisor*x) for x in row]
        low = min(dot(worst, v) for v in verts(c.d))
        assert 10**8 * low >= 10001*divisor*den*S
        minima.append(low)
    return min(minima)/(divisor*den*S)


def verify(calls, panel, divisor):
    by_line = {a.line: a for a in calls}
    assert len(by_line) == len(calls) == 551
    used = []
    covered, packed = Counter(), Counter()
    removals = panel["delete"]
    assert len(set(removals)) == len(removals)
    print("Half retention" if divisor == 2 else "Full retention")
    print("Calls covering all admissible sets", *sorted(removals))
    for line in removals:
        covered[by_line[line].date] += 1
    groups = defaultdict(list)
    for a in calls:
        if not single(a) and a.line not in removals:
            groups[a.tag, a.n].append(a)
    tally = Counter()
    certified = set()
    for key, group in sorted(groups.items()):
        exclusion = simple(group)
        if exclusion is None:
            name = "%s/%d" % key
            check_cover(group, panel["bounds"][name], divisor)
            certified.add(name)
            print("Dual", name, len(group), "calls")
            exclusion = "dual"
        if exclusion == "exchange":
            print("Endpoint exchange", *key, len(group), "calls")
        tally[exclusion] += 1
    assert certified == set(panel["bounds"])
    print("Calls individually excluded", sum(single(c) for c in calls))
    print("Class exclusions after removal", sorted(tally.items()))
    for hit in panel["packing"]:
        value = check_set(by_line, hit, divisor)
        arms = [by_line[i] for i in hit["lines"]]
        used.extend(arms)
        packed[arms[0].date] += 1
        print("Disjoint", *hit["lines"], "minimum", f"{value:.9g}")
    assert all(a.tag != b.tag or abs(a.s-b.s) > 18 for a, b in combinations(used, 2))
    assert used and all(set(hit["lines"]) & set(removals) for hit in panel["packing"])
    print("Date, lower, upper")
    for day in sorted({a.date for a in calls}):
        assert packed[day] <= covered[day]
        print(day, packed[day], covered[day])
    print("All", sum(packed.values()), sum(covered.values()))
    print("Without 2 March 2015", sum(packed.values())-packed["15_061"],
          sum(covered.values())-covered["15_061"])
    linkage = {a.date: a.group for a in calls}
    for title, subset in (("Packing", packed), ("Cover", covered)):
        print(title, "dates and groups", len(subset), len({linkage[k] for k in subset}))
    assert len({x.line for x in used}) == len(used)
    return sum(packed.values()), sum(covered.values())


def extra_checks(calls, full, half, controls):
    """Independent controls and minimum comparison size on 19 March."""
    by_line = {a.line: a for a in calls}
    assert len({a.date for a in calls}) == 14
    assert len({a.group for a in calls}) == 7
    assert len({(a.date, a.group) for a in calls}) == 14
    assert len({(a.tag, a.date) for a in calls}) == 19
    assert sorted(full["delete"]) == [644, 817, 1074, 1434]
    assert half["delete"] == [644]
    assert any(x["lines"] == [162, 998, 1074] for x in full["packing"])
    assert any(x["lines"] == [444, 644] for x in half["packing"])
    print("Half-retention triple 644 838 845 minimum",
          f'{check_set(by_line, controls["halfTriple"], 2):.9g}')
    assert controls["halfTriple"]["lines"] == [644, 838, 845]
    for row in ([444, 644], [162, 998, 1074], [644, 838, 845]):
        assert all(abs(by_line[i].s-by_line[j].s) > 18 for i, j in combinations(row, 2))
    # A shared template contradicts simultaneous positive gains.
    equal = [by_line[162], by_line[1059]]
    assert simple(equal) == "common"
    v = pulse(27*T, 47*T)
    assert all(abs(27*T+47*T-6*S-2*a.d) <= 2*R for a in equal)
    assert any(v)
    print("Shared pulse at .70 s excludes the pair 162 1059")

    # Exclude a smaller comparison on the second date even without relying
    # on the census of triples. First show 1434 and 1334 must participate.
    group = [a for a in calls if (a.tag, a.n) == ("sw078a", 5) and not single(a)]
    assert len(group) == 22
    assert 1434 in full["delete"] and not any(
        a.line in full["delete"] and a.line != 1434 for a in group)
    check_cover([a for a in group if a.line != 1334], controls["omit1334"], 1)
    # After 1434, neither 1437 nor 1438 can meet the spacing rule.
    assert all(abs(by_line[i].s-by_line[1434].s) <= 18 for i in (1437, 1438))
    check_cover([a for a in group if a.line not in (1430, 1437, 1438)],
                controls["omit1430"], 1)
    forced = [by_line[i] for i in (1334, 1430, 1434)]
    assert all(a in group for a in forced)
    check_cover(forced, controls["triple"], 1)
    print("sw078a/5 needs 1334 1430 1434 and at least one more call")

"""Two-device return forecasts under altered wait weights, CPython 3.13.

Use --test or DATA. Reconstruct #469 on #244 clocks. Only aggregate
results are printed. Input pins refer to S19A and S06 version 2.
"""
from array import array
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from itertools import accumulate, pairwise, product
from math import exp, fsum, isfinite, log, log1p, sumprod
from pathlib import Path
from statistics import median_low, median_high
from struct import unpack_from
from typing import NamedTuple
import json
import sys
import zlib

S = 10**9  # nanoseconds per second
Q = S // 4
# Date, first tag, second tag, second minus first device time in ms (#244).
PAIRS = (("2014-04-29", "sw119a", "sw119b", -1870161),
         ("2015-03-19", "sw078a", "sw078c", -2466838),
         ("2015-03-31", "sw090a", "sw090b", -1449715),
         ("2015-04-01", "sw091a", "sw091b", -2000202))
OFFSETS = {a: 0 for _, a, _, _ in PAIRS} | {b: t*10**6 for _, _, b, t in PAIRS}
CSV_PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PINS = {
    "sw119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}


def source(path, pin):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 250_000_000:
        raise ValueError("Expected regular source file")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Input hash mismatch")
    return raw


def element(buf, pos):
    """MAT-v5 small or regular data element with payload and next offset."""
    kind, n = unpack_from("<HH", buf, pos)
    if n:
        assert n <= 4
        return kind, buf[pos+4:pos+4+n], pos+8
    n, = unpack_from("<I", buf, pos+4)
    start = pos+8
    assert start+n <= len(buf)
    return kind, buf[start:start+n], start+(n if kind == 15 else (n+7)//8*8)


def pressure(root, tag):
    year = "14" if tag.startswith("sw119") else "15"
    name = f"sw{year}_{tag[2:]}prh10.mat"
    raw = source(root / "S06" / name, PINS[tag])
    assert raw[126:128] == b"IM"
    pos, fields = 128, {}
    while pos < len(raw):
        kind, body, pos = element(raw, pos)
        if kind == 15:
            reader = zlib.decompressobj()
            block = reader.decompress(body, 128_000_000)
            assert reader.eof
            kind, body, _ = element(block, 0)
        assert kind == 14
        _, _, j = element(body, 0)
        _, shape, j = element(body, j)
        _, key, j = element(body, j)
        if key in (b"fs", b"p"):
            dtype, payload, _ = element(body, j)
            vec = array({1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}[dtype])
            vec.frombytes(payload)
            if sys.byteorder != "little":
                vec.byteswap()
            m, n = unpack_from("<II", shape)
            assert key not in fields and min(m, n) == 1 and len(vec) == m*n
            fields[key] = vec
    assert list(fields[b"fs"]) == [10]
    return fields[b"p"]


class Call(NamedTuple):
    line: int
    tag: str
    wearer: bool
    rec: str
    marks: tuple  # timestamps on the first tag's clock


class Tick(NamedTuple):
    origin: int
    target: int
    h: int
    x: tuple
    remote: bool
    local: bool
    y: int


def annotations(root, invalid=None):
    raw = source(root / "S19A" / "retagged.csv", CSV_PIN)
    data = DictReader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    # Round each decimal independently, then accumulate the integer gaps.
    by_tag = defaultdict(list)
    for i, r in enumerate(data, 2):
        tag = r["Tag"]
        if tag not in OFFSETS:
            continue
        assert data.line_num == i
        wearer = int(r["Whale"]) == 1
        assert wearer == (r["Focal"] == "1.0")
        start = round(S*Decimal(r["TsTo"]))-OFFSETS[tag]
        gaps = [round(S*Decimal(r.get("ICI"+str(j)) or "0")) for j in range(1, int(r["nClicks"]))]
        if not gaps or min(gaps) <= 0:
            assert not wearer
            if invalid is not None:
                invalid[tag] += 1
            continue
        marks = tuple(accumulate(gaps, initial=start))
        by_tag[tag].append(Call(i, tag, wearer, r["REC"], marks))
    return by_tag


def graph(left, right):
    """Build the role-blind graph once per date in a common time frame."""
    candidates = {}
    degree = Counter()
    for a in left:
        for b in right:
            x, y = a.marks[1:5], b.marks[1:5]
            if min(len(x), len(y)) < 4 or abs(y[0]-x[0]) > S//10:
                continue
            if all(abs((v-u)-(q-p)) <= S//1000 for (u, v), (p, q) in zip(pairwise(x), pairwise(y))):
                candidates[a, b] = (x[0], y[0])
                degree.update((a, b))
    anchors = [z for (a, b), z in candidates.items() if degree[a] == degree[b] == 1]
    links = defaultdict(set)
    for (a, b), (x, y) in candidates.items():
        d = [v-u for u, v in anchors if min(abs(u-x), abs(v-y)) > 30*S]
        if len(d) >= 4 and abs(2*(y-x)-median_low(d)-median_high(d)) <= S//5:
            links[a].add(b)
            links[b].add(a)
    return links


def match(g, c, t):
    """Require two-way uniqueness after both fifth marks become visible."""
    def visible(u):
        return [v for v in g.get(u, ()) if v.marks[4] <= t]

    dest = visible(c)
    if len(dest) == 1 and visible(dest[0]) == [c]:
        return dest[0]
    return None


def activity(calls, t):
    """Warning from the latest mark overall, count from each eligible row."""
    latest = [next(x for x in reversed(c.marks) if x <= t) for c in calls if c.marks[1] <= t]
    recent = bool(latest) and Q <= t-max(latest) < 2*S
    return recent, log1p(sum(2*S <= t-x <= 30*S for x in latest))


def motion(v, t):
    i = t*10//S
    assert 50 <= i < len(v) and isfinite(v[i]) and isfinite(v[i-50])
    return v[i]/10, (v[i]-v[i-50])/2


def enroll(own, other, lo, hi, p, flow=None):
    """Issue only within paired coverage, before the next marked start."""
    if flow is None:
        flow = Counter()
    w = sorted((c for c in own if c.wearer), key=lambda c: c.marks[0])
    local = [c for c in own if not c.wearer]
    remote = [c for c in other if c.wearer]
    b, a = own[0].tag, other[0].tag
    assert len({c.marks[0] for c in w}) == len(w)
    flow["wearer"] += len(w)
    flow["terminal"] += int(bool(w))
    for j, (c, next_call) in enumerate(pairwise(w)):
        start, end = c.marks[0], c.marks[-1]
        onset = next_call.marks[0]
        if c.rec != next_call.rec:
            flow["boundary"] += 1
            continue
        if not Q < onset - end <= 60*S:
            flow["out_of_range"] += 1
            continue
        gap = 10*S
        if j and w[j-1].rec == c.rec:
            gap = min(gap, start - w[j-1].marks[0])
        eligible = False
        for h in range(1, 21):
            t = end + Q*h
            if t >= onset:
                break
            if not lo <= t <= hi:
                flow["outside_ticks"] += 1
                continue
            eligible = True
            count = sum(t - 30*S <= u.marks[-1] <= t for u in w)
            warn, hist = activity(remote, t)
            x = (log(gap/S), (end-start)/S, len(c.marks)/5, log1p(count),
                 *motion(p[b], t + OFFSETS[b]), *motion(p[a], t + OFFSETS[a]), hist)
            yield Tick(c.line, next_call.line, h, x, warn, activity(local, t)[0], int(onset <= t+Q))
        flow["no_coverage"] += int(not eligible)


def groups(calls, origins, gap):
    """Group eligible origins on one date by successive aligned first marks."""
    batches = []
    previous = None
    for i in sorted(origins, key=lambda k: (calls[k].marks[0], k)):
        if previous is None or calls[i].marks[0] - previous >= gap*S:
            batches.append([])
        batches[-1].append(i)
        previous = calls[i].marks[0]
    return batches


def panel(left, right, p):
    """Return all ticks, double-credit sides by origin, and date-level checks."""
    lo = max(min(c.marks[0] for c in v) for v in (left, right))
    hi = min(max(c.marks[-1] for c in v) for v in (left, right))
    flow = Counter(wearer=0, terminal=0, boundary=0, out_of_range=0, outside_ticks=0, no_coverage=0)
    rows = [r for x, y in ((left, right), (right, left)) for r in enroll(x, y, lo, hi, p, flow)]
    calls = {c.line: c for c in left + right}
    g = graph(left, right)
    selected = defaultdict(list)
    for r in rows:
        selected[r.origin].append(r)
    excluded = ("terminal", "boundary", "out_of_range", "no_coverage")
    assert flow["wearer"] == len(selected) + sum(flow[k] for k in excluded)

    visible, first = {}, {}
    for i, wait in selected.items():
        c = calls[i]
        views = [match(g, c, c.marks[-1]+Q*r.h) for r in wait]
        links = set(views) - {None}
        assert len(links) <= 1
        if links:
            visible[i] = links.pop()
        if views[0] is not None:
            first[i] = views[0]

    # Assign weight from origins only. The first and second tags are physical.
    double = {i: v.line for i, v in visible.items() if v.wearer}
    assert all(i != j and double.get(j) == i for i, j in double.items())
    pairs = [(i, j) for i, j in double.items() if calls[i].tag == left[0].tag]
    assert len(double) == 2*len(pairs)
    side = {i: 0 for i, j in pairs} | {j: 1 for i, j in pairs}
    blocks = {}
    for gap in (10, 30, 60):
        sets = groups(calls, selected, gap)
        index = {i: k for k, ids in enumerate(sets) for i in ids}
        blocks[gap] = dict(groups=len(sets), largest=max(map(len, sets)),
                           with_pairs=len({index[i] for i, j in pairs}),
                           most_pairs=max(Counter(index[i] for i, j in pairs).values(), default=0),
                           separated=sum(index[i] != index[j] for i, j in pairs))

    # Full target links are retrospective checks only.
    targets = set()
    matched = same = joint = 0
    for i, j in pairs:
        u, v = selected[i], selected[j]
        a, b = calls[u[0].target], calls[v[0].target]
        linked = g.get(a) == {b} and g.get(b) == {a}
        bins = [r.h for r in u if r.y]
        agree = len(bins) == 1 and bins == [r.h for r in v if r.y]
        if linked:
            targets.add((a.line, b.line))
        matched += linked
        same += agree
        joint += linked and agree
    counts = dict(waits=len(selected), ticks=len(rows), hits=sum(r.y for r in rows),
                  warnings=sum(r.remote for r in rows), warned_hits=sum(r.remote*r.y for r in rows),
                  remote_only=sum(r.remote and not r.local for r in rows),
                  linked=len(visible), linked_first=len(first), double=len(double),
                  double_first=sum(c.wearer for c in first.values()), pairs=len(pairs),
                  matched_targets=matched, same_hit_bin=same, joint=joint,
                  target_pairs=len(targets), reused=len(targets.intersection(pairs)),
                  distinct_pairs=len(targets.union(pairs)),
                  flow=dict(flow), groups=blocks)
    return rows, side, counts


def eliminate(matrix, values):
    """Solve the small Schur system with partial pivoting."""
    n = len(values)
    a = [row+[v] for row, v in zip(matrix, values, strict=True)]
    for k in range(n):
        best = max(range(k, n), key=lambda j: abs(a[j][k]))
        a[k], a[best] = a[best], a[k]
        pivot = a[k][k]
        assert abs(pivot) > 1e-12
        a[k] = [v/pivot for v in a[k]]
        for j in range(n):
            if j != k:
                a[j] = [v-a[j][k]*z for v, z in zip(a[j], a[k])]
    return [r[-1] for r in a]


def cost(y, z):
    return max(0., z) - y*z + log1p(exp(-abs(z)))


def fit(rows, width, ridge=1., mass=None):
    """Two copies per full-weight tick. Return tick effects, coefficients, gradient."""
    assert ridge > 0
    penalty = 2*ridge
    if mass is None:
        mass = [1.]*len(rows)
    assert len(rows) == len(mass) and min(mass) > 0
    x = [(1.,) + r.x[:width] for r in rows]
    y = [r.y for r in rows]
    h = [r.h-1 for r in rows]
    by_tick = [[i for i, j in enumerate(h) if j == g] for g in range(20)]
    cols = list(zip(*x))
    assert 0 < sum(y) < len(y)
    b = [log(sum(y)/(len(y)-sum(y)))] + [0.]*width
    a = [0.]*20

    def objective(a, b):
        z = [a[j] + sumprod(row, b) for row, j in zip(x, h)]
        return z, sumprod(mass, map(cost, y, z)) + ridge*(sumprod(b[1:], b[1:]) + sumprod(a, a))

    def totals(v):
        return [fsum(v[i] for i in group) for group in by_tick]

    z, old = objective(a, b)
    for _ in range(50):
        p = [1/(1+exp(-v)) if v >= 0 else exp(v)/(1+exp(v)) for v in z]
        e = [m*(v-q) for m, v, q in zip(mass, y, p)]
        w = [m*q*(1-q) for m, q in zip(mass, p)]
        rhs = [u - penalty*v for u, v in zip(totals(e), a)]
        g = [sumprod(col, e) - (penalty*b[k] if k else 0.) for k, col in enumerate(cols)]
        error = max(map(abs, rhs+g))
        if error < 1e-9:
            assert abs(fsum(a)) < 1e-8
            return a, b, error
        # The indicator-by-indicator Hessian is diagonal D. Solve the
        # reduced system (X'WX + penalty - C D^-1 C') and recover the ticks.
        d = [v + penalty for v in totals(w)]
        c, schur = [], []
        for k, col in enumerate(cols):
            wc = [v*u for v, u in zip(col, w)]
            c.append(totals(wc))
            schur.append([sumprod(wc, u) for u in cols])
            if k:
                schur[k][k] += penalty
        for k, block in enumerate(c):
            scaled = [u/v for u, v in zip(block, d)]
            g[k] -= sumprod(scaled, rhs)
            schur[k] = [v - sumprod(scaled, u) for v, u in zip(schur[k], c)]
        db = eliminate(schur, g)
        da = [(u - sumprod(cj, db))/v for u, v, cj in zip(rhs, d, zip(*c))]
        for j in range(30):
            ta = [v + (2.0**-j)*u for v, u in zip(a, da)]
            tb = [v + (2.0**-j)*u for v, u in zip(b, db)]
            trial, new = objective(ta, tb)
            if new <= old + 1e-12*max(1., old):
                a, b, z, old = ta, tb, trial, new
                break
        else:
            raise ArithmeticError("No descent")
    raise ArithmeticError("No convergence")


def predict(rows, models):
    """Yield per-tick own/full losses, two warning gains and cross-model gain."""
    for r in rows:
        losses = []
        for tick, b, _ in models:
            z = tick[r.h-1] + sumprod((1.,) + r.x[:len(b)-1], b)
            losses.extend((cost(r.y, z), cost(r.y, z + log(.781)*r.remote)))
        own, ow, full, fw = losses
        yield own, full, own-ow, full-fw, own-fw


FIELDS = ("own_loss", "full_loss", "own_remote", "full_remote", "cross")


def regimes(days, side):
    """Integer copies per directed wait in training and scoring."""
    full = {}
    half = dict.fromkeys(side, 1)
    yield "original", full, full, False
    yield "test_half", full, half, False
    yield "train_half", half, full, False
    yield "both_half", half, half, False
    yield "scaled_train", half, full, True
    yield "scaled_both", half, half, True
    drop = dict.fromkeys(side, 0)
    yield "drop", drop, drop, False

    # Digits identify first or second tag in PAIRS order, skipping unpaired dates.
    active = [{r.origin for r in rows if r.origin in side} for rows in days.values()]
    active = [ids for ids in active if ids]
    for pattern in product((1, 2), repeat=len(active)):
        weights = {i: 2*int(side[i]+1 == pick)
                   for ids, pick in zip(active, pattern, strict=True) for i in ids}
        label = "direction_" + "".join(map(str, pattern))
        yield label, weights, weights, False


def replay(root):
    invalid, days, side = Counter(), {}, {}
    calls = annotations(root, invalid)
    for day, a, b, _ in PAIRS:
        p = {tag: pressure(root, tag) for tag in (a, b)}
        rows, mapping, counts = panel(calls[a], calls[b], p)
        assert not side.keys() & mapping.keys()
        side.update(mapping)
        days[day] = rows
        yield dict(stage="census", day=day, invalid=invalid[a]+invalid[b], **counts)

    results = defaultdict(dict)
    for held, test in days.items():
        others = [r for day, v in days.items() if day != held for r in v]
        train_ids = {r.origin for r in others}
        test_ids = {r.origin for r in test}
        assert train_ids.isdisjoint(test_ids)
        cache = {}
        for regime, training, scoring, scale in regimes(days, side):
            key = (scale, tuple(training.get(i, 2) for i in sorted(train_ids)))
            if key not in cache:
                train = [r for r in others for _ in range(training.get(r.origin, 2))]
                # Optional constant penalty per retained unit of training tick mass.
                ridge = len(train)/(2*len(others)) if scale else 1.
                models = [fit(train, width, ridge) for width in (6, 9)]
                cache[key] = list(predict(test, models)), ridge, max(m[2] for m in models)
            pred, ridge, grad = cache[key]
            w = [scoring.get(r.origin, 2) for r in test]
            n = sum(scoring.get(i, 2) for i in test_ids)
            scores = {k: sumprod(w, v)/n for k, v in zip(FIELDS, zip(*pred), strict=True)}
            check = scores["own_loss"] - scores["full_loss"] + scores["full_remote"]
            assert abs(scores["cross"] - check) < 1e-12
            results[regime][held] = scores
            yield dict(stage="score", day=held, regime=regime, wait_weight=n/2,
                       tick_weight=sum(w)/2, hit_weight=sumprod(w, [r.y for r in test])/2,
                       warning_weight=sumprod(w, [int(r.remote) for r in test])/2,
                       ridge=ridge, max_gradient=grad, **scores)
    for name, dates in results.items():
        # Omit each held-out score in turn, retaining all original fits.
        omit = {day: fsum(s["cross"] for d, s in dates.items() if d != day)/(len(dates)-1)
                for day in dates}
        means = {k: fsum(s[k] for s in dates.values())/len(dates) for k in FIELDS}
        yield dict(stage="mean", regime=name, omit_cross=omit, **means)


def test():
    # Reciprocal uniqueness is evaluated using both fifth-mark cutoffs.
    def call(i, delay=0):
        t = i*40*S+delay
        return Call(i, "tag", True, "r", tuple(t+j*Q for j in range(5)))

    left, right = [call(i) for i in range(6)], [call(i, S//1000) for i in range(6)]
    extra = call(0, S//20)
    g = graph(left, right+[extra])
    assert match(g, left[0], S) is None
    assert match(g, left[0], S+S//1000) == right[0]
    assert match(g, left[0], S+S//20) is None
    assert match(g, right[0], S+S//20) is None
    assert not graph(left[:4], right[:4])
    assert activity(left, Q-1) == (False, 0.)
    assert activity(left, S+Q) == (True, 0.)
    assert activity(left, 3*S) == (False, log(2))
    assert activity(left, 31*S) == (False, log(2))
    assert activity(left, 31*S+1) == (False, 0.)
    assert activity([call(0), call(0, Q)], S+Q) == (False, 0.)
    # Exact right-boundary start is included, never an issue on that start.
    _, a, b, _ = PAIRS[0]
    offset = OFFSETS[b]
    t = 20*S-offset
    own = [Call(i, a, True, "r", (u-Q, u)) for i, u in enumerate((t, t+3*Q))]
    pair = [Call(4, b, True, "r", (t-Q, t))]
    v = [0.]*300
    ticks = list(enroll(own, pair, 0, t+10*S, {a: [0.]*20000, b: v}))
    assert len(ticks) == 1 and ticks[0].h == 1 and ticks[0].y == 1 and ticks[0].remote
    assert motion(range(80), 6*S-1) == (5.9, 25.)
    # One unit-weight and one half-weight example per class.
    x = Tick(1, 2, 1, (-1.,), False, False, 0)
    y = Tick(3, 4, 1, (1.,), True, False, 1)
    # Scaling the common likelihood and penalty preserves both logits.
    model = fit([x, y]*3, 1)
    scaled = fit([x, y]*6, 1, 2.)
    assert abs(model[1][1]-scaled[1][1]) < 1e-10
    events = {c.line: c for c in left}
    assert len(groups(events, events, 40)) == 6 and len(groups(events, events, 41)) == 1
    a, b, _ = model
    assert max(map(abs, a+[b[0]])) < 1e-8 and abs(b[1]-3/(1+exp(b[1]))) < 1e-8
    for r, vals in zip((x, y), predict([x, y], [model, model]), strict=True):
        assert vals[0] == vals[1] and vals[2] == vals[3] == vals[4]
        assert (vals[2] < 0) == r.remote


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and --test or DATA")
    if sys.argv[1] == "--test":
        test()
        print(json.dumps({"synthetic":"passed"}))
    else:
        for record in replay(Path(sys.argv[1])):
            print(json.dumps(record, allow_nan=False, sort_keys=True))

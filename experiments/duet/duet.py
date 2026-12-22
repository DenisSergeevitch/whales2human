"""Forecast two conditional returns, with identical timing margins in every model."""

import csv
import functools
import hashlib
import itertools
import math
import operator
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import numpy as np
import xlrd
from scipy.optimize import brentq

DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
TEST = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
S = 1000000


def ticks(v):
    return int((Decimal(str(v)) * S).to_integral_value(rounding=ROUND_HALF_EVEN))


def verified(root):
    out = []
    for line in Path(__file__).with_name("inputs.tsv").read_text().splitlines():
        digest, name, _ = line.split("\t")
        f = Path(root) / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f"wrong release: {name}")
        out.append(f)
    return out


@dataclass(frozen=True)
class Call:
    rec: str
    i: int
    t: int
    who: int
    g: tuple
    dur: int


def data(root):
    files = verified(root)
    groups = {k: defaultdict(list) for k in ("fit", "later", "retag", "extra", "may")}
    for f in files:
        if f.suffix == ".xls":
            sheet = xlrd.open_workbook(str(f)).sheet_by_index(0)
            for j in range(1, sheet.nrows):
                v = sheet.row_values(j)
                ts = sorted(ticks(t) for t in v[4:] if t != "")
                if v[1] not in (0, 1) or len(ts) != v[0]:
                    raise ValueError((f.name, j))
                g = tuple(b - a for a, b in itertools.pairwise(ts))
                groups["may"][f.stem].append(
                    Call(f.stem, j + 1, ts[0], int(v[1]), g, ts[-1] - ts[0])
                )
            continue
        with f.open(encoding="utf-8-sig", newline="") as fp:
            for j, v in enumerate(csv.DictReader(fp), 2):
                rec = v["REC"]
                tag = rec[:6]
                n = int(v["nClicks"])
                if f.name == "dialogues.csv":
                    key = "fit" if tag in DEV else "later" if tag in TEST else None
                else:
                    key = (
                        "extra" if tag == "sw103a" else "retag" if tag in TEST else None
                    )
                if not key:
                    continue
                g = tuple(ticks(v.get(f"ICI{k}") or "0") for k in range(1, n))
                dur = sum(g) if all(q > 0 for q in g) else ticks(v["Duration"])
                groups[key][rec].append(
                    Call(rec, j, ticks(v["TsTo"]), int(v["Whale"]), g, dur)
                )
    return {
        k: [sorted(calls, key=lambda e: (e.t, e.i)) for rec, calls in sorted(d.items())]
        for k, d in groups.items()
    }


STEP = 250000
HORIZON = 8 * S


@dataclass
class Case:
    a: Call
    b: Call
    x: tuple
    same: bool
    future: tuple = (None, None)

    @property
    def tag(self):
        return self.a.rec[:6]

    @property
    def key(self):
        return self.a.rec, self.a.i, self.b.i

    @property
    def z(self):
        return self.b.t + 600000

    @property
    def ij(self):
        return tuple(
            None if e is None else (e.t - self.z - 1) // STEP for e in self.future
        )

    @property
    def complete(self):
        return None not in self.future


def active(prior, start, decision):
    # Only a visible click can establish overlap, not the mark's eventual end.
    click = prior.t
    for gap in prior.g:
        if gap <= 0 or click + gap > decision:
            break
        click += gap
        if click >= start:
            return True
    return False


def issue(seq, k, counts=None):
    def fail(s):
        if counts is not None:
            counts[s] += 1

    a, b = seq[k : k + 2]
    z = b.t + 600000
    if (k > 0 and seq[k - 1].t == a.t) or (k + 2 < len(seq) and seq[k + 2].t == b.t):
        return fail("tie")
    if a.who == b.who:
        return fail("same")
    if not 20000 < b.t - a.t <= 1500000:
        return fail("lag")
    if not all(v.g and 20000 <= v.g[0] <= 600000 for v in (a, b)):
        return fail("opening")
    for c in seq[k + 2 :]:
        if c.t > z:
            break
        if c.who in (a.who, b.who):
            return fail("restart")
    features = []
    for v in (a, b):
        prev = [u for u in seq[:k] if u.who == v.who]
        if any(active(u, v.t, z) for u in prev):
            return fail("active")
        period = min(10, (v.t - prev[-1].t) / S) if prev else 10
        features.append(
            (
                (z - v.t) / S,
                math.log(v.g[0] / S),
                math.log(period),
                min(4, sum(u.t > v.t - 10 * S for u in prev)),
                int(v.who == 1),
            )
        )
    count = min(12, sum(z - 10 * S < c.t <= z for c in seq))
    x = tuple(features[i] + features[1 - i] + (count,) for i in range(2))
    g = a.g[0], b.g[0]
    return Case(a, b, x, max(g) * 5 <= 6 * min(g))


def build(clips, delta=0, counts=None, space=False):
    rows = []
    for clip in clips:
        seq = sorted(
            [replace(c, t=c.t + delta) if c.who == 1 else c for c in clip],
            key=lambda c: (c.t, c.i),
        )
        reserved = -math.inf
        for k in range(len(seq) - 1):
            r = issue(seq, k, counts)
            if not r or (space and r.a.t <= reserved):
                continue
            reserved = r.z + HORIZON
            found = {}
            for e in seq[k + 2 :]:
                if e.t > reserved:
                    break
                if e.t > r.z:
                    found.setdefault(e.who, e)
            r.future = found.get(r.a.who), found.get(r.b.who)
            rows.append(r)
    return rows


def strict(r):
    if not r.complete:
        return False
    for a, b in ((r.a, r.b), r.future):
        if not a.g or not b.g or min(a.g + b.g) <= 0:
            return False
        if len(a.g) == len(b.g) and all(
            abs(i - j) < 2000 for i, j in zip(a.g, b.g, strict=False)
        ):
            return False
        if any(
            abs(i - j) <= 2000
            for i in np.cumsum((a.t, *a.g))
            for j in np.cumsum((b.t, *b.g))
        ):
            return False
    return all(v.t + v.dur < u.t for v, u in zip((r.a, r.b), r.future, strict=False))


def eligible(rows):
    return [r for r in rows if r.complete]


INDEX = np.arange(32)
DIFF = INDEX[:, None] - INDEX
NEAR = abs(DIFF) <= 2
SMOOTH = np.exp(-0.5 * DIFF**2)
SMOOTH /= SMOOTH.sum(1, keepdims=True)


def clock(train, tests):
    x = np.array([r.x for r in train])
    y = np.array([r.ij for r in train])
    scale = x.std(axis=0)
    scale[np.ptp(x, axis=0) == 0] = 1
    result = np.empty((len(tests), 2, 32))
    for n, r in enumerate(tests):
        inds = np.argsort(
            np.sum(((x - r.x) / scale) ** 2, axis=2), axis=0, kind="stable"
        )[:40]
        for k in range(2):
            hist = 0.1 + SMOOTH[y[inds[:, k], k]].sum(axis=0)
            result[n, k] = hist / hist.sum()
    return result


def balance(kernel, u, v):
    # Scaling only the rows and columns preserves every interaction odds ratio.
    t = kernel.astype(float)
    for _ in range(100):
        t *= (u / t.sum(1))[:, None]
        t *= v / t.sum(0)
        if max(np.max(abs(t.sum(1) - u)), np.max(abs(t.sum(0) - v))) < 1e-13:
            return t
    raise ArithmeticError("IPF did not converge")


AS_WRITTEN = False


def laws(u, v, lag, same):
    # Return period of A minus return period of B. See challenge.md.
    offset = -lag if AS_WRITTEN else lag
    common = 1.0 + (abs(DIFF * STEP + offset) <= 750000)
    duet = common * (1.0 + NEAR)
    one = balance(common, u, v)
    two = balance(duet, u, v)
    three = balance(duet * (1.0 + NEAR), u, v) if same else two
    return np.stack([np.outer(u, v), one, two, three])


def parts(t, i, j):
    total = np.log2(t[2, i, j] / t[1, i, j])
    if i == j:
        return total, 0.0
    a = t[:, i, i + 1 :] if i < j else t[:, j + 1 :, j]
    first = np.log2(a[2].sum() / a[1].sum())
    return first, total - first


def optimum(ratio, w):
    direction = ratio - 1

    def derivative(a):
        return w @ (direction / (1 + a * direction))

    if derivative(0) <= 0:
        return 0, 0
    a = 1 if derivative(1) >= 0 else brentq(derivative, 0, 1)
    return a, w @ np.log2(1 + a * direction)


@dataclass
class Forecast:
    r: Case
    t: np.ndarray


def forecast(train, tests):
    return [
        Forecast(r, laws(u, v, r.b.t - r.a.t, r.same))
        for r, (u, v) in zip(tests, clock(train, tests), strict=False)
    ]


def groups(rows, fn):
    g = defaultdict(list)
    for x in rows:
        g[fn(x)].append(x)
    return g


def weights(v):
    counts = Counter(f.r.tag for f in v)
    return np.array([1 / (len(counts) * counts[f.r.tag]) for f in v])


def scores(v):
    w = weights(v)
    labels = [f.r.ij for f in v]
    near = np.array([NEAR[i, j] for i, j in labels], int)
    p = np.array([f.t[:, i, j] for f, (i, j) in zip(v, labels, strict=False)])
    q = np.array([f.t[:, NEAR].sum(axis=1) for f in v])
    loss = -w @ np.log2(p)
    a, b = w @ np.array(
        [parts(f.t, i, j) for f, (i, j) in zip(v, labels, strict=False)]
    )
    ratio = p[:, 2] / p[:, 1]
    oracle = optimum(ratio, w)
    expected = w @ np.array([np.sum(f.t[2] * np.log2(f.t[2] / f.t[1])) for f in v])
    return {
        "n": len(v),
        "d": len({f.r.tag for f in v}),
        "near": int(near.sum()),
        "exact": sum(abs(f.r.future[1].t - f.r.future[0].t) <= 500000 for f in v),
        "same": sum(f.r.same for f in v),
        "wins": int((ratio > 1).sum()),
        "gain": loss[1] - loss[2],
        "base": loss[0] - loss[2],
        "extra": loss[2] - loss[3],
        "first": a,
        "left": b,
        "exp": expected,
        "oracle": oracle,
        "loss": loss,
        "q": q.sum(axis=0),
        "brier": w @ ((q - near[:, None]) ** 2),
    }


def floats(x):
    return " ".join(f"{q:.7f}" for q in x)


def display(name, v, long=False):
    if not v:
        print(name, "empty")
        return
    s = scores(v)
    print(
        name,
        *(s[k] for k in ("n", "d", "near", "exact", "same", "wins")),
        floats([s[k] for k in ("gain", "base", "extra", "first", "left", "exp")]),
    )
    if long:
        for k in ("loss", "q", "brier", "oracle"):
            print(" ", k, floats(s[k]))
        u = [f for f in v if f.r.ij[0] != f.r.ij[1]]
        if u:
            w = weights(u)
            losses = []
            hits = []
            for f in u:
                i, j = f.r.ij
                t = f.t
                row = t[:, i, i + 1 :] if i < j else t[:, j + 1 :, j]
                row = row / row.sum(axis=1, keepdims=True)
                losses.append(-np.log2(row[:, abs(i - j) - 1]))
                hits.append(row[:, :2].sum(1))
            print(
                " after first bin: follow/untied",
                sum(NEAR[f.r.ij] for f in u),
                len(u),
                "bits",
                floats(w @ np.array(losses)),
                "expected close",
                floats(np.sum(hits, axis=0)),
            )
            print(
                " same-bin",
                len(v) - len(u),
                "exact ties",
                sum(f.r.future[0].t == f.r.future[1].t for f in v),
            )


def rotate(v, n=1999):
    rng = np.random.default_rng(142211)
    w = weights(v)
    j = np.array([f.r.ij[1] for f in v])
    indices = np.arange(len(v))
    table = np.array([np.log2(f.t[2, f.r.ij[0]] / f.t[1, f.r.ij[0]]) for f in v])
    blocks = groups(indices, lambda k: (v[k].r.a.rec, v[k].r.a.who, v[k].r.b.who))
    moves = [u for u in blocks.values() if np.ptp(j[u]) > 0]
    actual = w @ table[indices, j]
    null = []
    for _ in range(n):
        jj = j.copy()
        for u in moves:
            jj[u] = np.roll(j[u], rng.integers(len(u)))
        null.append(w @ table[indices, jj])
    movable = [v[i] for u in moves for i in u]
    tail = (1 + sum(a >= actual - 1e-12 for a in null)) / (n + 1)
    return len(movable), tail, movable, np.quantile(null, [0.025, 0.5, 0.975])


def audit(key, clips):
    counts = Counter()
    v = build(clips, counts=counts)
    q = eligible(v)
    print(
        key,
        "clips/marks/clicks",
        len(clips),
        sum(map(len, clips)),
        sum(len(c.g) + 1 for e in clips for c in e),
        "excluded",
        dict(sorted(counts.items())),
        "issued/scored/excerpts",
        len(v),
        len(q),
        len({r.a.rec for r in q}),
    )
    for match in [False, True]:
        h = Counter(
            (r.future[0] is not None, r.future[1] is not None)
            for r in v
            if r.same == match
        )
        print(
            " match",
            match,
            "both/A only/B only/neither",
            *[h[p] for p in ((1, 1), (1, 0), (0, 1), (0, 0))],
        )
    return q


def run(root):
    d = data(root)
    cohorts = {k: audit(k, clips) for k, clips in d.items()}
    train = cohorts["fit"]
    panels = {k: forecast(train, v) for k, v in cohorts.items() if k != "fit"}
    panels["fit"] = functools.reduce(
        operator.iadd,
        (
            forecast(
                [r for r in train if r.tag != tag], [r for r in train if r.tag == tag]
            )
            for tag in DEV
        ),
        [],
    )
    print(
        "rows dates near exact500 openingMatch wins | duet-pace gain, duet-product gain, extra gain, first, remainder, expected gain (bits)"
    )
    print("loss/q/brier: product pace duet extra; oracle: weight bits")
    for k in d:
        v = panels[k]
        display(k, v, True)
        for tag, g in sorted(groups(v, lambda f: f.r.tag).items()):
            display(" " + tag, g)
        display(" matched", [f for f in v if f.r.same])
        display(" unmatched", [f for f in v if not f.r.same])
    v = panels["later"]
    by = groups(v, lambda f: f.r.tag)
    deletions = []
    for tag in sorted(by):
        u = [f for f in v if f.r.tag != tag]
        s = scores(u)
        deletions.append((s["gain"], s["extra"]))
        print("omit", tag, floats(deletions[-1]))
    lean = forecast([r for r in train if r.tag != "sw061b"], cohorts["later"])
    display("refit without sw061b", lean)
    for k in ("later", "fit"):
        u = panels[k]
        display("strict " + k, [f for f in u if strict(f.r)])
        keys = {r.key for r in build(d[k], space=True)}
        display("disjoint " + k, [f for f in u if f.r.key in keys])
        print(" disjoint issued", len(keys))

    def loc(r):
        return (*r.key, r.future[0].i, r.future[1].i)

    known = {loc(f.r) for f in v}
    for delta in (-20000, 20000):
        v2 = build(d["later"], delta)
        q = eligible(v2)
        display("clock " + str(delta), forecast(train, q))
        print(
            " issued, shared issue+target keys",
            len(v2),
            len(known & {loc(r) for r in q}),
        )
    moved, tail, movable, null = rotate(v)
    display("movable", movable)
    print("rotation n/tail/null 2.5/50/97.5%", moved, f"{tail:.5f}", floats(null))
    for fn in (max, min):
        f = fn(v, key=lambda f: sum(parts(f.t, *f.r.ij)))
        i, j = f.r.ij
        print(
            "example",
            fn.__name__,
            *loc(f.r),
            "bins",
            i,
            j,
            "duet/pace bits",
            floats([sum(parts(f.t, i, j))]),
            "observed probabilities",
            floats(f.t[:, i, j]),
        )
    s = scores(v)
    dev = scores(panels["fit"])
    low = np.min(deletions, axis=0)
    enough = (
        s["n"] >= 50
        and s["d"] >= 4
        and min(s["near"], s["n"] - s["near"]) >= 10
        and len(train) >= 100
        and moved >= 20
    )
    win = (
        s["gain"] >= 0.03
        and min(s["base"], dev["gain"], low[0], scores(lean)["gain"]) > 0
        and tail <= 0.05
    )
    print("primary", ("candidate" if win else "retire") if enough else "inconclusive")
    support = s["same"] >= 20 and len({f.r.tag for f in v if f.r.same}) >= 3
    print(
        "opening",
        (
            "candidate"
            if s["extra"] >= 0.01 and min(low[1], dev["extra"]) > 0
            else "retire"
        )
        if support
        else "inconclusive",
    )


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[2:] not in ([], ["--as-written"]):
        raise SystemExit("usage: duet.py DATA [--as-written]")
    AS_WRITTEN = len(sys.argv) == 3
    run(sys.argv[1])

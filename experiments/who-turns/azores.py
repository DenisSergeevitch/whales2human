#!/usr/bin/env python3
"""The test on other whales that plan.md fixes in advance: seven tags off the Azores, August 2010, read from a drawing of a thesis (S300Z).

    python3 azores.py grid     S19A.csv S06      the Dominica tags on the grid of that drawing: what its grain does, and 24 artificial pages with calls at random seconds
    python3 azores.py states   PAGE68.svg        the calls that count, and what the moment alone foretells there
    python3 azores.py rehearse PAGE68.svg [N]    false alarms and power with N sets of stand-ins for these calls
    python3 azores.py score    PAGE68.svg        the one count

PAGE68.svg: pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg (poppler 26.04.0), as in ../coda-then-stays/figure.py by @ponikarovskii, which
reads the lines and marks. Only "score" looks at what a whale does after a real call. "states" and "rehearse" are to be public before it."""
import hashlib, pathlib, sys, tempfile
if "--help" in sys.argv or len(sys.argv) < 3: raise SystemExit(__doc__)
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "coda-then-stays")]
import turns
from turns import Record, START

COLUMN, ROW = 3600 / 56.324, 14.9            # s and m: one step of the drawing across and down
PAGE = "04cf845cabf8a7a7693ca080fbe032353262949dd612a5b8e2a0fd80ff6462f9"


def record(tag, x, z, marks):
    """Corners of the drawn line (column, metres) and columns with a coda, as a record second by second. The depth lies on the straight line
    between neighbouring corners. Of several corners in a column the last counts. A coda fills its column, so the forecast is made at its end."""
    last = {}
    for k in np.argsort(x, kind="stable"): last[x[k]] = z[k]
    col = np.array(sorted(last)); first = col[0]; r = object.__new__(Record)
    r.follow(tag, np.interp(np.arange(int((col[-1] - first) * COLUMN) + 1) / COLUMN, col - first, [last[c] for c in col]),
             [((c - first) * COLUMN, (c - first + 1) * COLUMN, "own", -1 - k, True) for k, c in enumerate(sorted(set(marks))) if c >= first]); return r


def azores(page, made_up=False):
    if not made_up and hashlib.sha256(open(page, "rb").read()).hexdigest() != PAGE: print("note: not the page68.svg of T-2139, another version of the file or of poppler")
    from figure import whales
    T = {}
    for k, pieces in whales(page).items():
        for n, (x, z, marks) in enumerate(pieces):
            if len(x): name = f"pm10_{k}" + (f"_{n + 1}" if n else ""); T[name] = record(name, x, z, [c for c, _ in marks])
    return T


def show(T, name):
    C = turns.calls(T); x = turns.cases(T, C, ("own",), real=False); days, _, f, _ = turns.lot(x, np.random.default_rng(1), 10); g = turns.lot(turns.cases(T, C, ("own",), real=False, minutes=True), np.random.default_rng(1), 10)[2]
    print(f"{name}: {len(T)} records on {len({r.day for r in T.values()})} days, {sum(len(r.parts) - 1 for r in T.values())} cycles, {sum(r.n for r in T.values()) / 3600:.0f} h in which 18 minutes follow")
    print(f"   {len(C)} first calls after half an hour without one, {sum(T[t].state[m] != START for t, m, *_ in C)} at a known point of the dive, {len(x)} on {len(days)} days with 10 alike moments or more")
    print(f"   from such moments without a call the net way is {f.sum():+.3f}, if every minute alike counts the same {g.sum():+.3f}; after any full minute {np.mean(np.concatenate([[r.net(t) for t in range(0, r.n, 60)] for r in T.values() if r.n])):+.3f}")
    return C, x


def draw(records, page, rng):
    """A page as in the thesis, from seven records of ours and with twelve codas each at RANDOM seconds. No real call is used. Returns these seconds."""
    from figure import AXIS, HOUR0, HOUR
    out, at = ["<svg>"], []; how = 'transform="matrix(1,0,0,1,0,0)" fill="none" stroke-width="0.14"'
    for (zero, kilo), r in zip(AXIS.values(), records):
        across = lambda s: np.floor(HOUR0 + s / 3600 * HOUR + .5); down = lambda z: np.round(zero - z * (zero - kilo) / 1000)
        x, y = across(np.arange(len(r.p))), down(r.p); keep = np.r_[True, (np.diff(x) != 0) | (np.diff(y) != 0)]; x, y = x[keep], y[keep]
        out += [f'<path {how} stroke="rgb(31.37%, 31.37%, 31.37%)" d="M ' + " L ".join(f"{u:.0f} {v:.0f}" for u, v in zip(x[k:k + 401], y[k:k + 401])) + '"/>' for k in range(0, len(x) - 1, 400)]
        at.append(np.sort(rng.choice(len(r.p), 12)))
        for u, v in zip(across(at[-1]), down(r.p[at[-1]])): out.append(f'<path {how} stroke="rgb(87.06%, 49.02%, 0%)" d="M {u + 3:.0f} {v} C {u + 3:.0f} {v + 2} {u - 3:.0f} {v + 2} {u - 3:.0f} {v} C {u - 3:.0f} {v - 2} {u + 3:.0f} {v - 2} {u + 3:.0f} {v} Z"/>')
    open(page, "w").write("\n".join(out + ["</svg>"])); return at


def artificial(T, pages=24):
    """Is such a page read as it was drawn, and does the test lean to one side when the calls mean nothing?"""
    big = sorted(T.values(), key=lambda r: -len(r.p))[:7]; more = []; print(f"{pages} artificial pages: the seven longest of these records, drawn as in the thesis, with twelve codas each at random seconds")
    with tempfile.TemporaryDirectory() as d:
        for seed in range(1, pages + 1):
            at = draw(big, f"{d}/page.svg", np.random.default_rng(seed)); A = azores(f"{d}/page.svg", True); two = []
            for k, (_, _, rule) in enumerate(turns.WAYS): _, s, f, D = turns.lot(turns.cases(A, turns.calls(A), ("own",), **rule), np.random.default_rng([turns.SEED, 0] + [1] * k), 10000); two.append(turns.answer(s, f, D))
            more.append((two[0][0], two[1][0], turns.word([w[1:] for w in two])))
            if seed > 1: continue
            for name, r, s in zip(sorted(A), big, at):               # the first page, whale by whale, as far as each is one record
                if f"{name}_2" in A: continue
                n = min(len(A[name].p), len(r.p)); off = np.abs(A[name].p[:n] - r.p[:n]); end = np.array(sorted(c[1] for c in A[name].codas)); late = [end[end >= k - COLUMN].min() - k for k in s]
                print(f"   {name}: depth off by {np.median(off):.0f} m (median), {np.quantile(off, .95):.0f} m or less in 95% of the seconds | {len(end)} of 12 codas in a column of their own, the end of the column {min(late):.0f} to {max(late):.0f} s after the coda")
    m, k, words = zip(*more); print(f"   the calls mean nothing, and the test says \"more\" on {sum(w[:4] == 'more' for w in words)} of {pages} pages and \"less\" on {sum(w[:4] == 'less' for w in words)}; more by {np.mean(m):+.3f} on average, {np.mean(k):+.3f} with every minute alike (always the same seven records)")


def grid(table, folder):
    T = turns.load(table, folder); A, B = {}, {}
    for tag, r in T.items():
        own = [c for c in r.codas if c[2] == "own"]; A[tag] = object.__new__(Record); A[tag].follow(tag, r.p, own)
        col = np.floor(np.arange(len(r.p)) / COLUMN + .5); row = np.round(r.p / ROW); keep = np.r_[True, (np.diff(col) != 0) | (np.diff(row) != 0)]
        B[tag] = record(tag, col[keep], row[keep] * ROW, [col[int(c[0])] for c in own])
    show(A, "Dominica second by second, calls of the wearer only"); C, _ = show(B, "the same on the grid of the drawing")
    pairs = [(t, m, min((abs(m - k), k) for g, k, *_ in turns.calls(A) if g == t)) for t, m, *_ in C if any(g == t for g, *_ in turns.calls(A))]; near = [(t, m, k) for t, m, (d, k) in pairs if d <= 130]
    print(f"   {len(near)} of the {len(C)} calls are the same, the point of the dive is the same at {sum(A[t].state[k] == B[t].state[m] for t, m, k in near)} of them"); artificial(T)


def score(T):
    x = turns.cases(T, turns.calls(T), ("own",))
    if len(x) < 8 or len({c[0] for c in x}) < 3: return print(f"NO DECISION: {len(x)} calls on {len({c[0] for c in x})} days, the plan asks for 8 on 3")
    (days, s, f, *_), _ = turns.both(T, turns.calls(T), "own", 0); n = len(days)
    for k, d in enumerate(days): print(f"    {d}  {sum(c[0] == d for c in x):2d} calls, seen {n * s[k]:+.2f}, foretold {n * f[k]:+.2f}")
    print("  Without a vote"); turns.line("leaves the surface 6 to 12 min after the call", turns.cases(T, turns.calls(T), ("own",), Record.leaves), np.random.default_rng([turns.SEED, 0, 1]))
    for d in days: turns.line(f"without {d}", [c for c in x if c[0] != d], np.random.default_rng([turns.SEED, 0, 1]))


if __name__ == "__main__":
    job, *rest = sys.argv[1:]
    if job == "grid": grid(*rest[:2])
    elif job == "states": show(azores(rest[0]), "Azores")
    elif job == "rehearse": turns.rehearse(azores(rest[0]), int(rest[1]) if len(rest) > 1 else 400)
    elif job == "score": score(azores(rest[0]))
    else: raise SystemExit(__doc__)

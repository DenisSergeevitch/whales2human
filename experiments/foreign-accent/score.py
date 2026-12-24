"""Do whales sound more like a neighbouring clan just after it was near than just before? See plan.md.

  score.py --selftest
  score.py FILE --describe    days, clans and places, nothing about the calls
  score.py FILE --power       planted copying, with before and after dealt out at random
  score.py FILE --score       the one planned score
FILE is pacific_coda_data.csv, kept outside the repository (digest in inputs.sha256).
"""
import csv, datetime, hashlib, itertools, math, os, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import numpy as np

HERE = Path(__file__).resolve().parent
DAYS, KM, CODAS, PRIOR, SEED = 7, 300.0, 10, 50.0, 20261223


# ------------------------------------------------------------------ days of one clan at one place

def read(path):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == (HERE / "inputs.sha256").read_text().split()[0], "another version"
    rows = []
    for r in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        try:
            date = datetime.date.fromisoformat(r["date"])
        except ValueError:
            continue
        if r["clan_name"] != "#N/A":
            rows.append((date, r["clan_name"], r["loc"], float(r["latitude"]), float(r["longitude"]), (r["nclicks"], r["coda_type"])))
    return rows


class Calls:
    """Counts of forms (number of clicks and the authors' type) for every day with ten codas of one clan at one place."""

    def __init__(self, rows):
        forms = {f: i for i, f in enumerate(sorted({r[5] for r in rows}))}
        days = defaultdict(list)
        for r in rows:
            days[r[:3]].append(r)
        self.days = {k: v for k, v in days.items() if len(v) >= CODAS}
        self.place = {k: (np.mean([r[3] for r in v]), np.mean([r[4] for r in v])) for k, v in self.days.items()}
        self.count = {k: np.bincount([forms[r[5]] for r in v], minlength=len(forms)).astype(float) for k, v in self.days.items()}
        self.clans, self.forms = sorted({k[1] for k in self.days}), len(forms)

    def km(self, a, b):
        (y, x), (v, u) = self.place[a], self.place[b]
        return 111.2 * math.hypot(y - v, (x - u) * math.cos(math.radians((y + v) / 2)))

    def profile(self, clan, block):
        """How the clan divides its codas over the forms at all OTHER places and years, days weighing the same."""
        p = [c / c.sum() for k, c in self.count.items() if k[1] == clan and (k[0].year, k[2]) != block]
        return (np.mean(p, 0) * PRIOR + 1 / self.forms) / (PRIOR + 1) if p else None


def cases(calls, days=DAYS, km=KM):
    """(listener's day, neighbour clan, +1 after or -1 before, place-year, the neighbour's days). One-sided days only."""
    out = []
    for x in calls.days:
        for clan in calls.clans:
            near = [y for y in calls.days if y[1] == clan != x[1] and abs((y[0] - x[0]).days) <= days and calls.km(x, y) <= km]
            sides = {np.sign((x[0] - y[0]).days) for y in near}
            if sides in ({1}, {-1}):
                out.append((x, clan, int(sides.pop()), (x[0].year, x[2]), near))
    return out


# ------------------------------------------------------------------ how much a day leans towards the neighbour

def lean(calls, found):
    """Mean log ratio of the neighbour's use of a form over the own clan's, for the listener's codas and the neighbour's own."""
    keep, value, target = [], [], []
    for c in found:
        own, other = calls.profile(c[0][1], c[3]), calls.profile(c[1], c[3])
        if own is not None and other is not None:
            ratio, theirs = np.log(other / own), sum(calls.count[y] for y in c[4])
            keep.append(c)
            value.append(calls.count[c[0]] @ ratio / calls.count[c[0]].sum())
            target.append(theirs @ ratio / theirs.sum())
    return keep, np.array(value), np.array(target)


class Contrast:
    """After minus before within listener clan and neighbour clan, for every way of swapping the sides of whole place-years."""

    def __init__(self, found, swaps=True):
        self.side = np.array([c[2] for c in found])
        years = sorted({c[3] for c in found})
        self.year = np.array([years.index(c[3]) for c in found])
        self.years = years
        pairs = sorted({(c[0][1], c[1]) for c in found})
        if not swaps:
            flips = np.ones((1, len(years)))
        elif len(years) <= 16:
            flips = np.array(list(itertools.product((1, -1), repeat=len(years))))
        else:
            flips = np.random.default_rng(SEED).choice((1, -1), (20000, len(years)))
            flips[0] = 1
        sides = flips[:, self.year] * self.side
        part, total = np.zeros(sides.shape), np.zeros((len(sides), 1))
        for p in pairs:                                                # the contrast is linear in the values: one row per swap
            m = [i for i, c in enumerate(found) if (c[0][1], c[1]) == p]
            x, y = (sides[:, m] > 0) * 1.0, (sides[:, m] < 0) * 1.0
            n, k = x.sum(1, keepdims=True), y.sum(1, keepdims=True)
            weight = n * k / np.maximum(n + k, 1)
            part[:, m] = weight * (x / np.maximum(n, 1) - y / np.maximum(k, 1))
            total += weight
        self.rows = part / np.maximum(total, 1e-12)

    def __call__(self, value):
        return self.rows @ value


def result(found, value, target):
    con = Contrast(found)
    all_ = con(value)
    seen, up = all_[0], (all_ >= all_[0] - 1e-12).mean()
    full = con(np.where(con.side > 0, target, value))[0]                 # the contrast if after-days were the neighbour's calls

    def limit(sign):
        """Largest (or smallest) share of borrowed codas that the swaps do not reject at one-sided 5%."""
        lo, hi = -3.0, 0.999
        for _ in range(24):
            mid = (lo + hi) / 2
            rest = con(np.where(con.side > 0, (value - mid * target) / (1 - mid), value))   # take the borrowed codas out
            kept = ((rest <= rest[0] + 1e-12) if sign > 0 else (rest >= rest[0] - 1e-12)).mean() > 0.05
            lo, hi = (mid, hi) if (kept == (sign > 0)) else (lo, mid)
        return (lo + hi) / 2

    return dict(cases=len(found), after=int((con.side > 0).sum()), years=len(con.years), seen=seen, share=seen / full, p=up,
                low=limit(-1), high=limit(1), con=con)


def leave_out(found, value, target):
    year = [c[3] for c in found]
    out = {}
    for y in sorted(set(year)):
        k = [i for i in range(len(found)) if year[i] != y]
        con = Contrast([found[i] for i in k], swaps=False)
        out[y] = con(value[k])[0] / con(np.where(con.side > 0, target[k], value[k]))[0]
    return out


def reading(r, without, placebo):
    if r["p"] <= 0.05 and min(without.values()) > 0 and r["seen"] > placebo:
        return "CARRIED OVER"
    return "NO BORROWING AS LARGE AS 25%" if r["high"] < 0.25 else "UNDETERMINED"


def show(name, r):
    print(f"{name:44s} {r['cases']:3d} days ({r['after']} after) in {r['years']:2d} place-years | share borrowed {r['share']:+.1%} "
          f"({r['low']:+.0%} to {r['high']:+.0%}, each limit one-sided 95%), p {r['p']:.3f}", flush=True)


def absent(calls, found):
    """The same days and sides, but against clans that were never recorded at that place in that year."""
    here = defaultdict(set)
    for k in calls.days:
        here[k[0].year, k[2]].add(k[1])
    out = []
    for x, _, side, year, _ in found:
        for clan in calls.clans:
            if clan not in here[year]:
                out.append((x, clan, side, year, [y for y in calls.days if y[1] == clan]))
    return out


# ------------------------------------------------------------------ planted copying

def share_out(*inputs):
    global SHARED
    SHARED = inputs


def world(job):
    (calls, found), (share, k) = SHARED, job
    rng = np.random.default_rng((SEED, k))
    flip = {y: rng.choice((1, -1)) for y in sorted({c[3] for c in found})}
    found = [c[:2] + (c[2] * flip[c[3]],) + c[3:] for c in found]
    keep, value, target = lean(calls, found)
    if share:
        for i, c in enumerate(keep):
            if c[2] > 0:
                own, other = calls.profile(c[0][1], c[3]), calls.profile(c[1], c[3])
                h, theirs = calls.count[c[0]].astype(int), sum(calls.count[y] for y in c[4])
                m = rng.binomial(h.sum(), share)
                mixed = rng.multivariate_hypergeometric(h, h.sum() - m) + rng.multinomial(m, theirs / theirs.sum())
                value[i] = mixed @ np.log(other / own) / mixed.sum()
    r = result(keep, value, target)
    return reading(r, leave_out(keep, value, target), -np.inf), r["share"]


def power(pool, worlds=200):
    for share in (0, 0.1, 0.25, 0.5):
        said, got = zip(*pool.map(world, [(share, k) for k in range(worlds)], chunksize=5))
        print(f"planted {share:4.0%}: carried over {said.count('CARRIED OVER') / worlds:4.0%}, 25% excluded "
              f"{sum('25%' in s for s in said) / worlds:4.0%}, undetermined {said.count('UNDETERMINED') / worlds:4.0%}, "
              f"median share {np.median(got):+.0%}", flush=True)


def selftest():
    day = lambda m, d: datetime.date(2000 + m, 1, d)
    rows = []
    for m in range(8):                                                 # Y on day 5, X before (day 2) and after (day 8)
        for d, clan, mix in ((5, "Y", "b" * 20), (2, "X", "a" * 20), (8, "X", "a" * 12 + "b" * 8), (25, "X", "a" * 20)):
            rows += [(day(m, d), clan, "P", 0.0, 0.0, ("5", f)) for f in mix]
    calls = Calls(rows)
    found = cases(calls)
    assert Counter((c[0][1], c[2]) for c in found) == {("X", 1): 8, ("X", -1): 8}      # Y has X on both sides, day 25 is far
    keep, value, target = lean(calls, found)
    r = result(keep, value, target)
    assert abs(r["share"] - 0.4) < 1e-9 and r["p"] == 2 ** -8 and abs(r["low"] - 0.4) < 1e-5 and abs(r["high"] - 0.4) < 1e-5
    assert reading(r, leave_out(keep, value, target), 0) == "CARRIED OVER"
    print("selftest passed")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    calls = Calls(read(sys.argv[1]))
    found = cases(calls)
    keep, value, target = lean(calls, found)
    print(f"{len(calls.days)} days with {CODAS} codas of one clan, {len(calls.clans)} clans | {len(keep)} cases, "
          f"{len({c[0] for c in keep})} different days, {sum(c[2] > 0 for c in keep)} after, in {len({c[3] for c in keep})} place-years")
    print("   ", dict(Counter(f"{c[3][1]} {c[3][0]}" for c in keep)))
    if "--power" in sys.argv:
        with ProcessPoolExecutor(6, initializer=share_out, initargs=(calls, keep)) as pool:
            return power(pool)
    if "--score" not in sys.argv:
        return
    r, without = result(keep, value, target), leave_out(keep, value, target)
    others = absent(calls, keep)
    k2, v2, t2 = lean(calls, others)
    placebo = Contrast(k2, swaps=False)(v2)[0]
    show("AFTER a neighbour against BEFORE", r)
    print("   without one place-year:", {f"{b} {a}": f"{v:+.0%}" for (a, b), v in without.items()})
    print(f"   lean {r['seen']:+.3f}, towards clans absent that year {placebo:+.3f}")
    print("READING:", reading(r, without, placebo))
    print("\nReported, never in a reading")
    for name, d, km in (("within 3 days", 3, 300), ("within 14 days", 14, 300), ("within 100 km", 7, 100)):
        show(name, result(*lean(calls, cases(calls, d, km))))
    for clan in calls.clans:
        part = [i for i, c in enumerate(keep) if c[0][1] == clan]
        if len({keep[i][2] for i in part}) == 2 and len({keep[i][3] for i in part}) >= 5:
            show("listener " + clan, result([keep[i] for i in part], value[part], target[part]))


if __name__ == "__main__":
    main()

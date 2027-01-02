"""Does a hunting sperm whale make slow clicks less often when another hunts near its direction? See plan.md.

    python3 near.py count           whales and callers of the unread recorders, not how they go together
    python3 near.py known           the same rule on the Northeast Channel, where the question comes from
    python3 near.py power           planted callers on the lists of the unread recorders
    python3 near.py score           the test
    python3 near.py tables WORK     whales.csv.gz and rows.csv from clicks found by `clicks`
    python3 near.py clicks WORK     from the audio, 0.8 TB streamed and not kept

A whale is a direction with usual clicks, 13 degrees or more from the next. A caller is a direction with a steady row of five slow clicks or more."""
import csv
import gzip
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NEAR, SAME, OWN, STEADY = 30, 15, 6, 0.06       # degrees: another whale is near; two rows are one caller; a caller is that whale. Scatter of the gaps in a row
FOUND = 0.54                                    # the effect at the Northeast Channel by this rule
GULF = "georges2022 georges2024 basin2021 basin2022 basin2023 basin2024 jordan2021a jordan2021b jordan2022 jordan2023 wilkinson2021 wilkinson2023 wilkinson2024".split()
turn = lambda x: (np.asarray(x) + 180) % 360 - 180


# ------------------------------------------------------------------ tables
def minute(name):
    y, m, d, h, i = re.search(r"\.(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)", name).groups()
    return int(np.datetime64(f"{y}-{m}-{d}").astype(int)) * 1440 + int(h) * 60 + int(i)


def read(steady=STEADY, known=False):
    """[(recorder, minute, seconds, directions of whales, directions of callers)]"""
    rows, lists = {}, []
    if known:
        for s in known:
            for r in csv.DictReader(open(HERE.parent / "slow-listeners" / f"{s}-bouts.csv")):
                rows.setdefault((s, r["recording"]), []).append(r)
            seconds = {r["recording"]: r["seconds"] for r in csv.DictReader(open(HERE.parent / "slow-listeners" / f"{s}-recordings.csv"))}
            lists += [(s, r["recording"], seconds[r["recording"]], r["bearings"]) for r in csv.DictReader(open(HERE.parent / "slow-audience" / f"{s}-around.csv"))]
    else:
        for r in csv.DictReader(open(HERE / "rows.csv")):
            rows.setdefault((r["recorder"], r["recording"]), []).append(r)
        lists = [(r["recorder"], r["recording"], r["seconds"], r["bearings"]) for r in csv.DictReader(gzip.open(HERE / "whales.csv.gz", "rt"))]
    out = []
    for s, n, sec, b in lists:
        callers = []
        for r in sorted(rows.get((s, n), []), key=lambda r: float(r["begin"])):
            if float(r["scatter"]) < steady and all(abs(turn(float(r["bearing"]) - c)) >= SAME for c in callers):
                callers.append(float(r["bearing"]))
        out.append((s, minute(n), int(sec), np.array(b.split(), float), callers))
    return out


def calls(heard, callers):
    """Slow-click callers of each whale, less those that a caller from any direction would give by chance"""
    k, q, y = len(heard), 2 * OWN / 360, np.zeros(len(heard))
    for c in callers:
        d = abs(turn(heard - c))
        m = np.zeros(k)
        if d.min() < OWN:
            m[d.argmin()] = 1
        y += (m - q) / (1 - k * q)
    return y


def others(heard, lo=0, hi=NEAR):
    d = abs(turn(heard[:, None] - heard))
    np.fill_diagonal(d, 999)
    return ((d >= lo) & (d < hi)).sum(1)


def whales(R, callers=None, columns=((0, NEAR), (NEAR, 200))):
    """One row for each whale: day of its recorder, week, recording, calls, and the number of others in each range of angles"""
    block, week, record, y, X = [], [], [], [], []
    for i, (s, t, sec, h, c) in enumerate(R):
        if len(h):
            block += [(s, t // 1440, sec > 400)] * len(h)
            week += [(s, t // 10080)] * len(h)
            record += [i] * len(h)
            y.append(calls(h, c if callers is None else callers[i]))
            X.append(np.stack([others(h, *a) for a in columns], 1))
    return block, week, record, np.concatenate(y), np.concatenate(X).astype(float)


# ------------------------------------------------------------------ the estimate
class Fit:
    """Calls of a whale = rate of its day x f ** (others near) x g ** (others farther off). Every day has its own rate, which drops out."""

    def __init__(self, block, week, y, X):
        number = lambda v: np.unique([str(q) for q in v], return_inverse=True)[1]
        self.b, w = number(block), number(week)
        self.y, self.X, self.n, self.m = y, X, self.b.max() + 1, w.max() + 1
        self.w = np.zeros(self.n, int)
        self.w[self.b] = w
        self.Y = np.bincount(self.b, y, self.n)
        self.S = np.stack([np.bincount(w, y * x, self.m) for x in X.T], 1)

    def parts(self, b):
        e = np.exp(np.clip(self.X @ b, -20, 20))
        n = np.bincount(self.b, e, self.n)
        M = np.stack([np.bincount(self.b, e * x, self.n) / n for x in self.X.T], 1)
        return e, n, M

    def solve(self, weight=None):
        weight = np.ones(self.m) if weight is None else weight
        p = self.X.shape[1]
        b = np.zeros(p)
        for _ in range(80):
            e, n, M = self.parts(b)
            v = weight[self.w] * self.Y
            H = np.array([[v @ (np.bincount(self.b, e * self.X[:, i] * self.X[:, j], self.n) / n - M[:, i] * M[:, j]) for j in range(p)] for i in range(p)])
            s = np.clip(np.linalg.lstsq(H + 1e-6 * np.eye(p), weight @ self.S - v @ M, rcond=None)[0], -0.5, 0.5)
            b += s
            if abs(s).max() < 1e-5:
                break
        return np.clip(b, -5, 5)

    def interval(self, draws=2000, seed=0):
        r = np.random.default_rng(seed)
        return self.solve(), *np.percentile([self.solve(r.multinomial(self.m, np.full(self.m, 1 / self.m)).astype(float)) for _ in range(draws)], [2.5, 97.5], 0)

    def weeks(self):
        """For each week how far its callers stand from what no effect of the near ones expects. The effect of the farther ones is fitted."""
        p = self.X.shape[1]
        b = np.zeros(p)
        if p > 1:
            b[1:] = Fit.solve(self.without())
        M = self.parts(b)[2]
        u = self.S[:, 0] - np.bincount(self.w, self.Y * M[:, 0], self.m)
        return u[abs(u) > 1e-9]

    def without(self):
        q = object.__new__(Fit)
        q.__dict__.update(self.__dict__, X=self.X[:, 1:], S=self.S[:, 1:])
        return q


def flip(u, draws=20000, seed=0):
    """Share of random signs for the weeks that give a sum as far from 0"""
    r = np.random.default_rng(seed)
    return float(np.mean(abs(r.choice([-1.0, 1.0], (draws, len(u))) @ u) >= abs(u.sum()) - 1e-9))


def judge(lo, hi, p):
    held = hi < 0 and p < 0.05
    small = lo > np.log(FOUND)
    return "HELD" + (", smaller than at the entrance" if small else "") if held else "AN EFFECT AS LARGE AS AT THE ENTRANCE IS EXCLUDED" if small else "UNDECIDED"


def say(name, block, week, y, X, vote=False, draws=2000):
    f = Fit(block, week, y, X)
    s, lo, hi = f.interval(draws)
    u = f.weeks()
    p = flip(u)
    print(f"{name:52s} x{np.exp(s[0]):.2f} ({np.exp(lo[0]):.2f} to {np.exp(hi[0]):.2f}), {y.sum():.0f} calls, {len(u)} weeks with a caller, worth {(u @ u) and abs(u).sum() ** 2 / (u @ u):.0f}, p {p:.3f}" + (f"\n   -> {judge(lo[0], hi[0], p)}" if vote else ""), flush=True)
    return s, lo, hi, p


# ------------------------------------------------------------------ commands
def count():
    R = read()
    for s in GULF + [None]:
        Q = [r for r in R if s in (None, r[0])]
        block, week, _, y, X = whales(Q)
        print(f"{s or 'all':14s} {len(Q):6d} recordings, {len(y):6d} whales, {np.mean(X[:, 0] > 0):.0%} with another near, {sum(len(r[4]) for r in Q):4d} callers, {y.sum():5.0f} of them hunting whales")


def plant(a):
    """Callers of each day stay in their day. A share are its hunting whales, chosen by x ** (others near), the others come from any direction.
    With spread, x is another one in every week: whales and food differ from week to week."""
    R, x, spread, seed = a
    r = np.random.default_rng(seed)
    day, C, bent = {}, [[] for _ in R], {}
    for i, q in enumerate(R):
        day.setdefault((q[0], q[1] // 1440, q[2] > 400), []).append(i)
    for k, I in day.items():
        n = sum(len(R[i][4]) for i in I)
        if not n:
            continue
        P = [(i, b) for i in I for b in R[i][3]]
        f = x * np.exp(bent.setdefault((k[0], R[I[0]][1] // 10080), r.normal(0, spread)))
        w = np.concatenate([f ** others(R[i][3]) if len(R[i][3]) else [] for i in I])
        for _ in range(n):
            if P and r.random() < SHARE:
                i, b = P[r.choice(len(P), p=w / w.sum())]
                C[i].append(b + r.normal(0, 2))
            else:
                C[I[r.integers(len(I))]].append(r.uniform(-180, 180))
    block, week, _, y, X = whales(R, C)
    f = Fit(block, week, y, X)
    s, lo, hi = f.interval(300, seed)
    return y.sum(), s[0], lo[0], hi[0], flip(f.weeks(), 4000)


SHARE = 0.42                                    # of the callers are hunting whales, as counted


def power(trials=300):
    R = read()
    print("true effect of each near whale, spread of it between weeks: calls, middle estimate | HELD, the wrong way round, as large as at the entrance excluded")
    for x, spread in ((1, 0), (1, 0.5), (0.85, 0), (0.7, 0), (FOUND, 0), (FOUND, 0.5), (0.4, 0)):
        with Pool(8) as pool:
            v = np.array(pool.map(plant, [(R, x, spread, n) for n in range(trials)], chunksize=5))
        n, s, lo, hi, p = v.T
        print(f"  x{x:.2f}, {spread:.1f}: {n.mean():.0f}, x{np.exp(np.median(s)):.2f} | {np.mean((hi < 0) & (p < .05)):.0%}, {np.mean((lo > 0) & (p < .05)):.0%}, {np.mean(lo > np.log(FOUND)):.0%}", flush=True)


def score(known=None):
    names = [s.split(",") for s in ("2022,2023,2024", "2022,2024", "2023")] if known else [GULF]
    for k in names:
        R = read(known=k if known else False)
        block, week, record, y, X = whales(R)
        say(f"{' '.join(k)}" if known else "Each whale near in direction, whales of one day", block, week, y, X, vote=not known)
        if known and len(k) < 3:
            continue
        print("Without a vote")
        say("  others 30 degrees or more away", block, week, y, X[:, ::-1])
        say("  whales of one recording", record, week, y, X[:, :1])         # there both numbers add up to one sum, so one is enough
        B, W, _, z, V = whales(R, columns=((0, 20), (20, 30), (30, 200)))
        say("  near: 13 to 19 degrees", B, W, z, V)
        say("  near: 20 to 29 degrees", B, W, z, V[:, [1, 0, 2]])
        then = before(R)
        ok = np.isfinite(then)
        pick = lambda v: [a for a, o in zip(v, ok) if o]
        say("  with whales in this direction 1 to 2 h away known", pick(block), pick(week), y[ok], np.c_[X, then][ok])
        say("     those whales themselves", pick(block), pick(week), y[ok], np.c_[then, X][ok])
        for c, name in ((0.04, "  very steady rows, scatter below 0.04"), (0.12, "  all rows, chance ones among them")):
            q = whales(read(c, k if known else False))
            say(name, q[0], q[1], q[3], q[4])
        if not known:
            for s in GULF:
                keep = np.array([b[0] != s for b in block])
                if y[~keep].sum() >= 5:
                    say(f"  without {s}, {y[~keep].sum():.0f} calls", [b for b, o in zip(block, keep) if o], [b for b, o in zip(week, keep) if o], y[keep], X[keep], draws=500)
        for n in range(3):
            m = np.minimum(X[:, 0], 2) == n
            print(f"   {n}{' or more' if n == 2 else ''} near: {m.sum()} whales, {100 * y[m].sum() / m.sum():.2f} calls for 100 of them")


def before(R):
    """For each whale: others within 30 degrees of its direction in the recordings 15 to 130 minutes before and after, on average"""
    out, at = [], {}
    for i, r in enumerate(R):
        at.setdefault(r[0], []).append(i)
    T = {s: np.array([R[i][1] for i in I]) for s, I in at.items()}
    for s, t, _, h, _ in R:
        if len(h):
            d = abs(T[s] - t)
            J = [at[s][j] for j in np.flatnonzero((d >= 15) & (d <= 130))]
            out += [np.mean([(abs(turn(R[j][3] - b)) < NEAR).sum() for j in J]) if J else np.nan for b in h]
    return np.array(out)


# ------------------------------------------------------------------ from the audio
def modules():
    sys.path.insert(0, str(HERE.parent / "slow-listeners"))
    import slow
    return slow


def one(a):
    path, cal = a
    slow = modules()
    z = np.load(path)
    d, seconds, u = z["d"], len(z["noise"]), None
    if len(d) >= 5:
        d, u = slow.lander.directions(d, cal, 11.8)
    if len(d) < 5:
        return path.stem, seconds, [], []
    t, az = d[:, 0].astype(float), slow.lander.azel(u, cal["up"])[0]
    return path.stem, seconds, slow.bouts(t, az, d[:, 1], d[:, 9]), [c for c, _ in slow.listeners(t, az, [])]


def tables(work):
    arrays = json.loads((HERE / "arrays.json").read_text())
    with gzip.GzipFile(HERE / "whales.csv.gz", "wb", mtime=0) as f, open(HERE / "rows.csv", "w") as g:
        f.write(b"recorder,recording,seconds,bearings\n")
        g.write("recorder,recording,begin,end,clicks,gap,scatter,bearing,snr,low\n")
        for s in GULF:
            cal = {k: np.array(arrays[s][k]) for k in ("T", "up")}
            with Pool(8) as pool:
                for n, sec, b, h in pool.map(one, [(p, cal) for p in sorted((Path(work) / s / "clicks").glob("*.npz"))], chunksize=20):
                    f.write(f"{s},{n},{sec},{' '.join(f'{c:.0f}' for c in h)}\n".encode())
                    for v in b:
                        g.write(f"{s},{n},{v[0]:.2f},{v[1]:.2f},{v[2]},{v[3]:.2f},{v[4]:.3f},{v[5]:.1f},{v[6]:.1f},{v[7]:.2f}\n")


def fetch(a):
    path, target = a
    slow = modules()
    if not target.exists():
        x = slow.lander.load(path)
        silent, nf = slow.lander.quiet(x, slow.lander.SOS)
        d = np.zeros((0, 10))
        if not silent:
            d, nf = slow.lander.detect(x)
            d = slow.lander.usable(d)
        np.savez(target, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))


def clicks(work):
    arrays, jobs = json.loads((HERE / "arrays.json").read_text()), []
    for r in csv.DictReader(gzip.open(HERE / "whales.csv.gz", "rt")):
        folder = Path(work) / r["recorder"] / "clicks"
        folder.mkdir(parents=True, exist_ok=True)
        q = arrays[r["recorder"]]
        jobs.append((f"{q['folder']}/{r['recording']}.{q['kind']}", folder / f"{r['recording']}.npz"))
    with Pool(4) as pool:
        pool.map(fetch, jobs, chunksize=4)


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    {"count": count, "known": lambda: score(True), "power": power, "score": score, "tables": tables, "clicks": clicks}[what](*a)

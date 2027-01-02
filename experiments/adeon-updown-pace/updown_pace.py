"""At the same depth and on the same day, does a sperm whale on its way up click at another pace than one on its way down? plan.md

    python3 -I updown_pace.py design          checks of units and joins, counts, and the power from made-up outcomes. Never scores.
    python3 -I updown_pace.py score           the planned score: results.json, days.csv and a summary on the screen
    python3 -I updown_pace.py score --made-up the same code on outcomes with no link to direction, to try the program before the score

Standard library only. Reads tables of this repository, all pinned by SHA-256 below. A track is one whale in one recording.
Its pace is the median interval between its clicks (s). Its depth and vertical rate come from the depth of each minute."""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADEON = HERE.parent / "adeon"
SHA = {
    "corrected/vertical-minutes.csv": "090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2",
    "corrected/season-minutes.csv": "10a67e1d35da9334a925a0f61aab3f84b57c9dbe904bd96bbde989fdfcde4306",
    "corrected/first-minutes.csv": "0a71789342d135f64ca4ee6b96d8adf07df646c069ae6774d6312c73b4d26267",
    "corrected/vertical-forecasts.csv": "dea95a93535869449cab0834752a74f495b124d1ed64f29826623042e5adeb35",
    "corrected/season-windows.csv": "3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44",
    "corrected/heading-windows.csv": "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",
    "corrected/echo-tracks.csv": "b0cff817e1028bb2ba504386e93e1adad5fc7a368b7c3ad1af2d8f151830877a",
    "pace-ranged-2017-2018.csv": "3d3f7f54e8fd4a6588af67cc34de7881e442a6e86f65f0d0f7e02e2315805743",
    "pace-ranged-2018-2020.csv": "fdc3d369a8f398ec5e8e1af4b7a886407df815ddb73fc7c7960394928fbc0e57",
    "length-development.csv": "26d47bd0892fdadb7c293ae7a28beb59c0b4de50b8766e8fd9959c8de97b4d37",
}
MINUTES = (("2019-2020", "corrected/vertical-minutes.csv"), ("2017-2018", "corrected/season-minutes.csv"), ("2018-2019", "corrected/first-minutes.csv"))
PACES = ("pace-ranged-2017-2018.csv", "pace-ranged-2018-2020.csv")

RATE = 180            # 0.30 m/s in tenths of a metre per minute, the limit between level and moving (T-2463)
BAND = 500            # 50 m in tenths of a metre (T-2463)
ZONE = 12             # first band of the lower zone: 600 m and deeper, about 0.75 of the 800 to 868 m where level whales gather
KSTAR = 0.10          # smallest difference of interest in ln pace, the size of the T-2463 lead
BOOT, DECOYS = 4000, 2000
SEED_BOOT, SEED_DECOY, SEED_DESIGN = 20261225, 20261226, 20261227
TOL = 1e-9
MASK = (1 << 64) - 1


class Rng:
    """SplitMix64, written out in plan.md. below(n) is the next value modulo n."""

    def __init__(self, seed):
        self.s = seed & MASK

    def below(self, n):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASK
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return (z ^ (z >> 31)) % n


# ------------------------------------------------------------------ reading
def verify():
    for name, want in SHA.items():
        got = hashlib.sha256((ADEON / name).read_bytes()).hexdigest()
        if got != want:
            sys.exit(f"SHA-256 of {name} is {got}, expected {want}")


def table(name):
    with open(ADEON / name, newline="") as f:
        return list(csv.DictReader(f))


def tenths(text):
    """'110.4' -> 1104, exactly"""
    sign = -1 if text.startswith("-") else 1
    whole, _, frac = text.lstrip("-").partition(".")
    return sign * (int(whole) * 10 + int((frac + "0")[0]))


def tracks(limit=RATE):
    """One dict per track with pace and two or more minutes of depth."""
    pace, crowd = {}, {}
    for name in PACES:
        for r in table(name):
            k = (r["recording"], int(r["whale"]))
            assert k not in pace, k
            pace[k] = r
            crowd[r["recording"]] = crowd.get(r["recording"], 0) + 1
    spacing = {(r["recording"], int(r["whale"])): math.log(float(r["spacing"])) for r in table("length-development.csv") if r["clear"] == "1"}
    echo = {}
    for r in table("corrected/echo-tracks.csv"):
        echo[r["recording"]] = echo.get(r["recording"], True) and int(r["fitting"]) >= 15
    rows, seen = {}, {}
    for season, name in MINUTES:
        for r in table(name):
            k = (r["recording"].replace(".flac", ""), int(r["whale"]))
            assert seen.setdefault(k, name) == name, k
            rows.setdefault(k, []).append((int(r["minute"]), tenths(r["depth"]), int(r["range"]), r["station_day"], season))
    out = []
    for k in sorted(rows):
        v = sorted(rows[k])
        if len(v) < 2 or k not in pace:
            continue
        n, sm, sd = len(v), sum(x[0] for x in v), sum(x[1] for x in v)
        sxy = n * sum(x[0] * x[1] for x in v) - sm * sd          # n * Sxy, tenths of a metre times minutes
        sxx = n * sum(x[0] * x[0] for x in v) - sm * sm          # n * Sxx
        kind = "down" if sxy >= limit * sxx else "up" if -sxy >= limit * sxx else "level"
        out.append(dict(recording=k[0], whale=k[1], day=v[0][3], season=v[0][4], recorder=k[0].split(".")[0], minutes=n, kind=kind,
                        rate=sxy / sxx / 600, depth=sd / n / 10, band=sd // (BAND * n), range=v[0][2], y=math.log(float(pace[k]["pace"])),
                        pace_depth=float(pace[k]["depth"]), pace_day=pace[k]["station_day"], crowd=math.log(crowd[k[0]]),
                        spacing=spacing.get(k), echo=echo.get(k[0], False)))
    return out


# ------------------------------------------------------------------ least squares with fixed effects
def solve(A, b):
    """x with A x = b by elimination in the given order. A column whose pivot is at most TOL of its diagonal is dropped (x = 0).
    Returns x and whether the last column was kept."""
    p = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    kept = []
    for j in range(p):
        if A[j][j] <= 0 or M[j][j] <= TOL * A[j][j]:
            continue
        kept.append(j)
        piv = M[j][j]
        for i in range(p):
            if i != j and M[i][j] != 0.0:
                f = M[i][j] / piv
                Mi, Mj = M[i], M[j]
                for c in range(j, p + 1):
                    Mi[c] -= f * Mj[c]
    x = [0.0] * p
    for j in kept:
        x[j] = M[j][p] / M[j][j]
    return x, (p - 1) in kept


class Model:
    """ln pace on columns, after the mean of every group (a day, a recording or a cell) is taken out. The target is the last column."""

    def __init__(self, T, cols, group="day", cluster="day"):
        self.T, self.names = T, [c[0] for c in cols]
        self.p = len(cols)
        X = [[float(f(t)) for _, f in cols] for t in T]
        y = [t["y"] for t in T]
        key = [t[group] if isinstance(group, str) else group(t) for t in T]
        members = {}
        for i, k in enumerate(key):
            members.setdefault(k, []).append(i)
        for idx in members.values():
            n = len(idx)
            for c in range(self.p):
                m = sum(X[i][c] for i in idx) / n
                for i in idx:
                    X[i][c] -= m
            m = sum(y[i] for i in idx) / n
            for i in idx:
                y[i] -= m
        self.X, self.y = X, y
        self.clusters = sorted({t[cluster] for t in T})
        at = {c: n for n, c in enumerate(self.clusters)}
        self.of = [at[t[cluster]] for t in T]
        D, p = len(self.clusters), self.p
        A = [{} for _ in range(D)]
        for i, x in enumerate(X):
            a = A[self.of[i]]
            nz = [c for c in range(p) if x[c] != 0.0]
            for c in nz:
                for e in nz:
                    a[c, e] = a.get((c, e), 0.0) + x[c] * x[e]
        self.A = [sorted(a.items()) for a in A]
        self.B = self.rhs(y)

    def rhs(self, y):
        B = [{} for _ in self.clusters]
        for i, x in enumerate(self.X):
            b = B[self.of[i]]
            for c in range(self.p):
                if x[c] != 0.0:
                    b[c] = b.get(c, 0.0) + x[c] * y[i]
        return [sorted(b.items()) for b in B]

    def total(self, w=None, B=None):
        """Sums of the cross products over clusters, each taken w times."""
        p = self.p
        M, v = [[0.0] * p for _ in range(p)], [0.0] * p
        for d in range(len(self.clusters)):
            m = 1 if w is None else w[d]
            if m:
                for (c, e), q in self.A[d]:
                    M[c][e] += m * q
                for c, q in (self.B if B is None else B)[d]:
                    v[c] += m * q
        return M, v

    def fit(self, w=None, B=None):
        """Coefficient of the target, or None if it cannot be estimated."""
        x, ok = solve(*self.total(w, B))
        return x[-1] if ok else None

    def beta(self, w=None):
        return solve(*self.total(w))[0]

    def reader(self, w=None):
        """One number g_i per track with target = sum of g_i * y_i. With weights w per cluster, the target of that resample."""
        e = [0.0] * self.p
        e[-1] = 1.0
        c, ok = solve(self.total(w)[0], e)
        return [(1 if w is None else w[self.of[i]]) * sum(c[k] * x[k] for k in range(self.p)) for i, x in enumerate(self.X)] if ok else None

    def weights(self, rng):
        w = [0] * len(self.clusters)
        for _ in w:
            w[rng.below(len(w))] += 1
        return w

    def boot(self, reps=BOOT, seed=SEED_BOOT, B=None):
        rng, out, failed = Rng(seed), [], 0
        for _ in range(reps):
            v = self.fit(self.weights(rng), B)
            if v is None:
                failed += 1
            else:
                out.append(v)
        out.sort()
        k = len(out) // 40
        return out[k - 1], out[len(out) - k], failed

    def leverage(self):
        """Share of each cluster in the sum of squares of the target column after the other columns are taken out."""
        g = self.reader()
        s = [0.0] * len(self.clusters)
        for i, v in enumerate(g):
            s[self.of[i]] += v * v
        t = sum(s)
        return [v / t for v in s]


def columns(T, extra=(), level=True, depth=True, zones=False):
    cols = []
    if depth:
        cols += [(f"band{b}", lambda t, b=b: t["band"] == b) for b in sorted({t["band"] for t in T})]
        cols.append(("depth_km", lambda t: t["depth"] / 1000))
    cols += list(extra)
    if level:
        cols.append(("level", lambda t: t["kind"] == "level"))
    if zones:
        cols.append(("up_other", lambda t, z=zones: t["kind"] == "up" and (t["band"] >= ZONE) != (z == "lower")))
        cols.append(("up", lambda t, z=zones: t["kind"] == "up" and (t["band"] >= ZONE) == (z == "lower")))
    else:
        cols.append(("up", lambda t: t["kind"] == "up"))
    return cols


def rotate(model, rng):
    """Within each day the outcomes move on by one random shift of 1 to n - 1 places, tracks in the order of recording and whale."""
    y = model.y[:]
    days = {}
    for i, t in enumerate(model.T):
        days.setdefault(t["day"], []).append(i)
    for d in sorted(days):
        idx = days[d]
        n = len(idx)
        if n > 1:
            k = 1 + rng.below(n - 1)
            for j in range(n):
                y[idx[j]] = model.y[idx[(j + k) % n]]
    return y


# ------------------------------------------------------------------ design: checks and power, no score
def checks(T):
    """Units, signs and joins of every column we take over. Returns lines and whether all passed."""
    out, good = [], True

    def say(ok, text):
        nonlocal good
        good &= ok
        out.append(f"  {'PASS' if ok else 'FAIL'}  {text}")

    say(all(t["day"] == t["pace_day"] for t in T), "station_day is the same in the minute and the pace table for every joined track")
    say(all(t["day"] == "ble" + t["recording"].split(".")[1][:8] for t in T), "station_day is 'ble' and the UTC date in the name of the recording")
    r = sorted(t["depth"] / t["pace_depth"] for t in T if t["pace_depth"] > 0)
    mid, low, high = r[len(r) // 2], r[len(r) // 20], r[len(r) - 1 - len(r) // 20]
    say(0.97 <= mid <= 1.03 and low > 0.8 and high < 1.2, f"same whale in both tables: mean minute depth over the depth of the pace table, median {mid:.3f}, 5% {low:.3f}, 95% {high:.3f}")
    d = [t["depth"] for t in T]
    say(min(d) > 0 and max(d) < 900, f"depth is in metres below the surface, positive down: {min(d):.1f} to {max(d):.1f} m above a lander at 868 to 900 m")
    q = [t["range"] for t in T]
    say(min(q) > 0 and max(q) <= 3500, f"range is horizontal metres and within the 3,500 m limit of the depth fit: {min(q)} to {max(q)} m")
    e = sorted(math.exp(t["y"]) for t in T)
    say(e[0] >= 0.25 and e[-1] <= 2.5 and 0.4 < e[len(e) // 2] < 1.2, f"pace is in seconds: {e[0]:.4f} to {e[-1]:.4f}, median {e[len(e) // 2]:.4f}, inside the 0.25 to 2.5 s of the intervals it is a median of")
    # the step of a minute and the sign of the rate, against rates in m/s that the same programs wrote for single minutes
    minute = {}
    for season, name in MINUTES:
        for x in table(name):
            minute.setdefault((x["recording"], int(x["whale"])), {})[int(x["minute"])] = float(x["depth"])
    pairs = []
    for x in table("corrected/vertical-forecasts.csv"):                       # 2019-2020: last_rate is the slope inside minute second / 60 - 1
        m, k = minute.get((x["recording"], int(x["whale"]))), int(x["second"]) // 60 - 1
        if m and k - 1 in m and k + 1 in m:
            pairs.append(("2019-2020", float(x["last_rate"]), (m[k + 1] - m[k - 1]) / 120))
    p = [(a, b) for s, a, b in pairs]
    slope = sum(a * b for a, b in p) / sum(b * b for a, b in p)
    fast = [(a, b) for a, b in p if abs(a) > 0.3]
    agree = sum((a > 0) == (b > 0) for a, b in fast) / len(fast)
    say(0.75 <= slope <= 1.25 and agree >= 0.85, f"2019-2020: a minute is 60 s and positive is down: published rate inside a minute over (depth after - depth before) / 120 s, "
        f"slope {slope:.3f} (0.75 to 1.25), same sign in {agree:.1%} of {len(fast)} minutes faster than 0.3 m/s (85% or more), {len(p)} minutes")
    # the same minute in the table of windows: 60 s windows in 2017-2018, 30 s windows in 2019-2020
    for season, name, per in (("2017-2018", "corrected/season-windows.csv", 1), ("2019-2020", "corrected/heading-windows.csv", 2)):
        window = {}
        for x in table(name):
            window.setdefault((x["recording"], int(x["whale"])), {})[int(x["window"])] = float(x["depth"])
        gap = []
        for at in (lambda k: k * per, lambda k: (k + 1) * per, (lambda k: 2 * k) if per == 1 else (lambda k: k)):
            d = sorted(abs(m[k] - window[t][at(k)]) for t, m in minute.items() if t in window for k in m if at(k) in window[t])
            gap.append(d[len(d) // 2])
        say(gap[0] < 15 and gap[0] < 0.75 * min(gap[1:]), f"{season}: minute k is the time of window {'k' if per == 1 else '2k'} in the table of {60 // per} s windows: depths differ by "
            f"{gap[0]:.1f} m in the middle, against {gap[1]:.1f} m one minute later and {gap[2]:.1f} m with the other step")
    step = {}
    for (rec, w), m in minute.items():
        if rec.startswith(("AMAR384", "AMAR501", "AMAR508", "AMAR705")):
            s = "2017-2018" if rec.startswith(("AMAR501", "AMAR508")) else "2018-2019" if rec.startswith("AMAR384") else "2019-2020"
            step.setdefault(s, []).extend(abs(m[k + 1] - m[k]) for k in m if k + 1 in m)
    top = {s: sorted(v)[int(0.99 * (len(v) - 1))] for s, v in step.items()}
    say(all(80 <= v <= 130 for v in top.values()), "all seasons: the fastest whales move 1.3 to 2.2 m/s (rates above 2.5 m/s were cut at the source): 99th percentile of the change "
        "of depth from one minute to the next, m: " + ", ".join(f"{s} {top[s]:.1f}" for s in sorted(top)) + " (80 to 130; a 30 s step would halve it)")
    return out, good


def count(T, label):
    n = {k: sum(t["kind"] == k for t in T) for k in ("down", "up", "level")}
    days = {t["day"] for t in T}
    both = sum(1 for d in days if {"up", "down"} <= {t["kind"] for t in T if t["day"] == d})
    return f"  {label:22s} down {n['down']:4d}  up {n['up']:4d}  level {n['level']:4d}  station-days {len(days):3d}, with up and down {both:3d}"


def design():
    verify()
    T = tracks()
    print("DESIGN ONLY. No model with the direction of a whale is fitted to the real paces here.\n")
    print("1. Units, signs and joins")
    lines, good = checks(T)
    print("\n".join(lines))
    if not good:
        sys.exit("a check failed")
    print("\n2. Tracks: one whale in one recording with a pace and two or more minutes of depth. All are at Blake Escarpment.")
    print(count(T, "all"))
    for s in sorted({t["season"] for t in T}):
        print(count([t for t in T if t["season"] == s], s))
    for s in sorted({t["recorder"] for t in T}):
        print(count([t for t in T if t["recorder"] == s], s))
    print(count([t for t in T if t["band"] < ZONE], "above 600 m"))
    print(count([t for t in T if t["band"] >= ZONE], "600 m and deeper"))
    print("  50 m band from: down, up, level")
    for b in sorted({t["band"] for t in T}):
        print(f"    {50 * b:4d} m  {sum(t['band'] == b and t['kind'] == 'down' for t in T):4d} {sum(t['band'] == b and t['kind'] == 'up' for t in T):4d} {sum(t['band'] == b and t['kind'] == 'level' for t in T):4d}")
    rate = sorted(abs(t["rate"]) for t in T if t["kind"] != "level")
    print(f"  vertical rate of moving tracks, m/s: median {rate[len(rate) // 2]:.2f}, up {sorted(-t['rate'] for t in T if t['kind'] == 'up')[sum(t['kind'] == 'up' for t in T) // 2]:.2f}, "
          f"down {sorted(t['rate'] for t in T if t['kind'] == 'down')[sum(t['kind'] == 'down' for t in T) // 2]:.2f}")

    print("\n3. Power from made-up outcomes")
    print("  A model without direction (day, 50 m band, depth) is fitted to the real ln pace. Its remainders are shuffled among the tracks of a day")
    print("  and put back on the fitted values. Any link between pace and direction inside a day is destroyed. 300 such sets, 1,000 resamples of days each.")
    blind = Model(T, columns(T, level=False)[:-1] + [("ones", lambda t: 0.0)])          # last column is empty and dropped: no direction term
    beta = blind.beta()
    fitted = [sum(beta[k] * x[k] for k in range(blind.p)) for x in blind.X]
    rest = [blind.y[i] - fitted[i] for i in range(len(T))]
    sd = math.sqrt(sum(v * v for v in rest) / (len(T) - len(blind.clusters) - blind.p + 2))
    print(f"  spread of ln pace left by day, band and depth: sd {sd:.4f}; depth coefficient and bands are not shown")
    plans = {"primary": (T, columns(T)), "without level tracks": ([t for t in T if t["kind"] != "level"], columns(T, level=False)),
             "above 600 m": (T, columns(T, zones="upper")), "600 m and deeper": (T, columns(T, zones="lower"))}
    days = {}
    for i, t in enumerate(T):
        days.setdefault(t["day"], []).append(i)
    sims, reps, ndecoy = 300, 1000, 200
    readers = {}
    for name, (S, cols) in plans.items():
        m = Model(S, cols)
        rng = Rng(SEED_BOOT)
        R = [m.reader(m.weights(rng)) for _ in range(reps)]
        at = {(t["recording"], t["whale"]): i for i, t in enumerate(T)}
        readers[name] = (m, m.reader(), [r for r in R if r], [at[t["recording"], t["whale"]] for t in S], [t["kind"] == "up" for t in S])
    rng = Rng(SEED_DESIGN)
    stats = {name: [] for name in plans}
    for _ in range(sims):
        r = rest[:]
        for d in sorted(days):
            idx = days[d]
            for j in range(len(idx) - 1, 0, -1):
                k = rng.below(j + 1)
                r[idx[j]], r[idx[k]] = r[idx[k]], r[idx[j]]
        y = [fitted[i] + r[i] for i in range(len(T))]
        for name, (m, g, R, where, up) in readers.items():
            ys = [y[i] for i in where]
            est = sum(a * b for a, b in zip(g, ys))
            b = sorted(sum(a * b for a, b in zip(q, ys)) for q in R)
            k = len(b) // 40
            lo, hi = b[k - 1], b[len(b) - k]
            shift = sum(a for a, u in zip(g, up) if u)                      # what one unit added to all up tracks does to the estimate: 1
            p = None
            if name == "primary":
                sub = Model.__new__(Model)
                sub.T, sub.y = m.T, ys
                hits = sum(abs(sum(a * b for a, b in zip(g, rotate(sub, rng)))) >= abs(est) for _ in range(ndecoy))
                p = (1 + hits) / (1 + ndecoy)
            stats[name].append((est, lo, hi, shift, p))
    for name, v in stats.items():
        est = [x[0] for x in v]
        half = sorted((x[2] - x[1]) / 2 for x in v)
        mean = sum(est) / len(est)
        print(f"\n  {name}")
        print(f"    estimate with no link: mean {mean:+.4f}, sd {math.sqrt(sum((e - mean) ** 2 for e in est) / (len(est) - 1)):.4f}")
        print(f"    half-width of the 95% interval: median {half[len(half) // 2]:.4f}, 95th percentile {half[int(.95 * len(half))]:.4f}, largest {half[-1]:.4f}; "
              f"half of K* is {KSTAR / 2:.3f}; below it in {sum(h < KSTAR / 2 for h in half)} of {len(half)}")
        for plant in (0.0, -KSTAR / 2, -KSTAR, KSTAR):
            # adding a constant to all up tracks moves estimate and every resample by plant times shift (1 up to rounding)
            out0 = sum(not (x[1] + plant * x[3] <= 0 <= x[2] + plant * x[3]) for x in v)
            inside = sum(-KSTAR < x[1] + plant * x[3] and x[2] + plant * x[3] < KSTAR for x in v)
            print(f"    planted {plant:+.3f}: interval excludes 0 in {out0} of {len(v)}, lies inside -K* to +K* in {inside}, neither in "
                  f"{sum(1 for x in v if (x[1] + plant * x[3] <= 0 <= x[2] + plant * x[3]) and not (-KSTAR < x[1] + plant * x[3] and x[2] + plant * x[3] < KSTAR))}")
        if name == "primary":
            print(f"    decoy p below 0.025 with no link in {sum(x[4] < 0.025 for x in v)} of {len(v)} (200 rotations each)")
            lev = sorted(readers[name][0].leverage(), reverse=True)
            print(f"    weight of single days in the estimate: largest {lev[0]:.3f}, two largest {lev[0] + lev[1]:.3f}, ten largest {sum(lev[:10]):.3f}; "
                  f"days that weigh at all {sum(x > 0 for x in lev)}, effective number {1 / sum(x * x for x in lev):.1f}")
    ok = sorted((x[2] - x[1]) / 2 for x in stats["primary"])
    print(f"\n4. Gate: 95th percentile of the half-width of the primary {ok[int(.95 * len(ok))]:.4f} against 0.8 of K*/2 = {0.8 * KSTAR / 2:.3f}: "
          f"{'PASS' if ok[int(.95 * len(ok))] < 0.8 * KSTAR / 2 else 'FAIL'}")


# ------------------------------------------------------------------ the score
def interval(model, B=None):
    lo, hi, failed = model.boot(B=B)
    return dict(lo=lo, hi=hi, failed=failed)


def made_up(T):
    """Outcomes with no link to direction, as in the design, for a dry run of this code. Changes y in place."""
    blind = Model(T, columns(T, level=False)[:-1] + [("ones", lambda t: 0.0)])
    beta = blind.beta()
    fitted = [sum(beta[k] * x[k] for k in range(blind.p)) for x in blind.X]
    rest = [blind.y[i] - fitted[i] for i in range(len(T))]
    days, rng = {}, Rng(SEED_DESIGN + 1)
    for i, t in enumerate(T):
        days.setdefault(t["day"], []).append(i)
    for d in sorted(days):
        idx = days[d]
        for j in range(len(idx) - 1, 0, -1):
            k = rng.below(j + 1)
            rest[idx[j]], rest[idx[k]] = rest[idx[k]], rest[idx[j]]
    for i, t in enumerate(T):
        t["y"] = fitted[i] + rest[i]


def score(dry=False):
    verify()
    T = tracks()
    if not checks(T)[1]:
        sys.exit("a check failed")
    if dry:
        made_up(T)
    R = dict(dry_run=dry, kstar=KSTAR, inputs=SHA, tracks=len(T), station_days=len({t["day"] for t in T}),
             kinds={k: sum(t["kind"] == k for t in T) for k in ("down", "up", "level")})
    main = Model(T, columns(T))
    delta = main.fit()
    R["primary"] = dict(delta=delta, **interval(main))

    # decoys: the paces of a day move on among its tracks
    rng, g = Rng(SEED_DECOY), main.reader()
    decoy = [sum(a * b for a, b in zip(g, rotate(main, rng))) for _ in range(DECOYS)]
    mean = sum(decoy) / DECOYS
    hits = sum(abs(v) >= abs(delta) for v in decoy)
    R["decoys"] = dict(n=DECOYS, mean=mean, sd=math.sqrt(sum((v - mean) ** 2 for v in decoy) / (DECOYS - 1)), lowest=min(decoy), highest=max(decoy),
                       as_far_from_zero=hits, p=(1 + hits) / (1 + DECOYS))

    # each station-day left out, and the two that weigh most
    lev, out = main.leverage(), []
    for d in range(len(main.clusters)):
        w = [1] * len(main.clusters)
        w[d] = 0
        out.append(main.fit(w))
    heavy = sorted(range(len(lev)), key=lambda d: (-lev[d], main.clusters[d]))[:2]
    light = Model([t for t in T if t["day"] not in {main.clusters[d] for d in heavy}], columns(T))
    R["left_out"] = dict(lowest=min(out), highest=max(out), below_zero=sum(v < 0 for v in out), days=len(out),
                         heaviest=[main.clusters[d] for d in heavy], without_heaviest=dict(delta=light.fit(), **interval(light)))
    raw = {}
    for t in T:
        raw.setdefault(t["day"], {}).setdefault(t["kind"], []).append(t["y"])
    diff = {d: sum(v["up"]) / len(v["up"]) - sum(v["down"]) / len(v["down"]) for d, v in raw.items() if "up" in v and "down" in v}
    R["days_with_both"] = dict(days=len(diff), up_faster=sum(v < 0 for v in diff.values()), up_slower=sum(v > 0 for v in diff.values()))
    with open(HERE / ("days-dry.csv" if dry else "days.csv"), "w", newline="") as f:
        f.write("station_day,down,up,level,weight,delta_without_day,up_less_down\n")
        for d, day in enumerate(main.clusters):
            n = {k: len(raw[day].get(k, [])) for k in ("down", "up", "level")}
            f.write(f"{day},{n['down']},{n['up']},{n['level']},{lev[d]:.5f},{out[d]:+.6f},{'' if day not in diff else format(diff[day], '+.6f')}\n")

    # seasons and recorders
    R["seasons"] = {}
    for s in sorted({t["season"] for t in T}):
        m = Model([t for t in T if t["season"] == s], columns(T))
        R["seasons"][s] = dict(delta=m.fit(), tracks=len(m.T), **interval(m))
    R["recorder_left_out"] = {r: Model([t for t in T if t["recorder"] != r], columns(T)).fit() for r in sorted({t["recorder"] for t in T})}

    # zones: above 600 m, and 600 m and deeper
    R["zones"] = {}
    for z in ("upper", "lower"):
        m = Model(T, columns(T, zones=z))
        R["zones"][z] = dict(delta=m.fit(), up=sum(t["kind"] == "up" and (t["band"] >= ZONE) == (z == "lower") for t in T), **interval(m))

    # baselines and controls: point values
    moving = [t for t in T if t["kind"] != "level"]
    long_ = [t for t in T if t["minutes"] >= 3]
    sized = [t for t in T if t["spacing"] is not None]
    clean = [t for t in T if t["echo"]]
    deep = [t for t in T if t["band"] >= 3]
    one = lambda t: "all"
    C = {
        "raw difference of means, moving tracks": Model(moving, columns(moving, level=False, depth=False), group=one).fit(),
        "depth only, no day": Model(T, columns(T), group=one).fit(),
        "day only, no depth": Model(T, columns(T, depth=False)).fit(),
        "without level tracks": Model(moving, columns(moving, level=False)).fit(),
        "with vertical speed": Model(T, columns(T, extra=[("speed", lambda t: abs(t["rate"]))])).fit(),
        "with ln range": Model(T, columns(T, extra=[("range", lambda t: math.log(t["range"]))])).fit(),
        "with ln whales in the recording": Model(T, columns(T, extra=[("crowd", lambda t: t["crowd"])])).fit(),
        "tracks with a clear pulse spacing": Model(sized, columns(sized)).fit(),
        "the same with ln pulse spacing": Model(sized, columns(sized, extra=[("spacing", lambda t: t["spacing"])])).fit(),
        "within one recording": Model(T, columns(T), group="recording").fit(),
        "within day and 50 m band": Model(T, columns(T), group=lambda t: (t["day"], t["band"])).fit(),
        "three minutes of depth or more": Model(long_, columns(long_)).fit(),
        "recordings where every echo fits": Model(clean, columns(clean)).fit(),
        "150 m and deeper": Model(deep, columns(deep)).fit(),
    }
    for limit, name in ((120, "moving from 0.2 m/s"), (300, "moving from 0.5 m/s")):
        S = tracks(limit)
        if dry:
            made_up(S)
        C[name] = Model(S, columns(S)).fit()
    R["controls"] = C
    R["control_tracks"] = {"tracks with a clear pulse spacing": len(sized), "three minutes of depth or more": len(long_), "recordings where every echo fits": len(clean),
                           "150 m and deeper": len(deep), "without level tracks": len(moving)}
    week = lambda t: f"{t['recorder']}-{(int(t['day'][3:7]) * 372 + int(t['day'][7:9]) * 31 + int(t['day'][9:11])) // 7}"
    for t in T:
        t["week"] = week(t)
    R["week_clusters"] = dict(clusters=len({t["week"] for t in T}), **interval(Model(T, columns(T), cluster="week")))

    # forecast of days that had no part in the fit
    less = Model(T, [c for c in columns(T) if c[0] != "up"])
    sse = []
    for d in range(len(main.clusters)):
        w = [1] * len(main.clusters)
        w[d] = 0
        bf, br = main.beta(w), less.beta(w)
        ef = er = 0.0
        for i in range(len(T)):
            if main.of[i] == d:
                ef += (main.y[i] - sum(bf[k] * main.X[i][k] for k in range(main.p))) ** 2
                er += (less.y[i] - sum(br[k] * less.X[i][k] for k in range(less.p))) ** 2
        sse.append((ef, er))
    rng, gains = Rng(SEED_BOOT + 1), []
    for _ in range(BOOT):
        ef = er = 0.0
        for _ in sse:
            a, b = sse[rng.below(len(sse))]
            ef, er = ef + a, er + b
        gains.append(1 - ef / er)
    gains.sort()
    R["forecast"] = dict(error_without=sum(b for a, b in sse), error_with=sum(a for a, b in sse), gain=1 - sum(a for a, b in sse) / sum(b for a, b in sse),
                         lo=gains[BOOT // 40 - 1], hi=gains[BOOT - BOOT // 40], days_better=sum(a < b for a, b in sse), days_worse=sum(a > b for a, b in sse))

    # verdicts, as written in plan.md
    def verdict(est, ci, robust):
        if not (ci["lo"] <= 0 <= ci["hi"]) and robust:
            return "CONFIRMED"
        return "REFUTED" if -KSTAR < ci["lo"] and ci["hi"] < KSTAR else "INCONCLUSIVE"

    sign = lambda v: (v > 0) - (v < 0)
    robust = (R["decoys"]["p"] < 0.025 and sign(R["left_out"]["without_heaviest"]["delta"]) == sign(delta)
              and sum(sign(v["delta"]) == sign(delta) for v in R["seasons"].values()) >= 2)
    R["robust"] = robust
    R["verdict"] = verdict(delta, R["primary"], robust)
    R["verdict_above_600_m"] = verdict(R["zones"]["upper"]["delta"], R["zones"]["upper"], True)
    R["direction"] = "faster on the way up" if delta < 0 else "slower on the way up"
    text = json.dumps(R, indent=1, sort_keys=True)
    (HERE / ("results-dry.json" if dry else "results.json")).write_text(text + "\n")

    pc = lambda v: f"{100 * (math.exp(v) - 1):+.1f}%"
    print("DRY RUN ON MADE-UP OUTCOMES" if dry else "SCORE")
    print(f"tracks {R['tracks']} (down {R['kinds']['down']}, up {R['kinds']['up']}, level {R['kinds']['level']}) on {R['station_days']} station-days")
    q = R["primary"]
    print(f"ln pace, up less down, same day and depth: {delta:+.4f} ({q['lo']:+.4f} to {q['hi']:+.4f}), that is {pc(delta)} ({pc(q['lo'])} to {pc(q['hi'])}); K* {KSTAR}")
    q = R["decoys"]
    print(f"decoys: {q['n']} rotations, mean {q['mean']:+.4f}, sd {q['sd']:.4f}, {q['lowest']:+.4f} to {q['highest']:+.4f}; {q['as_far_from_zero']} as far from 0; p {q['p']:.4f}")
    q = R["left_out"]
    print(f"each day left out: {q['lowest']:+.4f} to {q['highest']:+.4f}, below 0 in {q['below_zero']} of {q['days']}; without {' and '.join(q['heaviest'])}: "
          f"{q['without_heaviest']['delta']:+.4f} ({q['without_heaviest']['lo']:+.4f} to {q['without_heaviest']['hi']:+.4f})")
    q = R["days_with_both"]
    print(f"days with both kinds, raw means: up faster on {q['up_faster']}, slower on {q['up_slower']} of {q['days']}")
    for s, q in R["seasons"].items():
        print(f"  {s}: {q['delta']:+.4f} ({q['lo']:+.4f} to {q['hi']:+.4f}), {q['tracks']} tracks")
    print("  each recorder left out: " + ", ".join(f"{r} {v:+.4f}" for r, v in R["recorder_left_out"].items()))
    for z, q in R["zones"].items():
        print(f"  {'above 600 m' if z == 'upper' else '600 m and deeper'}: {q['delta']:+.4f} ({q['lo']:+.4f} to {q['hi']:+.4f}), {q['up']} tracks going up")
    for name, v in C.items():
        print(f"  {name}: {v:+.4f}")
    q = R["week_clusters"]
    print(f"  whole weeks drawn ({q['clusters']}): {q['lo']:+.4f} to {q['hi']:+.4f}")
    q = R["forecast"]
    print(f"forecast of left-out days: squared error {q['error_without']:.4f} without direction, {q['error_with']:.4f} with; gain {q['gain']:+.2%} ({q['lo']:+.2%} to {q['hi']:+.2%}); "
          f"better on {q['days_better']} days, worse on {q['days_worse']}")
    print(f"verdict: {R['verdict']} ({R['direction']}; robust {robust}); above 600 m: {R['verdict_above_600_m']}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("design", "score") or sys.argv[2:] not in ([], ["--made-up"]):
        sys.exit(__doc__)
    if sys.argv[1] == "design":
        design()
    else:
        score(dry=sys.argv[2:] == ["--made-up"])

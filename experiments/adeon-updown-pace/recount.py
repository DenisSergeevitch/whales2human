"""Second program for plan.md, written from the plan. It shares no code with updown_pace.py.

    python3 -I recount.py [REPO]                  REPO is the root of the repository, by default two folders up from this file
    python3 -I recount.py [REPO] --after FOLDER   added 2026-12-25: instead, recount after.json. FOLDER as for after.py

It splits the tables by hand, keeps every track, column and cross product as an exact fraction and solves every point value
exactly (ln to 40 digits). Resamples use 50-digit decimals. It then compares each value of results.json and each row of
days.csv and prints PASS or FAIL."""
import hashlib
import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction as F
from pathlib import Path

getcontext().prec = 50
ARGS = sys.argv[1:]
AFTER = ARGS[ARGS.index("--after") + 1] if "--after" in ARGS else None
ARGS = ARGS[:ARGS.index("--after")] + ARGS[ARGS.index("--after") + 2:] if AFTER else ARGS
REPO = Path(ARGS[0]) if ARGS else Path(__file__).resolve().parents[2]
MOVED = ("experiments/lander-moved/tables/first-minutes.csv", "20f5547635dd91d52107ed0f779ec599284be777d1c057ffdaaac05463ca97d8")       # of #2968 at f6763417
MARKS = ("experiments/whale-minutes/days.csv", "9cc276e27f70f18844a8f371503b96fb1a8743ef239b1168907f5d2c1e200df2")                    # of #2986 at 244d303a
ADEON, OURS = REPO / "experiments" / "adeon", REPO / "experiments" / "adeon-updown-pace"
PINS = """090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2 corrected/vertical-minutes.csv
10a67e1d35da9334a925a0f61aab3f84b57c9dbe904bd96bbde989fdfcde4306 corrected/season-minutes.csv
0a71789342d135f64ca4ee6b96d8adf07df646c069ae6774d6312c73b4d26267 corrected/first-minutes.csv
3d3f7f54e8fd4a6588af67cc34de7881e442a6e86f65f0d0f7e02e2315805743 pace-ranged-2017-2018.csv
fdc3d369a8f398ec5e8e1af4b7a886407df815ddb73fc7c7960394928fbc0e57 pace-ranged-2018-2020.csv
b0cff817e1028bb2ba504386e93e1adad5fc7a368b7c3ad1af2d8f151830877a corrected/echo-tracks.csv
26d47bd0892fdadb7c293ae7a28beb59c0b4de50b8766e8fd9959c8de97b4d37 length-development.csv"""
K = F(1, 10)
TWO64 = 1 << 64


def stream(seed):
    """SplitMix64 as in the plan: a function that gives the next value below n."""
    s = [seed % TWO64]

    def below(n):
        s[0] = (s[0] + 0x9E3779B97F4A7C15) % TWO64
        z = s[0]
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) % TWO64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) % TWO64
        return (z ^ (z >> 31)) % n
    return below


def lines(name, moved=None):
    raw = (ADEON / name).read_bytes() if moved is None else (Path(moved) / MOVED[0]).read_bytes()
    for row in PINS.splitlines():
        digest, pinned = row.split()
        if pinned == name and hashlib.sha256(raw).hexdigest() != (digest if moved is None else MOVED[1]):
            sys.exit("checksum of " + name)
    head, *body = raw.decode().replace("\r", "").strip("\n").split("\n")
    head = head.split(",")
    return [dict(zip(head, b.split(","))) for b in body]


def ln(text):
    return F(Decimal(text).ln().quantize(Decimal(10) ** -40))


def whales(limit=F(3, 10), moved=None):
    pace, crowd = {}, {}
    for name in ("pace-ranged-2017-2018.csv", "pace-ranged-2018-2020.csv"):
        for r in lines(name):
            pace[r["recording"], r["whale"]] = r["pace"]
            crowd[r["recording"]] = crowd.get(r["recording"], 0) + 1
    size = {(r["recording"], r["whale"]): r["spacing"] for r in lines("length-development.csv") if r["clear"] == "1"}
    bad = {r["recording"] for r in lines("corrected/echo-tracks.csv") if int(r["fitting"]) < 15}
    known = {r["recording"] for r in lines("corrected/echo-tracks.csv")}
    out = []
    for season, name in (("2019-2020", "corrected/vertical-minutes.csv"), ("2017-2018", "corrected/season-minutes.csv"), ("2018-2019", "corrected/first-minutes.csv")):
        per = {}
        for r in lines(name, moved if season == "2018-2019" else None):
            rec = r["recording"][:-5] if r["recording"].endswith(".flac") else r["recording"]
            per.setdefault((rec, r["whale"]), []).append((F(r["minute"]), F(r["depth"]), r))
        for (rec, w), rows in per.items():
            if len(rows) < 2 or (rec, w) not in pace:
                continue
            n = len(rows)
            mm, dm = sum(a for a, _, _ in rows) / n, sum(b for _, b, _ in rows) / n
            slope = sum((a - mm) * (b - dm) for a, b, _ in rows) / sum((a - mm) ** 2 for a, _, _ in rows) / 60      # m/s, positive down
            kind = "down" if slope >= limit else "up" if slope <= -limit else "level"
            day = rows[0][2]["station_day"]
            out.append(dict(rec=rec, whale=int(w), day=day, season=season, recorder=rec.split(".")[0], n=n, kind=kind, speed=abs(slope), km=dm / 1000,
                            band=int(dm // 50), y=ln(pace[rec, w]), far=ln(rows[0][2]["range"]), crowd=ln(str(crowd[rec])),
                            size=ln(size[rec, w]) if (rec, w) in size else None, clean=rec in known and rec not in bad,
                            week=f"{rec.split('.')[0]}-{(int(day[3:7]) * 372 + int(day[7:9]) * 31 + int(day[9:11])) // 7}"))
    out.sort(key=lambda t: (t["rec"], t["whale"]))
    assert len({(t["rec"], t["whale"]) for t in out}) == len(out)
    return out


def plan_columns(T, bands=None, extra=(), level=True, depth=True, zone=None):
    cols = []
    if depth:
        for b in sorted({t["band"] for t in (bands or T)}):
            cols.append(lambda t, b=b: F(t["band"] == b))
        cols.append(lambda t: t["km"])
    cols += list(extra)
    if level:
        cols.append(lambda t: F(t["kind"] == "level"))
    if zone:
        low = zone == "lower"
        cols.append(lambda t: F(t["kind"] == "up" and (t["band"] >= 12) != low))
        cols.append(lambda t: F(t["kind"] == "up" and (t["band"] >= 12) == low))
    else:
        cols.append(lambda t: F(t["kind"] == "up"))
    return cols


def eliminate(M, v, zero, back=False):
    """Forward elimination without exchanging rows. Returns the last coefficient (None if its column drops), or all of them."""
    p = len(M)
    M = [row[:] + [v[i]] for i, row in enumerate(M)]
    keep = []
    for j in range(p):
        if zero(M[j][j], j):
            continue
        keep.append(j)
        for i in range(j + 1, p):
            if M[i][j]:
                f = M[i][j] / M[j][j]
                for c in range(j, p + 1):
                    M[i][c] -= f * M[j][c]
    if not back:
        return M[p - 1][p] / M[p - 1][p - 1] if keep and keep[-1] == p - 1 else None
    x = [M[0][0] * 0] * p
    for j in reversed(keep):
        x[j] = (M[j][p] - sum(M[j][c] * x[c] for c in keep if c > j)) / M[j][j]
    return x


class Fit:
    def __init__(self, T, cols, group=lambda t: t["day"], cluster="day"):
        self.T, self.p = T, len(cols)
        X, y = [[c(t) for c in cols] for t in T], [t["y"] for t in T]
        sets = {}
        for i, t in enumerate(T):
            sets.setdefault(group(t), []).append(i)
        for idx in sets.values():
            for c in range(self.p):
                m = sum(X[i][c] for i in idx) / len(idx)
                if m:
                    for i in idx:
                        X[i][c] -= m
            m = sum(y[i] for i in idx) / len(idx)
            for i in idx:
                y[i] -= m
        self.X, self.y = X, y
        self.names = sorted({t[cluster] for t in T})
        at = {c: k for k, c in enumerate(self.names)}
        self.of = [at[t[cluster]] for t in T]
        self.A = [{} for _ in self.names]
        for i, x in enumerate(X):
            a = self.A[self.of[i]]
            nz = [c for c in range(self.p) if x[c]]
            for c in nz:
                for e in nz:
                    a[c, e] = a.get((c, e), 0) + x[c] * x[e]
        self.b = self.right(y)
        self.dec = None

    def right(self, y):
        b = [{} for _ in self.names]
        for i, x in enumerate(self.X):
            for c in range(self.p):
                if x[c]:
                    b[self.of[i]][c] = b[self.of[i]].get(c, 0) + x[c] * y[i]
        return b

    def sums(self, w=None, zero=F(0)):
        M, v = [[zero] * self.p for _ in range(self.p)], [zero] * self.p
        A, b = (self.A, self.b) if zero == 0 and isinstance(zero, F) else self.dec
        for d in range(len(self.names)):
            m = 1 if w is None else w[d]
            if m:
                for (c, e), q in A[d].items():
                    M[c][e] += m * q
                for c, q in b[d].items():
                    v[c] += m * q
        return M, v

    def delta(self, w=None):
        return eliminate(*self.sums(w), lambda piv, j: piv == 0)

    def beta(self, w=None):
        return eliminate(*self.sums(w), lambda piv, j: piv == 0, back=True)

    def reader(self):
        M, _ = self.sums()
        e = [F(0)] * self.p
        e[-1] = F(1)
        c = eliminate(M, e, lambda piv, j: piv == 0, back=True)
        return [sum(c[k] * x[k] for k in range(self.p) if x[k]) for x in self.X]

    def interval(self, seed=20261225, reps=4000):
        """Days drawn again, in 50-digit decimals. A pivot below 1e-25 of its diagonal counts as zero."""
        dec = lambda q: Decimal(q.numerator) / Decimal(q.denominator)
        self.dec = ([{k: dec(q) for k, q in a.items()} for a in self.A], [{k: dec(q) for k, q in b.items()} for b in self.b])
        below, D, out, failed = stream(seed), len(self.names), [], 0
        for _ in range(reps):
            w = [0] * D
            for _ in range(D):
                w[below(D)] += 1
            M, v = self.sums(w, Decimal(0))
            diag = [M[j][j] for j in range(self.p)]
            got = eliminate(M, v, lambda piv, j: diag[j] <= 0 or piv <= Decimal("1e-25") * diag[j])
            if got is None:
                failed += 1
            else:
                out.append(got)
        out.sort()
        k = len(out) // 40
        return dict(lo=out[k - 1], hi=out[len(out) - k], failed=failed)


def compare(mine, theirs):
    """Every leaf of theirs against mine: words and counts exactly, other numbers within 1e-9."""
    worst, exact, close, wrong = 0.0, 0, 0, []

    def walk(a, b, path):
        nonlocal worst, exact, close
        if isinstance(b, dict):
            if set(a) != set(b):
                wrong.append(path + " keys")
                return
            for k in b:
                walk(a[k], b[k], path + "/" + k)
        elif isinstance(b, list):
            if len(a) != len(b):
                wrong.append(path + " length")
                return
            for n, (x, z) in enumerate(zip(a, b)):
                walk(x, z, f"{path}/{n}")
        elif isinstance(b, (bool, str)) or (isinstance(b, int) and not isinstance(a, (F, Decimal))) or b is None:
            exact += 1
            if a != b:
                wrong.append(f"{path}: {a} against {b}")
        else:
            close += 1
            gap = abs(float(a) - float(b))
            worst = max(worst, gap)
            if gap > 1e-9:
                wrong.append(f"{path}: {float(a)!r} against {b!r}")

    walk(mine, theirs, "")
    return exact, close, worst, wrong


def equal_days(fit):
    """1 / sum of squared shares of the days in the sum of squares of the reader."""
    g, s = fit.reader(), [F(0)] * len(fit.names)
    for i, v in enumerate(g):
        s[fit.of[i]] += v * v
    return sum(s) ** 2 / sum(v * v for v in s)


def look(T):
    """The planned score and its planned companions for one set of tracks, as after.py gives them."""
    dec = lambda q: Decimal(q.numerator) / Decimal(q.denominator)
    days = sorted({t["day"] for t in T})
    first = Fit(T, plan_columns(T))
    delta = first.delta()
    S = dict(tracks=len(T), station_days=len(days), kinds={k: sum(t["kind"] == k for t in T) for k in ("down", "up", "level")},
             primary=dict(delta=delta, equal_days=equal_days(first), **first.interval()))
    gq = first.reader()
    g, y = [dec(q) for q in gq], [dec(q) for q in first.y]
    by_day = {}
    for i, t in enumerate(T):
        by_day.setdefault(t["day"], []).append(i)
    below, far = stream(20261226), 0
    for _ in range(2000):
        z = y[:]
        for d in days:
            idx = by_day[d]
            if len(idx) > 1:
                k = 1 + below(len(idx) - 1)
                for j in range(len(idx)):
                    z[idx[j]] = y[idx[(j + k) % len(idx)]]
        far += abs(sum(a * b for a, b in zip(g, z))) >= abs(dec(delta))
    S["decoy_p"] = F(1 + far, 2001)
    share = [sum(gq[i] ** 2 for i in by_day[d]) for d in days]
    heavy = [days[d] for d in sorted(range(len(days)), key=lambda d: (-share[d], days[d]))[:2]]
    light = Fit([t for t in T if t["day"] not in heavy], plan_columns(T))
    S["without_heaviest"] = dict(days=heavy, delta=light.delta(), **light.interval())
    S["seasons"] = {}
    for s in sorted({t["season"] for t in T}):
        m = Fit([t for t in T if t["season"] == s], plan_columns(T))
        S["seasons"][s] = dict(delta=m.delta(), tracks=len(m.T), equal_days=equal_days(m), **m.interval())
    S["zones"] = {}
    for z in ("upper", "lower"):
        m = Fit(T, plan_columns(T, zone=z))
        S["zones"][z] = dict(delta=m.delta(), up=sum(t["kind"] == "up" and (t["band"] >= 12) == (z == "lower") for t in T), **m.interval())
    sign = lambda v: (v > 0) - (v < 0)
    q = S["primary"]
    robust = S["decoy_p"] < F(1, 40) and sign(S["without_heaviest"]["delta"]) == sign(delta) and sum(sign(v["delta"]) == sign(delta) for v in S["seasons"].values()) >= 2
    S["verdict"] = "CONFIRMED" if not (q["lo"] <= 0 <= q["hi"]) and robust else "REFUTED" if -K < q["lo"] and q["hi"] < K else "INCONCLUSIVE"
    return S


def after(folder):
    """The values of after.json: what the planned tracks add, and the planned score under the corrections of #2968 and #2986."""
    plain, T = whales(), whales(moved=folder)
    raw = (Path(folder) / MARKS[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != MARKS[1]:
        sys.exit("checksum of " + MARKS[0])
    head, *body = raw.decode().strip("\n").split("\n")
    head = head.split(",")
    said = {}
    for line in body:
        r = dict(zip(head, line.split(",")))
        if r["recorder"][:3] == "BLE":
            said[r["recorder"][-3:], r["day"]] = r["kind"]
    mark = lambda t: said.get((t["recorder"][-3:], t["day"][3:]), "absent")
    seasons = sorted({t["season"] for t in plain})
    rest = Fit([t for t in plain if t["recorder"] != "AMAR384"], plan_columns(plain))
    planned = dict(equal_days=equal_days(Fit(plain, plan_columns(plain))),
                   equal_days_by_season={s: equal_days(Fit([t for t in plain if t["season"] == s], plan_columns(plain))) for s in seasons},
                   without_AMAR384=dict(delta=rest.delta(), tracks=len(rest.T), equal_days=equal_days(rest), **rest.interval()))
    a = {(t["rec"], t["whale"]): t for t in plain if t["season"] == "2018-2019"}
    b = {(t["rec"], t["whale"]): t for t in T if t["season"] == "2018-2019"}
    both = sorted(set(a) & set(b))
    gap = sorted(abs(a[k]["km"] - b[k]["km"]) * 1000 for k in both)
    marks = {}
    for day, m in {(t["day"], mark(t)) for t in plain}:
        marks[m or "cannot tell"] = marks.get(m or "cannot tell", 0) + 1
    other = [t for t in plain if mark(t) == "other"]
    R = dict(note="after the score, no vote", tables=dict([MOVED, MARKS]), planned=planned, with_2968=look(T),
             tracks_2018_2019=dict(planned=len(a), with_2968=len(b), in_both=len(both), same_kind=sum(a[k]["kind"] == b[k]["kind"] for k in both),
                                   same_band=sum(a[k]["band"] == b[k]["band"] for k in both), median_change_of_depth_m=gap[len(gap) // 2]),
             days_by_2986=marks, tracks_on_other_days={k: sum(t["kind"] == k for t in other) for k in ("down", "up", "level")},
             without_other_days=look([t for t in plain if mark(t) != "other"]),
             with_2968_without_other_days=look([t for t in T if mark(t) != "other"]))
    exact, close, worst, wrong = compare(R, json.loads((OURS / "after.json").read_text()))
    pct = lambda v: f"{float(v):+.4f}"
    for name, key in (("with the depths of #2968", "with_2968"), ("without the days #2986 marks other", "without_other_days"), ("both", "with_2968_without_other_days")):
        S = R[key]
        q, s = S["primary"], S["seasons"]["2018-2019"]
        print(f"{name}: tracks {S['tracks']} on {S['station_days']} station-days, delta {pct(q['delta'])} ({pct(q['lo'])} to {pct(q['hi'])}), verdict {S['verdict']}; "
              f"2018-2019 {pct(s['delta'])} ({pct(s['lo'])} to {pct(s['hi'])})")
    q = planned["without_AMAR384"]
    print(f"planned tables without AMAR384 {pct(q['delta'])} ({pct(q['lo'])} to {pct(q['hi'])}), worth {float(planned['equal_days']):.1f} equal days with every recorder")
    print(f"compared {exact} exact values and {close} numbers of after.json (largest difference {worst:.2e})")
    for line in wrong[:20]:
        print("  differs:", line)
    print("FAIL" if wrong else "PASS (after.json)")
    return 1 if wrong else 0


def main():
    T = whales()
    days = sorted({t["day"] for t in T})
    kinds = {k: sum(t["kind"] == k for t in T) for k in ("down", "up", "level")}
    R = dict(dry_run=False, kstar=K, tracks=len(T), station_days=len(days), kinds=kinds)
    first = Fit(T, plan_columns(T))
    delta = first.delta()
    R["primary"] = dict(delta=delta, **first.interval())

    # decoys in 50-digit decimals from exact weights
    dec = lambda q: Decimal(q.numerator) / Decimal(q.denominator)
    g, y = [dec(q) for q in first.reader()], [dec(q) for q in first.y]
    by_day = {}
    for i, t in enumerate(T):
        by_day.setdefault(t["day"], []).append(i)
    below, decoy = stream(20261226), []
    for _ in range(2000):
        z = y[:]
        for d in days:
            idx = by_day[d]
            if len(idx) > 1:
                k = 1 + below(len(idx) - 1)
                for j in range(len(idx)):
                    z[idx[j]] = y[idx[(j + k) % len(idx)]]
        decoy.append(sum(a * b for a, b in zip(g, z)))
    mean = sum(decoy) / 2000
    far = sum(abs(v) >= abs(dec(delta)) for v in decoy)
    R["decoys"] = dict(n=2000, mean=mean, sd=(sum((v - mean) ** 2 for v in decoy) / 1999).sqrt(), lowest=min(decoy), highest=max(decoy), as_far_from_zero=far, p=F(1 + far, 2001))

    # days left out
    gq = first.reader()
    share = [sum(gq[i] ** 2 for i in by_day[d]) for d in days]
    share = [s / sum(share) for s in share]
    without = []
    for d in range(len(days)):
        w = [1] * len(days)
        w[d] = 0
        without.append(first.delta(w))
    heavy = [days[d] for d in sorted(range(len(days)), key=lambda d: (-share[d], days[d]))[:2]]
    rest = Fit([t for t in T if t["day"] not in heavy], plan_columns(T))
    R["left_out"] = dict(lowest=min(without), highest=max(without), below_zero=sum(v < 0 for v in without), days=len(days), heaviest=heavy,
                         without_heaviest=dict(delta=rest.delta(), **rest.interval()))
    gap = {}
    for d in days:
        up = [T[i]["y"] for i in by_day[d] if T[i]["kind"] == "up"]
        down = [T[i]["y"] for i in by_day[d] if T[i]["kind"] == "down"]
        if up and down:
            gap[d] = sum(up) / len(up) - sum(down) / len(down)
    R["days_with_both"] = dict(days=len(gap), up_faster=sum(v < 0 for v in gap.values()), up_slower=sum(v > 0 for v in gap.values()))
    table = ["station_day,down,up,level,weight,delta_without_day,up_less_down"]
    for d, day in enumerate(days):
        n = [sum(T[i]["kind"] == k for i in by_day[day]) for k in ("down", "up", "level")]
        table.append(f"{day},{n[0]},{n[1]},{n[2]},{float(share[d]):.5f},{float(without[d]):+.6f},{'' if day not in gap else format(float(gap[day]), '+.6f')}")

    R["seasons"] = {}
    for s in sorted({t["season"] for t in T}):
        m = Fit([t for t in T if t["season"] == s], plan_columns(T))
        R["seasons"][s] = dict(delta=m.delta(), tracks=len(m.T), **m.interval())
    R["recorder_left_out"] = {r: Fit([t for t in T if t["recorder"] != r], plan_columns(T)).delta() for r in sorted({t["recorder"] for t in T})}
    R["zones"] = {}
    for z in ("upper", "lower"):
        m = Fit(T, plan_columns(T, zone=z))
        R["zones"][z] = dict(delta=m.delta(), up=sum(t["kind"] == "up" and (t["band"] >= 12) == (z == "lower") for t in T), **m.interval())

    moving = [t for t in T if t["kind"] != "level"]
    longer = [t for t in T if t["n"] >= 3]
    sized = [t for t in T if t["size"] is not None]
    clean = [t for t in T if t["clean"]]
    deep = [t for t in T if t["band"] >= 3]
    ups, downs = [t["y"] for t in T if t["kind"] == "up"], [t["y"] for t in T if t["kind"] == "down"]
    C = {
        "raw difference of means, moving tracks": sum(ups) / len(ups) - sum(downs) / len(downs),
        "depth only, no day": Fit(T, plan_columns(T), group=lambda t: 0).delta(),
        "day only, no depth": Fit(T, plan_columns(T, depth=False)).delta(),
        "without level tracks": Fit(moving, plan_columns(moving, level=False)).delta(),
        "with vertical speed": Fit(T, plan_columns(T, extra=[lambda t: t["speed"]])).delta(),
        "with ln range": Fit(T, plan_columns(T, extra=[lambda t: t["far"]])).delta(),
        "with ln whales in the recording": Fit(T, plan_columns(T, extra=[lambda t: t["crowd"]])).delta(),
        "tracks with a clear pulse spacing": Fit(sized, plan_columns(sized)).delta(),
        "the same with ln pulse spacing": Fit(sized, plan_columns(sized, extra=[lambda t: t["size"]])).delta(),
        "within one recording": Fit(T, plan_columns(T), group=lambda t: t["rec"]).delta(),
        "within day and 50 m band": Fit(T, plan_columns(T), group=lambda t: (t["day"], t["band"])).delta(),
        "three minutes of depth or more": Fit(longer, plan_columns(longer)).delta(),
        "recordings where every echo fits": Fit(clean, plan_columns(clean)).delta(),
        "150 m and deeper": Fit(deep, plan_columns(deep)).delta(),
    }
    for limit, name in ((F(1, 5), "moving from 0.2 m/s"), (F(1, 2), "moving from 0.5 m/s")):
        S = whales(limit)
        C[name] = Fit(S, plan_columns(S)).delta()
    R["controls"] = C
    R["control_tracks"] = {"tracks with a clear pulse spacing": len(sized), "three minutes of depth or more": len(longer), "recordings where every echo fits": len(clean),
                           "150 m and deeper": len(deep), "without level tracks": len(moving)}
    weeks = Fit(T, plan_columns(T), cluster="week")
    R["week_clusters"] = dict(clusters=len(weeks.names), **weeks.interval())

    # forecast of days that had no part in the fit
    less = Fit(T, plan_columns(T)[:-1])
    errors = []
    for d, day in enumerate(days):
        w = [1] * len(days)
        w[d] = 0
        bf, br = first.beta(w), less.beta(w)
        errors.append((sum((first.y[i] - sum(bf[k] * first.X[i][k] for k in range(first.p))) ** 2 for i in by_day[day]),
                       sum((less.y[i] - sum(br[k] * less.X[i][k] for k in range(less.p))) ** 2 for i in by_day[day])))
    below, gains = stream(20261226), []
    for _ in range(4000):
        a = b = F(0)
        for _ in errors:
            e = errors[below(len(errors))]
            a, b = a + e[0], b + e[1]
        gains.append(1 - a / b)
    gains.sort()
    ef, er = sum(e[0] for e in errors), sum(e[1] for e in errors)
    R["forecast"] = dict(error_without=er, error_with=ef, gain=1 - ef / er, lo=gains[99], hi=gains[3900], days_better=sum(a < b for a, b in errors), days_worse=sum(a > b for a, b in errors))

    sign = lambda v: (v > 0) - (v < 0)
    q = R["primary"]
    R["robust"] = bool(R["decoys"]["p"] < F(1, 40) and sign(R["left_out"]["without_heaviest"]["delta"]) == sign(delta)
                       and sum(sign(v["delta"]) == sign(delta) for v in R["seasons"].values()) >= 2)

    def verdict(ci, robust):
        if not (ci["lo"] <= 0 <= ci["hi"]) and robust:
            return "CONFIRMED"
        return "REFUTED" if -K < ci["lo"] and ci["hi"] < K else "INCONCLUSIVE"

    R["verdict"] = verdict(q, R["robust"])
    R["verdict_above_600_m"] = verdict(R["zones"]["upper"], True)
    R["direction"] = "faster on the way up" if delta < 0 else "slower on the way up"

    # compare
    theirs = json.loads((OURS / "results.json").read_text())
    theirs.pop("inputs")
    exact, close, worst, wrong = compare(R, theirs)
    rows = (OURS / "days.csv").read_text().strip("\n").split("\n")
    if rows != table:
        wrong.append(f"days.csv: {sum(a != b for a, b in zip(rows, table)) + abs(len(rows) - len(table))} rows differ")
    pct = lambda v: f"{float(v):+.4f}"
    print(f"tracks {len(T)} (down {kinds['down']}, up {kinds['up']}, level {kinds['level']}) on {len(days)} station-days")
    print(f"delta {pct(delta)} ({pct(q['lo'])} to {pct(q['hi'])}), K* {float(K)}, decoys mean {pct(R['decoys']['mean'])} sd {float(R['decoys']['sd']):.4f} p {float(R['decoys']['p']):.4f}")
    print(f"left out {pct(R['left_out']['lowest'])} to {pct(R['left_out']['highest'])}; above 600 m {pct(R['zones']['upper']['delta'])} "
          f"({pct(R['zones']['upper']['lo'])} to {pct(R['zones']['upper']['hi'])}); forecast gain {float(R['forecast']['gain']):+.4%}")
    print(f"verdict {R['verdict']}, above 600 m {R['verdict_above_600_m']}")
    print(f"compared {exact} exact values, {close} numbers (largest difference {worst:.2e}) and {len(table)} rows of days.csv")
    for line in wrong[:20]:
        print("  differs:", line)
    print("FAIL" if wrong else "PASS")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(after(AFTER) if AFTER else main())

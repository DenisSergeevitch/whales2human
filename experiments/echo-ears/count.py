#!/usr/bin/env python3
"""Do echoes help several microphones to place a whale? The count and its rules.

    python3 count.py hear FOLDER practice|test       reads the sound: arrivals_DAY.csv (every loud peak) and lines_DAY.csv (every line of surface echoes)
    python3 count.py learn                           the mended numbers, from the practice with all four microphones: numbers.csv
    python3 count.py halves                          the same learned on one half of the practice and used on the other
    python3 count.py practice|test                   the count, from these tables and published.csv alone: places_DAY.csv and the verdicts
    python3 count.py chance practice|test            the best way when the recordings are slid against each other, 8 times

FOLDER holds the files 10M_ch2, 10M_ch3 and 10S_ch1 (practice: also 10S_ch5) of 30 March 2002. Practice: minutes 0 to 10, test: minutes 10 to 25.
All times are s after minute 0 on the clock of the second recorder. The first one is late by 2.3395 s.
"""
import csv, pathlib, sys
import numpy as np
import ears

HERE = pathlib.Path(__file__).resolve().parent
MICROPHONES = dict(G=("10M_ch2", 2.3395, 10658.04, 14953.63, 1530.55), H=("10M_ch3", 2.3395, 12788.99, 11897.12, 1556.14), I=("10S_ch1", 0., 14318.86, 16189.18, 1553.58), J=("10S_ch5", 0., 8672.59, 18064.35, 1361.93))      # file, s late, east, north, depth in m
DAYS = dict(practice=(0, 600, "GHIJ"), test=(600, 1500, "GHI"))         # first and last s, microphones
CLEAN = .004                                                # s: a peak this near to the time of an echo is taken for it
TOLD = 700.                                                 # m: depth that the usual way is told, the middle of what the four teams found
HEARD, AROUND = 5, 15.                                      # arrivals that a place needs; s around it
RIGHT, SHARE, WORSE, BETTER, ROOM = 100., .80, 2., 2 / 3, 20.           # m; least share of moments; rule 2; rule 3; m, rule 4
UNSURE = .006                                               # s: how far a microphone may be off (6 ms is 9 m)


def table(path): return list(csv.DictReader(open(path)))


def write(path, rows):
    with open(path, "w", newline="") as f: o = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); o.writeheader(); o.writerows(rows)


def hear(folder, day):
    import scipy.io.wavfile as wav
    import ear
    a, b, use = DAYS[day]; A, B = [], []
    for m in use:
        name, late, *_ = MICROPHONES[m]; files = sorted((int(p.stem.split("_")[-1].split("-")[0]) * 60, p) for p in pathlib.Path(folder).glob(name + "_*.wav")); x = np.concatenate([wav.read(p)[1] for s, p in files if a <= s < b]).astype("f4"); assert len(x) == (b - a) * ear.FS, (m, len(x))
        t, L = ear.peaks(x) + a - late, ear.minutes(x); print(m, len(x) / ear.FS, "s,", len(t), "peaks,", len(L), "lines of surface echoes", flush=True); A += [dict(microphone=m, s=f"{v:.4f}") for v in t]
        B += [dict(microphone=m, line=i, middle=round(q["mid"] + a - late, 2), echo=round(q["ms"], 1), drift=round(q["way"], 2), score=round(q["score"], 1), pure=round(q["pure"], 2), clicks=" ".join(f"{v + a - late:.4f}" for v in q["at"])) for i, q in enumerate(L)]
    write(HERE / f"arrivals_{day}.csv", A); write(HERE / f"lines_{day}.csv", B)


def load(day):
    A, B, use = table(HERE / f"arrivals_{day}.csv"), table(HERE / f"lines_{day}.csv"), DAYS[day][2]
    return [np.array([float(r["s"]) for r in A if r["microphone"] == m]) for m in use], np.array([MICROPHONES[m][2:] for m in use]), [[dict(mid=float(r["middle"]), ms=float(r["echo"]), way=float(r["drift"]), at=np.array(r["clicks"].split(), float)) for r in B if r["microphone"] == m] for m in use]


def clean(T, L):
    """The peaks without those that are echoes by the lines of the same microphone."""
    out = []
    for t, l in zip(T, L):
        bad = np.zeros(len(t), bool)
        for q in l: e = q["at"] + (q["ms"] + q["way"] * (q["at"] - q["mid"])) / 1e3; i = np.clip(np.searchsorted(t, e), 1, len(t) - 1); [np.put(bad, j[np.abs(t[j] - e) < CLEAN], True) for j in (i - 1, i)]
        out.append(t[~bad])
    return out


def numbers():
    """The mended numbers."""
    r = {q["what"]: float(q["value"]) for q in table(HERE / "numbers.csv")}; return lambda use: ears.Water(r["straight"], r["over"], tuple(r[m] / 1e3 for m in use))


def judge(moments):
    """The published way: White and others, where they have no mark Nosal and Frazer. And the shallowest and the deepest of the four teams."""
    P = {float(r["s"]): r for r in table(HERE / "published.csv")}; way, deep = [], []
    for t in moments:
        r = P[t]; k = next((k for k in ("white", "nosal") if r[k + "_east"] and r[k + "_north"]), None); way.append([float(r[f"{k}_{p}"]) for p in ("east", "north")] if k else [np.nan] * 2); d = [float(r[k + "_depth"]) for k in ("white", "giraudet", "morrissey", "nosal") if r[k + "_depth"]]; deep.append([min(d), max(d)] if len(d) > 1 else [np.nan] * 2)
    return np.array(way), np.array(deep)


def placed(F, moments, n):
    """The smooth way at the moments, where five or more arrivals at other ears belong to clicks of the 15 s before and after."""
    made = F["made"][F["click"]]; ok = np.array([(np.abs(made - t) <= AROUND).sum() >= HEARD for t in moments]) & (moments >= F["knots"][0]) & (moments <= F["knots"][-1]); return np.where(ok[:, None], ears.at(F, moments), np.nan)


def by_window(R, moments): R = {r[0]: r[1:4] for r in R}; return np.array([R.get(t, [np.nan] * 3) for t in moments])


def side(X, way):
    """On which side of the line through two microphones the published way runs."""
    w = np.nanmedian(way, 0); return int(np.sign((X[1, 0] - X[0, 0]) * (w[1] - X[0, 1]) - (X[1, 1] - X[0, 1]) * (w[0] - X[0, 0])))


def left_out(F, T, X, water, m):
    """The clicks of a way at a microphone that had no part in it: middle miss in ms, and how many of 100 clicks arrive within 5 ms of it, less chance."""
    W = ears.at(F, F["made"]); o = []
    for e in (m, m + len(X)):
        v = F["made"] + ears.slope(W, X, e, water)[0]; t = T[m]; d = np.concatenate([t[a:b] - c for a, b, c in zip(np.searchsorted(t, v - .4), np.searchsorted(t, v + .4), v)]) * 1e3; h = np.array([(np.abs(d - x) <= 5).sum() for x in np.arange(-390, 391, 2)]); i = int(h.argmax()); near = d[np.abs(d - (-390 + 2 * i)) <= 5]; o += [round(float(np.median(near)), 1), round(100 * (h[i] - float(np.median(h))) / len(v))]
    return o


def run(day):
    a, b, use = DAYS[day]; T, X, L = load(day); use3 = [use.index(m) for m in "GHI"]; moments = np.arange(a + 15., b - 14, 20.); way, deep = judge(moments); known = np.isfinite(way[:, 0]); mended = numbers(); C = clean(T, L); R, P = {}, []
    print(f"{day}: {len(moments)} moments, {known.sum()} with a published place. Peaks taken for echoes: " + ", ".join(f"{m} {len(t) - len(c)} of {len(t)}" for m, t, c in zip(use, T, C)))
    sets = {"GHI": use3} if day == "test" else {"GHIJ": [0, 1, 2, 3], "GHI": use3, "GIJ": [0, 2, 3], "HIJ": [1, 2, 3], "GHJ": [0, 1, 3]}
    for name, k in sets.items():
        t, c, x, l = [T[i] - a for i in k], [C[i] - a for i in k], X[k], [L[i] for i in k]
        for lab, s, d in (("full sound, depth searched", t, None), ("full sound, depth told", t, TOLD), ("echoes taken out, depth searched", c, None), ("echoes taken out, depth told", c, TOLD)): q = ears.straight(s, x, b - a, d); q[:, 0] += a; R[name, lab] = by_window(q, moments)
        for lab, w in (("echoes as ears", ears.Water()), ("echoes as ears, mended numbers", mended(name))):
            W = ears.whales([T[i] for i in k], x, l, w); F = W[0]["way"]; R[name, lab] = placed(F, moments, len(k)); print(f"{name}, {lab}: {len(W)} ways, scores {', '.join(str(round(q['score'])) for q in W)}; {F['knots'][0]:.0f} to {F['knots'][-1]:.0f} s, {len(W[0]['lines'])} lines, {len(F['made'])} clicks, {len(F['miss'])} arrivals within 4 ms, middle miss {1e3 * np.median(np.abs(F['miss'])):.1f} ms", flush=True)
    for name in ("GH", "GI", "HI"):
        k = [use.index(m) for m in name]; x = X[k]
        for lab, w in (("echoes as ears, side told", ears.Water()), ("echoes as ears, side told, mended numbers", mended(name))):
            W = ears.whales([T[i] for i in k], x, [L[i] for i in k], w, many=1, side=side(x, way)); F = W[0]["way"]; R[name, lab] = placed(F, moments, 2); m = next(i for i in use3 if i not in k); full = mended(use) if "mended" in lab else ears.Water(); late = full.late or (0.,) * len(use); o = left_out(F, [t - s for t, s in zip(T, late)], X, full, m)
            print(f"{name}, {lab}: score {W[0]['score']:.0f}; the third microphone, {use[m]}, hears the clicks {o[0]:+.0f} ms beside the time ({o[1]} of 100 clicks above chance), their echoes {o[2]:+.0f} ms ({o[3]} of 100)", flush=True)
    print("\nmicrophones, way: moments with a place of those with a published one | m off, middle (90 of 100 within) | east, north | depth inside the teams' range, of 100; below their middle, m"); O = {}
    for (name, lab), W in R.items():
        ok = known & np.isfinite(W[:, 0]); d = np.hypot(*(W[:, :2] - way).T)[ok]; z = W[:, 2][ok]; g = deep[ok]; f = np.isfinite(g[:, 0]); inside = np.mean((z >= g[:, 0] - ROOM)[f] & (z <= g[:, 1] + ROOM)[f]) if f.any() else np.nan; O[name, lab] = (np.median(d), ok.sum() / known.sum(), inside)
        print(f"  {name:4s} {lab:42s} {ok.sum():3d} of {known.sum()} | {np.median(d):5.0f} ({np.quantile(d, .9):5.0f}) | {np.median((W[:, 0] - way[:, 0])[ok]):+5.0f} {np.median((W[:, 1] - way[:, 1])[ok]):+5.0f} | {100 * inside:3.0f}, {np.median(z[f] - g[f].mean(1)):+4.0f}")
        P += [dict(microphones=name, how=lab, s=round(t), east=round(w[0], 1), north=round(w[1], 1), depth=round(w[2], 1), published_east=round(p[0]) if np.isfinite(p[0]) else "", published_north=round(p[1]) if np.isfinite(p[0]) else "", off=round(float(np.hypot(*(w[:2] - p))), 1) if np.isfinite(p[0]) else "") for t, w, p in zip(moments, W, way) if np.isfinite(w[0])]
    write(HERE / f"places_{day}.csv", P); verdicts(O)


def verdicts(O):
    say = lambda ok: "HELD" if ok else "NOT HELD"; a, b = O["GHI", "echoes as ears"], O["GHI", "echoes as ears, mended numbers"]; f = min(O["GHI", "full sound, depth searched"][0], O["GHI", "full sound, depth told"][0])
    print(f"\nRULE 1  three microphones, echoes as ears: {a[0]:.0f} m off, {100 * a[1]:.0f} of 100 moments placed, asked for: {RIGHT:.0f} m or less and {100 * SHARE:.0f} or more: {say(a[0] <= RIGHT and a[1] >= SHARE)}")
    print(f"RULE 2  the usual way with the full sound, in the better of two ways: {f:.0f} m off, {f / a[0]:.1f} times as much, asked for: {WORSE:.0f} times or more: {say(f >= WORSE * a[0])}")
    print(f"RULE 3  mended numbers: {b[0]:.0f} m off instead of {a[0]:.0f}, asked for: two thirds or less: {say(b[0] <= BETTER * a[0])}")
    print(f"RULE 4  depth inside the range of the four teams, 20 m of room on both sides: {100 * a[2]:.0f} of 100 moments, asked for: {100 * SHARE:.0f} or more: {say(a[2] >= SHARE)}")


def learned(T, X, L, first=0., last=600.):
    p = ears.whales(T, X, L, many=1)[0]["lines"]; return ears.smooth(T, X, p[(p[:, 0] >= first) & (p[:, 0] < last)], L, ears.Water(), learn=UNSURE)["water"]


def halves():
    T, X, L = load("practice"); k = [0, 1, 2]; A = {}
    for lab, a, b in (("first", 0, 300), ("second", 300, 600)):
        moments = np.arange(a + 15., b - 14, 20.); way = judge(moments)[0]; other = learned(T, X, L, *((300., 600.) if a == 0 else (0., 300.))); o = []
        for w in (ears.Water(), ears.Water(other.straight, other.over, other.late[:3])): W = placed(ears.whales([T[i] for i in k], X[k], [L[i] for i in k], w, many=1)[0]["way"], moments, 3); o.append(np.nanmedian(np.hypot(*(W[:, :2] - way).T)))
        print(f"G, H and I in the {lab} five minutes: {o[0]:.0f} m off, with numbers learned on the other five minutes from all four microphones {o[1]:.0f} m (over the surface {other.over:.1f} m/s, " + ", ".join(f"{m} {1e3 * v:+.1f}" for m, v in zip("GHIJ", other.late)) + " ms late)")


def learn():
    T, X, L = load("practice"); W = learned(T, X, L); write(HERE / "numbers.csv", [dict(what="straight", value=W.straight, unit="m/s, not learned"), dict(what="over", value=round(float(W.over), 1), unit="m/s"), *(dict(what=m, value=round(1e3 * float(v), 1), unit="ms late") for m, v in zip("GHIJ", W.late))]); print(open(HERE / "numbers.csv").read())


def chance(day):
    """The recordings of the microphones slid against each other by 40 s or more. What is the best way then?"""
    a, b, _ = DAYS[day]; T, X, L = load(day); k = [DAYS[day][2].index(m) for m in "GHI"]; long = b - a; rng = np.random.default_rng(0); o = []
    for _ in range(8):
        T2, L2 = [], []
        for i, d in zip(k, rng.uniform(40, long - 60, 3)):
            T2.append(np.sort((T[i] - a + d) % long)); q = [dict(l, mid=(l["mid"] - a + d) % long, at=l["at"] - l["mid"] + (l["mid"] - a + d) % long) for l in L[i]]; L2.append([l for l in q if l["at"].min() > 0 and l["at"].max() < long])
        o.append(ears.chain(ears.nodes(T2, X[k], L2, ears.Water()))[0])
    print(f"{day}, G, H and I slid against each other: best ways {', '.join(str(round(s)) for s in sorted(o, reverse=True))}. In truth {ears.chain(ears.nodes([T[i] for i in k], X[k], [L[i] for i in k], ears.Water()))[0]:.0f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "hear": hear(a[1], a[2])
    elif a[0] == "chance": chance(a[1])
    elif a[0] == "learn": learn()
    elif a[0] == "halves": halves()
    else: run(a[0])

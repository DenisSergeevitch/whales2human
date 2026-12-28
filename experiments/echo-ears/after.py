#!/usr/bin/env python3
"""What the programs of the plan show on other sound, and why. All of it was done after the count, so it is exploratory.

    python3 after.py hear FOLDER       reads the sound of 25 March 2002: arrivals_several.csv and lines_several.csv
    python3 after.py teams             the test against each of the four teams alone, and the teams against each other; the rules with each team alone, and with the marks of the first team as the plan words it
    python3 after.py cuts              the count once more, with the second put back that the recording of microphone H lost: places_filled.csv
    python3 after.py wide              the usual way of the test, with the whole hump of each echo taken out
    python3 after.py third             the test with two microphones: does the third one, which had no part, hear the clicks and their echoes when the place asks for it?
    python3 after.py several           25 March: the whales that five microphones find, ways.csv, and every line of echoes that belongs to none, left.csv
    python3 after.py fewer HOW         25 March with four and with three of the five microphones. HOW: ears (our program), full (the tracker of T-1254, full sound) or clean (the same, echoes taken out)
    python3 after.py tracker           25 March: the tracker of T-1254, unchanged, with the full sound and with the echoes taken out: tracker.csv
    python3 after.py mixture           25 March: the whale that comes out when an echo of whale 1 is taken for a straight click: mixture.csv. Does it click on its own?
    python3 after.py motion            the test: the steps of the whale from one minute to the next, and a published way that lies aside
    python3 after.py tables FOLDER     25 March: the five position tables of Glotin and others 2008 beside our ways and the mixture: beside.csv

FOLDER of hear holds the files 3M_ch4, 3M_ch5, 3M_ch6, 3S_ch5 and 3S_ch6. The first recorder is late by 1.4987 s, all times are s on the clock of the second one.
FOLDER of tables holds position_baleine_1.txt to _5.txt (SHA-256 in ../bahamas_echo.py). They may not be copied, so our tables hold only distances from them.
"""
import hashlib, importlib.util, itertools, multiprocessing, pathlib, sys
import numpy as np
import count, ears
from count import HERE, table, write

SEVERAL = dict(A=("3M_ch4", 1.4987, 18501.34, 9494.38, 1687.63), B=("3M_ch5", 1.4987, 10447.48, 4244.37, 1677.27), C=("3M_ch6", 1.4987, 14119.88, 3034.43, 1627.08), E=("3S_ch5", 0., 12557.48, 7471.71, 1670.99), F=("3S_ch6", 0., 17691.59, 1975.28, 1633.92))      # file, s late, east, north, depth in m
PARTS = ("35-40", "40-45", "45-50", "50-55"); LONG = 1200.
CUTS = ((1396.345, .615), (1399.2, .385))                   # s in the files of H where sound is lost, and how much
TABLES = {1: "44df29ec311191ce71dca56aa066b5741172dd4ec453f9640eeafd936a711b92", 2: "88b27f97f9cdbee309c65cb6563b25ed0f8d4016dc5438e7ff8706abdd3d085d", 3: "bf818fd489faec2916444a55cb99c45c2f4f7568bafe7f4bcc1b2f6862d0b1f6", 4: "30485c3102404ba9b4c0c2050a37efb494811ea915efcf050cd6f87d86e2e80d", 5: "de8ad3cc3ad85281da4d32d9f92015f1431abc9c94194ef445bd4a8b1d4e7695"}
THEIRS = "ABCF"; FLAT = ears.Water(1500., 1500.)            # microphones and speed of sound of the five tables
GHOST = np.r_[688., np.arange(690., 947., 10.), 947.]       # s: the time of table 2
FAR, EDGE = 300., 30.                                       # m: a track farther than this from all our ways is no whale of ours; s: a way still counts so long before and after


# ---------------------------------------------------------------- tables

def _hear(job):
    import scipy.io.wavfile as wav
    import ear
    folder, m = job; name, late, *_ = SEVERAL[m]; x = np.concatenate([wav.read(f"{folder}/{name}_{p}.wav")[1] for p in PARTS]).astype("f4"); assert len(x) == LONG * ear.FS, m; return m, ear.peaks(x) - late, [dict(q, mid=q["mid"] - late, at=q["at"] - late) for q in ear.minutes(x)]


def hear(folder):
    A, B = [], []
    with multiprocessing.Pool(3) as pool:
        for m, t, L in pool.imap(_hear, [(folder, m) for m in SEVERAL]):
            print(m, len(t), "peaks,", len(L), "lines of surface echoes", flush=True); A += [dict(microphone=m, s=f"{v:.4f}") for v in t]
            B += [dict(microphone=m, line=i, middle=round(q["mid"], 2), echo=round(q["ms"], 1), drift=round(q["way"], 2), score=round(q["score"], 1), pure=round(q["pure"], 2), clicks=" ".join(f"{v:.4f}" for v in q["at"])) for i, q in enumerate(L)]
    write(HERE / "arrivals_several.csv", A); write(HERE / "lines_several.csv", B)


def load():
    A, B = table(HERE / "arrivals_several.csv"), table(HERE / "lines_several.csv")
    return [np.array([float(r["s"]) for r in A if r["microphone"] == m]) for m in SEVERAL], np.array([v[2:] for v in SEVERAL.values()]), [[dict(mid=float(r["middle"]), ms=float(r["echo"]), way=float(r["drift"]), at=np.array(r["clicks"].split(), float)) for r in B if r["microphone"] == m] for m in SEVERAL]


def saved():
    """The ways of ways.csv, as ears.at() takes them."""
    R = table(HERE / "ways.csv"); return [dict(knots=np.array([float(r["s"]) for r in R if r["whale"] == w]), places=np.array([[float(r[k]) for k in ("east", "north", "depth")] for r in R if r["whale"] == w])) for w in sorted({r["whale"] for r in R})]


# ---------------------------------------------------------------- the judge

def teams():
    """The rules take White and others first. How far off are the ways of the test from each team, and the teams from each other?"""
    J = table(HERE / "published.csv"); at = {int(r["s"]): r for r in J}; names = [k[:-5] for k in J[0] if k.endswith("_east")]; moments = range(615, 1476, 20)
    place = lambda t, k: np.array([float(at[t][f"{k}_{a}"]) for a in ("east", "north")]) if at[t][k + "_east"] and at[t][k + "_north"] else None; far = lambda d: f"{np.median(d):.0f} m ({len(d)})" if d else "none"
    print("Minutes 10 to 25 of 30 March, middle distance on the map (moments). The teams from each other:")
    for a, b in itertools.combinations(names, 2): print(f"  {a} and {b}: " + far([np.hypot(*(place(t, a) - place(t, b))) for t in moments if place(t, a) is not None and place(t, b) is not None]))
    R = [r for r in table(HERE / "places_test.csv") if r["microphones"] == "GHI" and r["east"]]; print("Three microphones, from each team:")
    for how in dict.fromkeys(r["how"] for r in R):
        Q = [(int(float(r["s"])), np.array([float(r["east"]), float(r["north"])]), r["off"]) for r in R if r["how"] == how]; print(f"  {how}: " + ", ".join(f"{k} " + far([np.hypot(*(p - place(t, k))) for t, p, _ in Q if place(t, k) is not None]) for k in names) + " | by the plan, minutes 10 to 15, 15 to 20, 20 to 25: " + ", ".join(far([float(o) for t, _, o in Q if a <= t < a + 300 and o]) for a in (600, 900, 1200)))
    ways = {how: [(int(float(r["s"])), np.array([float(r["east"]), float(r["north"])])) for r in R if r["how"] == how] for how in dict.fromkeys(r["how"] for r in R)}; both = ("full sound, depth searched", "full sound, depth told"); word = lambda ok: "held" if ok else "NOT HELD"
    def rules(judge):
        d = {how: [np.hypot(*(p - judge(t))) for t, p in Q if judge(t) is not None] for how, Q in ways.items()}; m = {how: float(np.median(v)) for how, v in d.items()}; e, w, u = m["echoes as ears"], m["echoes as ears, mended numbers"], min(m[k] for k in both)
        return f"1. {e:.1f} m, {word(e <= count.RIGHT)}; 2. the usual way {u:.0f} m, {u / e:.1f} times, {word(u >= count.WORSE * e)}; 3. with the mended numbers {w:.1f} m, {w / e:.2f} of it, {word(w <= count.BETTER * e)}", m, d
    print("Rules 1 to 3 if one team alone is the judge:"); [print(f"  {k}: {rules(lambda t: place(t, k))[0]}") for k in names]
    found = lambda t: next(((place(t + s, k), k, s) for k in ("white", "nosal") for s in (0, -5, 5) if place(t + s, k) is not None), (None, "", 0)); say, m, d = rules(lambda t: found(t)[0])
    print("The plan takes a mark of White and others within 8 s of the moment. published.py wanted eight pixels of it. With the mark that stands in the row 5 s before or after:"); print("  moments that change: " + ", ".join(f"{t} s ({found(t)[1]}, {found(t)[2]:+d} s)" for t in moments if place(t, "white") is None and found(t)[1] == "white")); print("  " + say); print("  " + ", ".join(f"{how} {v:.0f} m" for how, v in m.items()))
    for t in (895, 1195): print(f"  {t} s, echoes as ears: {next(np.hypot(*(p - found(t)[0])) for s, p in ways['echoes as ears'] if s == t):.0f} m")
    print("Marks of each team that we could read, every 5 s of the 25 minutes, and at the 44 moments: " + ", ".join(f"{k} {sum(place(t, k) is not None for t in at)} and {sum(place(t, k) is not None for t in moments)}" for k in names))


# ---------------------------------------------------------------- the second that H lost

def filled(day="test"):
    """The test with the lost sound of H put back: what comes after a cut comes later by what was lost."""
    T, X, L = LOAD(day); late = count.MICROPHONES["H"][1]; move = lambda t: np.asarray(t, float) + sum(np.where(np.asarray(t, float) + late > a, b, 0.) for a, b in CUTS)
    T[1] = move(T[1]); L[1] = [dict(q, mid=float(move(q["mid"])), at=move(q["at"])) for q in L[1]]; return T, X, L


LOAD = count.load


def cuts():
    T, X, L = LOAD("test"); late = count.MICROPHONES["H"][1]; w = ears.Water(); F = ears.whales(T, X, L, w, many=1)[0]["way"]; v = ears.ways(ears.at(F, np.array([1390.])), X, w)[0]
    clicks = np.unique(np.concatenate([q["at"] for q in L[0]])); clicks = clicks[(clicks + late > 1383) & (clicks + late < 1432)]; clicks = clicks[np.r_[True, np.diff(clicks) > .05]]; h = T[1]
    print("Every click of G around the place, and the arrivals at H less the time that the whale's place at 1,390 s gives, ms (12 or less from 0, −615 or −1,000 are marked)")
    for t in clicks:
        e = t + v[1] - v[0]; d = 1e3 * (h[(h > e - 1.2) & (h < e + .2)] - e); mark = lambda x: next((s for c, s in ((0, "="), (-615, "a"), (-1000, "b")) if abs(x - c) <= 12), ""); print(f"  {t + late:.2f} s at G, due at H at {e + late:.2f} s of its file:", " ".join(f"{x:+.0f}{mark(x)}" for x in d))
    k = [i for i in range(3)]; tell = lambda A: "; ".join(f"score {q['score']:.0f}, {q['way']['knots'][0]:.0f} to {q['way']['knots'][-1]:.0f} s, {len(q['lines'])} lines" for q in A)
    print("ways as recorded:", tell(ears.whales(T, X, L, w))); T, X, L = filled(); W = ears.whales(T, X, L, w); print("ways with the second put back:", tell(W)); print("\nThe count once more, with the second put back (rules and moments as in the plan):")
    count.load = filled; count.write = lambda path, rows: write(HERE / "places_filled.csv", rows); count.run("test"); left_over("test, second put back", "GHI", T, X, L, [q["way"] for q in W[:1]], [made(q) for q in W[:1]])


def wide():
    """The hump of an echo lasts longer than the 4 ms on both sides that the plan takes out. Does the usual way come nearer if all peaks from 10 ms before to 25 ms after the place of an echo go, but for clicks that belong to a line themselves?"""
    T, X, L = filled(); a, b, _ = count.DAYS["test"]; moments = np.arange(a + 15., b - 14, 20.); way, _ = count.judge(moments); D = []
    for t, l in zip(T, L):
        bad = np.zeros(len(t), bool); own = np.unique(np.concatenate([q["at"] for q in l])); i = np.clip(np.searchsorted(own, t), 1, len(own) - 1)
        for q in l:
            for e in q["at"] + (q["ms"] + q["way"] * (q["at"] - q["mid"])) / 1e3: bad[np.searchsorted(t, e - .010):np.searchsorted(t, e + .025)] = True
        D.append(t[~bad | (np.minimum(np.abs(own[i] - t), np.abs(own[i - 1] - t)) < .003)])
    print("The test with the second put back, the usual way with the echoes taken out:")
    for lab, S in (("4 ms on both sides, as in the plan", count.clean(T, L)), ("from 10 ms before to 25 ms after", D)):
        for how, depth in (("depth searched", None), ("depth told", count.TOLD)):
            R = ears.straight([t - a for t in S], X, b - a, depth); R[:, 0] += a; d = np.hypot(*(count.by_window(R, moments)[:, :2] - way).T); d = d[np.isfinite(d)]; print(f"  {lab}, {how}: {sum(map(len, S))} of {sum(map(len, T))} peaks left, {np.median(d):.0f} m off, {len(d)} of {len(moments)} moments")


# ---------------------------------------------------------------- four whales

def in_time(t, v, wide=.12):
    """How many of 100 times v have an arrival in t within 5 ms, at the best common shift of up to 120 ms: that shift in ms, and how many."""
    lo, hi = np.searchsorted(t, v - wide), np.searchsorted(t, v + wide); d = np.concatenate([t[i:j] - c for i, j, c in zip(lo, hi, v)]) * 1e3; own = np.repeat(np.arange(len(v)), hi - lo)
    x = np.arange(-1e3 * wide + 10, 1e3 * wide - 9, 2); h = [len(set(own[np.abs(d - y) <= 5])) for y in x]; i = int(np.argmax(h)); return float(np.median(d[np.abs(d - x[i]) <= 5])), 100 * h[i] / len(v)


def third():
    a, b, use = count.DAYS["test"]; T, X, L = count.load("test"); water = ears.Water(); way, _ = count.judge(np.arange(a + 15., b - 14, 20.))
    print("Two microphones and their echoes place the whale, the side is told. Then the third one, which had no part in it, is asked at the times that the place gives, each time at the best common shift of up to 120 ms.\nFor chance its clock is shifted by 1 to 13 whole seconds to both sides.")
    for two in ("GH", "GI", "HI"):
        k = [use.index(m) for m in two]; m = next(i for i, u in enumerate(use) if u in "GHI" and i not in k); F = ears.whales([T[i] for i in k], X[k], [L[i] for i in k], water, many=1, side=count.side(X[k], way))[0]["way"]; W = ears.at(F, F["made"]); click, echo = (ears.slope(W, X, e, water)[0] for e in (m, m + len(X)))
        for what, late in (("clicks", click), ("echoes", echo)):
            v = F["made"] + late; at, n = in_time(T[m], v); c = [in_time(T[m], v + s)[1] for s in (*range(-13, 0), *range(1, 14))]; print(f"  {two} place, {use[m]} is asked for {len(v)} {what}: {n:.0f} of 100 come, {at:+.0f} ms beside the time. With a shifted clock {np.median(c):.0f} in the middle, {max(c):.0f} at most")
        print(f"     (the echo is due {1e3 * (echo - click).min():.0f} to {1e3 * (echo - click).max():.0f} ms after the click)")
    print("test.txt gives other numbers for the echoes at H and I, -211 and -360 ms. count.py looks 400 ms to both sides, and there the click itself lies inside, which is heard more often")


def made(q, gap=.008):
    """When the whale clicked: the clicks of its lines moved back to it, joined when within 8 ms."""
    t = np.sort(q["way"]["made"]); return np.array([np.median(g) for g in np.split(t, np.flatnonzero(np.diff(t) > gap) + 1)])


def depths(F, q, x, w):
    """How deep our way is at the time of this line of echoes, and how deep the whale would be, at the same place on the map, if the line were its surface echo. Both in m."""
    p = ears.at(F, np.array([np.clip(q["mid"], *F["knots"][[0, -1]])]))[0]; z = np.arange(100., 1600.); V = ears.ways(np.c_[np.full(len(z), p[0]), np.full(len(z), p[1]), z], x[None], w); return round(float(p[2])), int(z[np.abs(1e3 * (V[:, 1] - V[:, 0]) - q["ms"]).argmin()])


def left_over(name, mics, T, X, L, W, M):
    """Lines of echoes that are not the surface echo of a whale at its place, and what they are: whose clicks they hold, and what comes at their delay."""
    w = ears.Water(); n = len(X); rows, total = [], 0
    for m in range(n):
        due = []
        for j, (F, u) in enumerate(zip(W, M)):
            V = ears.ways(ears.at(F, u), X, w); due += [(t, j + 1, e, i) for e in (0, 1) for i, t in enumerate(u + V[:, m + e * n])]
        due.sort(); at = np.array([d[0] for d in due]); near = lambda t, a, b: min(((abs(at[i] - t), due[i]) for i in range(max(0, np.searchsorted(at, t - b)), min(len(at), np.searchsorted(at, t - a)))), default=(0, None))[1]
        for q in L[m]:
            total += 1; own = [(1e3 * (v[m + n] - v[m]), j + 1) for j, F in enumerate(W) if F["knots"][0] - 30 <= q["mid"] <= F["knots"][-1] + 30 for v in ears.ways(ears.at(F, np.array([np.clip(q["mid"], *F["knots"][[0, -1]])])), X, w)]
            if any(abs(d - q["ms"]) <= ears.SAME for d, _ in own): continue
            who, what = {}, {}
            for t in q["at"]:
                a, b = near(t, -.012, .012), near(t + (q["ms"] + q["way"] * (t - q["mid"])) / 1e3, -.012, .040); say = lambda d: "nothing known" if d is None else f"whale {d[1]} {'echo' if d[2] else 'straight'}"; who[say(a)] = who.get(say(a), 0) + 1
                s = "nothing known" if b is None else ("the same click's echo" if a and a[1:] == (b[1], 0, b[3]) and b[2] else "the whale's next click" if a and a[1] == b[1] and b[3] > a[3] else "a click of another whale" if a and a[1] != b[1] else say(b)); what[s] = what.get(s, 0) + 1
            top = lambda d: "; ".join(f"{k} {v}" for k, v in sorted(d.items(), key=lambda z: (-z[1], z[0]))[:3]); beside = min(((abs(q["ms"] - d), d, j) for d, j in own), default=None); deep = depths(W[beside[2] - 1], q, X[m], w) if beside and beside[0] <= 70 else ("", ""); most = min(what.items(), key=lambda z: (-z[1], z[0]))[0]; rows.append(dict(sound=name, microphone=mics[m], middle=round(q["mid"]), echo=round(q["ms"]), clicks=len(q["at"]), nearest_whale=beside[2] if beside else "", its_echo=round(beside[1]) if beside else "", our_depth=deep[0], depth_by_this_echo=deep[1], clicks_are=top(who), at_the_delay=top(what), reason="an echo read beside its top" if beside and beside[0] <= 40 else most if most.startswith(("a click", "the whale")) else "unknown"))
    print(f"\n{name}: {total} lines of echoes, {total - len(rows)} are the surface echo of a whale at its place, {len(rows)} are not" + (": " + ", ".join(f"{sum(r['reason'] == k for r in rows)} {k}" for k in sorted({r["reason"] for r in rows})) if rows else "")); return rows


def pauses(u): return ", ".join(f"{a:.1f} to {b:.1f} s" for a, b in zip(u, u[1:]) if b - a >= 80) or "never"


def several():
    T, X, L = load(); w = ears.Water(); W = ears.whales(T, X, L, w, stop=40.); names = "".join(SEVERAL); print(f"25 March 2002, microphones {', '.join(SEVERAL)}: {len(W)} whales, looked for down to a score of 40 (the plan stops at {ears.STOP:.0f})"); V = []
    for i, q in enumerate(W):
        F = q["way"]; a, b = F["knots"][[0, -1]]; t = np.arange(a, b + 1, 5.); P = ears.at(F, t); v = np.polyfit(t, P[:, :2], 1)[0]; V.append(v)
        print(f"  whale {i + 1}: score {q['score']:.0f}, {a:.0f} to {b:.0f} s, {len(q['lines'])} lines ({', '.join(f'{m} {int((q['lines'][:, 5] == k).sum())}' for k, m in enumerate(names))}), {len(made(q))} clicks, {len(F['miss'])} arrivals within 4 ms, middle miss {1e3 * np.median(np.abs(F['miss'])):.1f} ms, depth {np.quantile(P[:, 2], .1):.0f} to {np.quantile(P[:, 2], .9):.0f} m, {np.hypot(*v):.2f} m/s on the straight line, course {np.degrees(np.arctan2(v[1], v[0])) % 360:.0f} degrees from the east axis, 80 s or more from the middle of one line to the next: {pauses(np.sort(q['lines'][:, 0]))}")
    write(HERE / "ways.csv", [dict(whale=i + 1, s=round(float(s), 1), east=round(float(p[0]), 1), north=round(float(p[1]), 1), depth=round(float(p[2]), 1)) for i, q in enumerate(W) for s, p in zip(q["way"]["knots"], q["way"]["places"])])
    for i, j in itertools.combinations(range(len(W)), 2):
        a, b = max(W[i]["way"]["knots"][0], W[j]["way"]["knots"][0]), min(W[i]["way"]["knots"][-1], W[j]["way"]["knots"][-1]); t = np.arange(a, b, 5.); d = np.hypot(*(ears.at(W[i]["way"], t) - ears.at(W[j]["way"], t))[:, :2].T); print(f"  whales {i + 1} and {j + 1}: {d.min():.0f} to {d.max():.0f} m apart")
    c = np.array([np.arctan2(v[1], v[0]) for v in V]); alike = lambda a: np.mean([np.cos(a[..., i] - a[..., j]) for i, j in itertools.combinations(range(a.shape[-1]), 2)], 0); rng = np.random.default_rng(0)
    for lab, k in (("the three heard for ten minutes or more", [i for i, q in enumerate(W) if np.ptp(q["way"]["knots"]) >= 600]), ("all", range(len(W)))): k = list(k); s = float(alike(c[k])); print(f"  shared course as in T-1254, {lab}: mean cosine {s:+.3f}, random courses reach it with p = {np.mean(alike(rng.uniform(0, 2 * np.pi, (400000, len(k)))) >= s - 1e-12):.4f}")
    kind = [sum((q["kind"][m] > 0).astype(int) for q in W) for m in range(len(X))]; print("  peaks that meet two or more other ears of a whale: " + ", ".join(f"{m} {int((k > 0).sum())} of {len(k)}" for m, k in zip(names, kind)))
    rows = left_over("25 March", names, T, X, L, [q["way"] for q in W], [made(q) for q in W]); D, x, l = filled(); one = ears.whales(D, x, l, w, many=1); rows += left_over("the test, second put back", "GHI", D, x, l, [q["way"] for q in one], [made(q) for q in one]); write(HERE / "left.csv", rows)
    for r in rows: print("   ", " | ".join(str(v) for v in r.values()))


def compare(F, W, step=5.):
    """The nearest of our ways: m apart, number, depth less ours, s in common. Rows of s, east, north, depth."""
    out = []
    for j, q in enumerate(W):
        ok = (F[:, 0] >= q["knots"][0] - EDGE) & (F[:, 0] <= q["knots"][-1] + EDGE)
        if ok.sum() >= 2: P = ears.at(q, F[ok, 0]); d = np.hypot(*(F[ok, 1:3] - P[:, :2]).T); out.append((float(np.median(d)), j + 1, float(np.median(F[ok, 3] - P[:, 2])), int(ok.sum()), float(np.quantile(d, .9))))
    return sorted(out)


def _fewer(job):
    k, how = job; T, X, L = load(); W = saved(); out = []
    if how == "ears": found = [[q["way"] for q in ears.whales([T[i] for i in k], X[list(k)], [L[i] for i in k])]]
    else:
        D = T if how == "full" else count.clean(T, L); share = len(k) * (len(k) - 1) / 20
        found = [[dict(knots=np.r_[r[0, 0] - 10, r[:, 0], r[-1, 0] + 10], places=r[[0, *range(len(r)), -1], 1:4]) for r in R] for R in tracks([D[i] if i in k else np.array([]) for i in range(5)], [16. * share, 16.] if share < 1 else [16.])]
    for R in found:
        o = []; wrong = 0
        for F in W:
            t = np.arange(F["knots"][0], F["knots"][-1] + 1, 5.); P = ears.at(F, t); d = np.full(len(t), np.inf)
            for q in R: on = (t >= q["knots"][0]) & (t <= q["knots"][-1]); d[on] = np.minimum(d[on], np.hypot(*(ears.at(q, t[on]) - P[on])[:, :2].T))
            o.append(100 * np.mean(d <= 100))
        for q in R: t = np.arange(q["knots"][0], q["knots"][-1] + 1, 5.); P = ears.at(q, t); wrong += 5 * int((np.min([np.where((t >= F["knots"][0] - EDGE) & (t <= F["knots"][-1] + EDGE), np.hypot(*(ears.at(F, t) - P)[:, :2].T), np.inf) for F in W], 0) >= FAR).sum())
        out.append((len(R), o, wrong / 60, sum(np.ptp(q["knots"]) for q in R) / 60))
    return "".join("".join(SEVERAL)[i] for i in k), out


def fewer(how):
    """For every set of four and of three microphones: for how much of its time is each whale placed within 100 m of its way, and what is found that is no whale? The tracker of T-1254 asks a place for 16 points or more, a sum over ten pairs of microphones. With fewer pairs we ask for as much from each pair, and once more for 16."""
    print(f"25 March with fewer microphones, {dict(ears='echoes as ears', full='the tracker of T-1254 with the full sound', clean='the tracker of T-1254 with the echoes taken out')[how]}. Of 100 moments of a whale (every 5 s), how many have a place within 100 m of the way that all five microphones give; minutes of ways that are 300 m or more from every whale")
    sets = [*([] if how == "ears" else [tuple(range(5))]), *itertools.combinations(range(5), 4), *itertools.combinations(range(5), 3)]; total = {}
    with multiprocessing.Pool(3) as pool:
        for name, out in pool.imap(_fewer, [(k, how) for k in sets]):
            for lab, (n, o, wrong, minutes) in zip(("",) if len(out) == 1 else ("as much from each pair", "16 points"), out): print(f"  {name}{', ' + lab if lab else ''}: {n} ways | " + ", ".join(f"whale {j + 1} {v:.0f}" for j, v in enumerate(o)) + f" | {wrong:.1f} of {minutes:.0f} minutes", flush=True); a = total.setdefault((len(name), lab), [[], 0., 0.]); a[0] += o; a[1] += wrong; a[2] += minutes
    for (k, lab), (o, wrong, minutes) in sorted(total.items(), reverse=True): print(f"  all sets of {k}{', ' + lab if lab else ''}: {np.mean(o):.0f} of 100 moments of a whale placed, {100 * wrong / max(minutes, 1e-9):.0f} of 100 minutes of ways are no whale")


# ---------------------------------------------------------------- others' tracks

def mixtures(R, W, X, use, water, theirs):
    """Which mixture of straight clicks and surface echoes of one of our whales reaches the microphones with the same differences of time as a sound at the places R would? Worst microphone, middle over the moments, ms."""
    A = ears.ways(R[:, 1:4], X, theirs); out = []; n = len(X)
    for j, F in enumerate(W):
        ok = (R[:, 0] >= F["knots"][0]) & (R[:, 0] <= F["knots"][-1])
        if ok.sum() < .6 * len(R): continue
        E = ears.ways(ears.at(F, R[ok, 0]), X, water)
        for c in itertools.product((0, 1), repeat=len(use)): d = np.stack([A[ok][:, m] - E[:, m + e * n] for m, e in zip(use, c)], 1); d -= np.median(d, 1, keepdims=True); out.append((1e3 * float(np.median(np.abs(d).max(1))), j + 1, "".join("SE"[e] for e in c), int(ok.sum())))
    return sorted(out)


def tracks(times, floors=(16.,)):
    """main() of ../adeon/bahamas.py for times that are given, once for each least sum of points that a place may have: rows of s, east, north, depth."""
    s = importlib.util.spec_from_file_location("theirs", HERE.parent / "adeon" / "bahamas.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); points, delay = t.grid(); rng = np.random.default_rng(0); slid = [t.peaks([np.sort((a + b) % 1200) for a, b in zip(times, rng.uniform(30, 1100, 5))], points, delay) for _ in range(4)]; true = t.peaks(times, points, delay); out = []
    for floor in floors:
        chance = max(v for q in slid for v, _ in t.chains(q, 3, floor)); found = t.chains(true, 8, floor); parts = [r for r in (t.segment(times, p) for v, p in found if v >= 2 * max(chance, 1.)) if len(r)]; out.append([np.c_[r[:, :3], -r[:, 3]] for r in t.join(parts)] if parts else [])
    return out


def tracker():
    T, X, L = load(); W = saved(); names = "".join(SEVERAL); rows = []
    for lab, t in (("full sound", T), ("echoes taken out", count.clean(T, L))):
        print(f"The tracker of T-1254, {lab}, {sum(map(len, t))} of {sum(map(len, T))} peaks")
        for i, r in enumerate(tracks(t)[0]):
            d, j, z, n, _ = compare(r, W)[0]; rows += [dict(sound=lab, track=i + 1, s=round(float(v[0])), east=round(float(v[1])), north=round(float(v[2])), depth=round(float(v[3])), whale=j if d < FAR else "none") for v in r]; text = f"  track {i + 1}, {len(r)} places, {r[0, 0]:.0f} to {r[-1, 0]:.0f} s: "
            if d < FAR:
                F = W[j - 1]; P = ears.at(F, np.clip(r[:, 0], *F["knots"][[0, -1]])); beside = np.hypot(*(r[:, 1:3] - P[:, :2]).T); g = 1e3 * (ears.ways(r[:, 1:4], X, ears.Water(1495., 1495.)) - ears.ways(P, X, ears.Water()))[:, :5]; g -= np.median(g, 1, keepdims=True); print(text + f"whale {j}, {d:.0f} m from our way, its depth {z:+.0f} m against ours")
                for q, b, e in zip(r, beside, g):
                    if b > 100: print(f"      the place at {q[0]:.0f} s lies {b:.0f} m beside it. It does not fit the whale's straight clicks at " + ", ".join(f"{m} by {abs(v):.0f} ms" for m, v in zip(names, e) if abs(v) >= 50))
                continue
            best = min((mixtures(r, W, X, use, ears.Water(), ears.Water(1495., 1495.))[0], use) for use in itertools.combinations(range(5), 3)); (ms, k, how, _), use = best; F = W[k - 1]; ok = (r[:, 0] >= F["knots"][0]) & (r[:, 0] <= F["knots"][-1]); g = ears.ways(r[ok, 1:4], X, ears.Water(1495., 1495.))[:, :5] - ears.ways(ears.at(F, r[ok, 0]), X, ears.Water())[:, :5]; g -= g[:, list(use)].mean(1, keepdims=True); rest = [m for m in range(5) if m not in use]
            print(text + f"no whale, {d:.0f} m from the next. Straight clicks (S) and echoes (E) of whale {k} at {names[use[0]]}, {names[use[1]]} and {names[use[2]]} ({how}) give it to {ms:.0f} ms, but at {' and '.join(names[m] for m in rest)} they are {' and '.join(f'{1e3 * abs(np.median(g[:, m])):,.0f}' for m in rest)} ms away from it")
    write(HERE / "tracker.csv", rows)


def solve(tau, X, v, start):
    """The place from which a sound with one speed v reaches the microphones with the differences tau."""
    from scipy.optimize import least_squares
    out = []
    for t in tau: best = min((least_squares(lambda p: 1e3 * (np.sqrt(((p[:3] - X) ** 2).sum(1)) / v - t - p[3]), np.r_[start, z, 0.], x_scale=[100, 100, 100, .1]) for z in (100., 400., 900.)), key=lambda s: s.cost); out.append([*best.x[:3], np.sqrt(2 * best.cost)])
    return np.array(out)


def mixture():
    """Whale 1's echo at A with its straight clicks at B, C and F, placed as if all four were straight clicks. Does E, which has no part in this place, hear a whale there?"""
    T, X, L = load(); w = ears.Water(); names = "".join(SEVERAL); n = len(X); use = [names.index(m) for m in THEIRS]; F = saved()[0]; E = ears.ways(ears.at(F, GHOST), X, w); G = solve(E[:, [n + use[0], *use[1:]]], X[use], 1500., ears.at(F, GHOST)[:, :2].mean(0))
    v = np.hypot(*np.diff(G[:, :2], axis=0).T) / np.diff(GHOST); write(HERE / "mixture.csv", [dict(s=round(float(t)), east=round(float(g[0])), north=round(float(g[1])), depth=round(float(g[2]))) for t, g in zip(GHOST, G)])
    print(f"Whale 1's echo at A with its straight clicks at B, C and F, placed with 1,500 m/s, {GHOST[0]:.0f} to {GHOST[-1]:.0f} s: a way with {np.median(v):.2f} m/s in the middle, {v.max():.1f} at most, {np.quantile(G[:, 2], .1):.0f} to {np.quantile(G[:, 2], .9):.0f} m deep, {np.median(np.hypot(*(G[:, :2] - ears.at(F, GHOST)[:, :2]).T)):.0f} m beside whale 1. The four times fit to {np.median(G[:, 3]):.2f} ms")
    u = made(ears.whales(T, X, L, w, many=1)[0]); u = u[(u > GHOST[0]) & (u < GHOST[-1])]; one = ears.ways(ears.at(F, u), X, w); there = ears.ways(np.stack([np.interp(u, GHOST, G[:, c]) for c in range(3)], 1), X, FLAT); at = u + (one[:, use[1:]] - there[:, use[1:]]).mean(1); m = names.index("E")
    def near(m, t, h=.012): i = np.clip(np.searchsorted(T[m], t), 1, len(T[m]) - 1); return np.minimum(np.abs(T[m][i] - t), np.abs(T[m][i - 1] - t)) < h
    due = at + there[:, m]; itself = u + one[:, m]; heard = lambda t: 100 * np.mean(near(m, t)); own = lambda t: 100 * np.mean([np.abs(itself - v).min() < .012 for v in t]); beside = [(z, heard(due + z), own(due + z)) for z in (-.31, -.23, -.17, .17, .23, .31, .43, .53)]
    print(f"  E should hear each of its {len(u)} clicks, too, {1e3 * np.median(due - itself):+.0f} ms after whale 1. Within 12 ms of that time it hears something in {heard(due):.0f} of 100 cases. The straight clicks of whale 1 it hears in {heard(itself):.0f}")
    print("  The same some time beside it, in brackets how many of 100 such times fall on a straight click of whale 1 itself: " + ", ".join(f"{1e3 * z:+.0f} ms {a:.0f} ({b:.0f})" for z, a, b in beside) + f". Without the times that do: {np.mean([a for _, a, b in beside if b < 5]):.0f} of 100")
    # A whale there that clicks on its own: B hears clicks that are not those of whale 1, and A, C and F hear the same ones at the differences of time of that place
    W = ears.whales(T, X, L, w, stop=40.); S = saved(); b = names.index("B"); rest = [names.index(k) for k in THEIRS if k != "B"]; place = lambda t: np.stack([np.interp(t, GHOST, G[:, c]) for c in range(3)], 1); print("  Clicks at B in this time that A, C and F hear, too, two of the three or more within 12 ms of the time that a place asks for; in brackets by chance, mean and most of 300 tries with each of the three moved by .05 to .6 s")
    def mine(j, t): v = np.sort((lambda q: q + ears.ways(ears.at(S[j], q), X, w)[:, b])(made(W[j]))); i = np.clip(np.searchsorted(v, t), 1, len(v) - 1); return np.minimum(np.abs(v[i] - t), np.abs(v[i - 1] - t)) < .012
    for lab, way, water, keep in (("at the place of the mixture, clicks of whale 1", place, FLAT, lambda t: mine(0, t)), ("at the place of the mixture, everything else that B hears", place, FLAT, lambda t: ~mine(0, t)), *((f"whale {j + 1} at its own place", lambda t, j=j: ears.at(S[j], t), w, lambda t, j=j: mine(j, t)) for j in range(3))):
        t = T[b]; e = t - .8
        for _ in range(6): e = t - ears.ways(way(e), X, water)[:, b]
        k = (e > GHOST[0]) & (e < GHOST[-1]); t, e = t[k], e[k]; k = keep(t); e = e[k]; D = ears.ways(way(e), X, water); two = lambda z, h: int((np.stack([near(q, e + D[:, q] + v, h) for q, v in zip(rest, z)], 1).sum(1) >= 2).sum()); out = []
        for h in (.012, .025): rng = np.random.default_rng(1); c = [two(rng.uniform(.05, .6, 3) * rng.choice([-1, 1], 3), h) for _ in range(300)]; out.append(f"{two([0, 0, 0], h)} ({np.mean(c):.0f}, {max(c)})")
        print(f"    {lab}: of {len(e)} clicks {out[0]}, within 25 ms {out[1]}")


def motion():
    """Do the mended numbers make the steps of the whale better, too, and how far may the published way be shifted? Asked by @abarsegov on #3786."""
    P = {}
    for r in table(HERE / "places_test.csv"):
        if r["microphones"] == "GHI": P.setdefault(r["how"], {})[float(r["s"])] = np.array([float(r[k]) for k in ("east", "north", "published_east", "published_north")])
    a, b = P["echoes as ears"], P["echoes as ears, mended numbers"]; two = [t for t in a if t in b and t + 60 in a and t + 60 in b]; miss = lambda W: np.array([np.hypot(*((W[t + 60] - W[t])[:2] - (W[t + 60] - W[t])[2:])) for t in two]); x, y = miss(a), miss(b)
    print(f"The test, {len(two)} steps of 60 s, {np.median([np.hypot(*(a[t + 60] - a[t])[2:]) for t in two]):.0f} m in the middle on the published way: echoes as ears miss a step by {np.median(x):.1f} m, with mended numbers by {np.median(y):.1f} m, better in {(y < x).sum()} of {len(two)}")
    off = lambda W, d=(0, 0): np.median([np.hypot(*(v[:2] - v[2:] - d)) for v in W.values()]); ring = [(r, r * np.array([np.cos(g), np.sin(g)])) for r in np.arange(0, 60, .25) for g in np.radians(np.arange(360))]; first = lambda f: next(r for r, d in ring if f(d))
    print(f"If the published way as a whole lies aside, the mended numbers lose rule 3 from {first(lambda d: off(b, d) > 2 / 3 * off(a, d)):.0f} m on in the worst direction, and are no better at all from {first(lambda d: off(b, d) >= off(a, d)):.0f} m on")


def tables(folder):
    T, X, L = load(); W = saved(); names = "".join(SEVERAL); use = [names.index(m) for m in THEIRS]; w = ears.Water(); R, rows = {}, []; same = []
    for k in TABLES:
        p = pathlib.Path(folder) / f"position_baleine_{k}.txt"; same.append(hashlib.sha256(p.read_bytes()).hexdigest() == TABLES[k]); d = np.atleast_2d(np.loadtxt(p)); keep = d[:, 0] % 10 == 0; keep[[0, -1]] = True; R[k] = np.c_[d[keep, :3], np.abs(d[keep, 3])]
    print("The tables of Glotin and others, every tenth second, first and last one: " + ("the files with the known SHA-256" if all(same) else "rows noted to the metre from the files with the known SHA-256, read in a browser")); G = np.array([[float(r[k]) for k in ("s", "east", "north", "depth")] for r in table(HERE / "mixture.csv")]); G = dict(knots=G[:, 0], places=G[:, 1:])
    for k, r in R.items():
        d, j, z, n, far = compare(r, W)[0]; m = mixtures(r, W, X, use, w, FLAT); print(f"  table {k}, {r[0, 0]:.0f} to {r[-1, 0]:.0f} s, {len(r)} moments: nearest is our whale {j}, {d:.0f} m apart in the middle of {n} moments (90 of 100 within {far:.0f}), its depth {z:+.0f} m against ours"); print("      its differences of time at A, B, C and F: " + ", ".join(f"{a:.0f} ms from whale {b} {c}" for a, b, c, _ in m[:3]))
        if d >= 100: d, _, z, n, far = compare(r, [G])[0]; print(f"      the mixture lies {d:.0f} m from it (90 of 100 within {far:.0f}), and the depth of the table is {z:+.0f} m against that of the mixture"); j = "mixture"
        F = G if j == "mixture" else W[j - 1]; ok = (r[:, 0] >= F["knots"][0] - EDGE) & (r[:, 0] <= F["knots"][-1] + EDGE); P = ears.at(F, r[ok, 0]); rows += [dict(table=k, beside=j, s=round(float(t)), apart=round(float(np.hypot(*(p[:2] - q[1:3])))), deeper=round(float(p[2] - q[3]))) for t, p, q in zip(r[ok, 0], P, r[ok])]
    write(HERE / "beside.csv", rows)


if __name__ == "__main__":
    a = sys.argv[1:]; dict(hear=hear, teams=teams, cuts=cuts, wide=wide, third=third, several=several, fewer=fewer, tracker=tracker, mixture=mixture, motion=motion, tables=tables)[a[0]](*a[1:])

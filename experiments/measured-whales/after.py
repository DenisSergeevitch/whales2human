#!/usr/bin/env python3
"""Written after the count. Where are the whales that the judge does not know, and why are some distances wrong?

    python3 after.py pulses FOLDER PRACTICE_FOLDER    needs the sound; writes pulses.csv: for every whale of the ear the best candidate for a pulse from inside its head, how strong it is after the click
                                                      and after the surface echo, and what the distance would be if the second had to be 1.5 or 3.2
    python3 after.py > after.txt          reads the tables of count.py and pulses.csv; writes after.csv

**A second judge.** T-1254 looks for whales in all arrivals together. Here we know which clicks are of one whale, because the ear has sorted them. So we ask: from which straight way, at 2.5 m/s at most,
do just these clicks come to the other four microphones in time? The ear's distance and depth are not used.
For each minute line and each other microphone we count the differences between arrival times (10 ms steps, in units of their scatter, 12 at most) and add them up along the way. The best way over a grid of 100 m,
four depths and 49 speeds is then fitted without a grid. The same with the clicks moved by 8 to 40 s, ten times, says how good a way gets by chance. We also show the best way that runs 1 km or more beside the first.
**The same whale?** Two whales of the ear are one if their ways, drawn on to the time between them, meet within 400 m. A whale that meets no other one is tried again with its second way.
"""
import csv, pathlib, sys
import numpy as np
from scipy.optimize import minimize
import count as c

HERE = pathlib.Path(__file__).resolve().parent; V = c.SOUND; LAG, BIN = 6., .01
AXES = np.arange(8000, 21001, 100.), np.arange(-1000, 12501, 100.), np.array([300., 600., 900., 1200.]); GRID = np.stack(np.meshgrid(*AXES, indexing="ij"), -1)
SPEEDS = [(a, b) for a in np.arange(-2, 2.01, .5) for b in np.arange(-2, 2.01, .5) if a * a + b * b <= 6.3]
J = c.Judge(HERE, c.TEST); MICS = list(c.TEST); X = np.array([J.X[m] for m in MICS]); A = [J.A[m] for m in MICS]; LATE = np.linalg.norm(GRID[..., None, :] - X, axis=-1) / V


def differences(q, a): i, j = np.searchsorted(a, [q.min() - LAG - 1, q.max() + LAG + 1]); d = (a[i:j][None] - q[:, None]).ravel(); return d[np.abs(d) < LAG]


def field(i, d):
    """agreement at every point of the grid: d holds the differences to each other microphone"""
    s = np.zeros(GRID.shape[:3])
    for j in d: h = np.convolve(np.histogram(d[j], np.arange(-LAG, LAG + BIN / 2, BIN))[0].astype(float), [.5, 1, 1, .5], "same"); h = np.clip((h - h.mean()) / (h.std() + 1e-9), -1, 12); k = ((LATE[..., j] - LATE[..., i] + LAG) / BIN).astype(int); s += np.where((k >= 0) & (k < len(h)), h[np.clip(k, 0, len(h) - 1)], -1.)
    return s


def best(fields, s, away=None):
    """the straight way with most agreement: its sum, place at the mean time, speed; with away: only places 1 km or more from there"""
    top = (-9e9,); far = 0. if away is None else np.where(np.hypot(GRID[..., 0] - away[0], GRID[..., 1] - away[1]) < 1000, -1e9, 0.)
    for a, b in SPEEDS:
        S = np.zeros(GRID.shape[:3]) + far
        for f, t in zip(fields, s): u, v = (int(round(w * (t - s.mean()) / 100)) for w in (a, b)); g = np.full_like(f, -4.); n, m = f.shape[:2]; g[max(0, -u):min(n, n - u), max(0, -v):min(m, m - v)] = f[max(0, u):min(n, n + u), max(0, v):min(m, m + v)]; S += g
        k = int(S.argmax()); top = max(top, (float(S.ravel()[k]), tuple(GRID.reshape(-1, 3)[k]), (a, b)))
    return top


def fit(i, L, s, place, speed):
    """the way without a grid: x, y, depth at the mean time, speed along x, y and down (1.5 m/s at most)"""
    def cost(q, w):
        k = 0.
        for d, t in zip(L, s):
            r = np.linalg.norm(X - (q[:3] + q[3:] * (t - s.mean())), axis=1) / V
            for j in d: k += np.sqrt(1 + np.exp(-.5 * ((d[j] - (r[j] - r[i])) / w) ** 2).sum()) - 1
        return -k + max(0, 20 - q[2]) / 20 + max(0, q[2] - 1600) / 20 + 20 * max(0, abs(q[5]) - 1.5)
    top = None
    for z in sorted({place[2], 500., 900.}):
        q = np.array([*place[:2], z, *speed, 0.])
        for w in (.02, .008, .004): q = minimize(cost, q, args=(w,), method="Nelder-Mead", options=dict(initial_simplex=q + np.vstack([np.zeros(6), np.diag([60, 60, 150, .2, .2, .2])]), maxiter=600)).x
        k = cost(q, .004); top = (k, q) if top is None or k < top[0] else top
    return top[1]


ASKED = 1.5, 3.2           # strength that a pulse from inside the head would need after the surface echo, two tries of a mend


def pulses(test, practice):
    """the candidates of own_pulse() of ear.py with their two strengths, and what the distance would be if such a pulse had to be seen after the surface echo, too"""
    import scipy.io.wavfile as wav
    import ear
    text = pathlib.Path(ear.__file__).read_text(); rule = "s[v[0][k] < 2] = -9;"; assert rule in text; R = {}; L = []; number = lambda p: int(p.stem.split("_")[-1].split("-")[0])
    for ask in (-99., *ASKED):
        ns = dict(__name__="mended", SEEN=[], ASK=ask); exec(compile(text.replace(rule, "s[(v[0][k] < 2) | (v[1][k] < ASK)] = -9;").replace("i = int(np.argmax(s)); return", "i = int(np.argmax(s)); SEEN.append((DEL[k[i]], v[0][k[i]], v[1][k[i]], s[i])); return").replace("cache=True", "cache=False"), "ear.py", "exec"), ns)
        for day, folder, mics in (("test", test, c.TEST), ("practice", practice, c.PRACTICE)):
            for m, (name, late, *_, u) in mics.items():
                x = np.concatenate([wav.read(p)[1] for p in sorted(pathlib.Path(folder).glob(name + "_*.wav"), key=number)]).astype("f4"); x = x[:600 * ear.FS] if day == "practice" else x; ns["SEEN"].clear()
                for i, w in enumerate(ns["whales"](x, u)):
                    d, after, surface, both = ns["SEEN"][i]; far = round(float(np.median([q["distance"] for q in w["minutes"]])))
                    if ask < 0: R[day, m, i] = dict(day=day, microphone=m, whale=i, pulse=round(float(d), 2), after_click=round(float(after), 1), after_surface=round(float(surface), 1), taken=int(both >= ear.SURE), distance=far, score=round(w["score"], 2))
                    else: R[day, m, i].update({f"distance_{ask}": far, f"score_{ask}": round(w["score"], 2)})
                    if ask == ASKED[0]: L += [dict(day=day, microphone=m, whale=i, s=round(q["mid"] * 60 - late, 1), echo=round(q["ms"], 1), copy=round(q["copy"], 3), distance=round(q["distance"], 1), depth=round(q["depth"], 1)) for q in w["minutes"]]
    c.write(HERE / "pulses.csv", list(R.values())); c.write(HERE / "mended.csv", L)


def meet(a, b):
    """m between two ways at the middle of the time that they share, or of the gap between them; and that gap in s"""
    t = np.clip((max(a["start"], b["start"]) + min(a["end"], b["end"])) / 2, 0, 1200); at = lambda r: np.array([r["x"], r["y"]]) + np.array([r["_v"][0], r["_v"][1]]) * (t - r["_t"]); return float(np.linalg.norm(at(a) - at(b))), max(0., max(a["start"], b["start"]) - min(a["end"], b["end"]))


def judge():
    rng = np.random.default_rng(0); W, M, C, U = (c.table(HERE / f"{n}.csv") for n in ("every_whale", "minutes", "clicks", "pulses")); U = [u for u in U if u["day"] == "test"]; U = {(u["microphone"], u["whale"]): u for u in U}; R = []; print("agreement: how many arrivals at the other microphones fit, above what a wrong time gives. by chance: the best of ten runs with the clicks moved\n")
    for w in W:
        m, i = w["microphone"], w["whale"]; n = MICS.index(m); t = np.array([float(r["s"]) for r in C if (r["microphone"], r["whale"]) == (m, i)]); Q = [r for r in M if (r["microphone"], r["whale"]) == (m, i)]; u = U[m, i]
        near = lambda r: t[np.abs(t - float(r["s"])) <= 30]; Q = [r for r in Q if len(near(r)) >= 8]; q = [near(r) for r in Q]; s = np.array([float(r["s"]) for r in Q]); D = lambda o: [{j: differences(x + o, A[j]) for j in range(5) if j != n} for x in q]
        L = D(0.); F = [field(n, d) for d in L]; top = best(F, s); chance = max(best([field(n, d) for d in D(o)], s)[0] for o in rng.uniform(8, 40, 10) * rng.choice([-1, 1], 10)); p = fit(n, L, s, *top[1:]); far = lambda p: np.linalg.norm(p[:3] + p[3:] * (s - s.mean())[:, None] - X[n], axis=1); second = best(F, s, p[:2]); p2 = fit(n, L, s, *second[1:])
        ear = np.array([float(r["distance"]) for r in Q]); d, d2 = far(p), far(p2); mid = lambda v: float(np.median(v))
        R.append(dict(microphone=m, whale=i, lines=len(s), start=s[0], end=s[-1], agreement=round(top[0]), chance=round(chance), at=round(float(s.mean()), 1), x=round(p[0]), y=round(p[1]), depth=round(p[2]), speed=round(float(np.hypot(p[3], p[4])), 1), east=round(p[3], 3), north=round(p[4], 3), down=round(p[5], 3), distance=round(mid(d)), ear=round(mid(ear)), wrong=round(mid(ear / d - 1), 3), agreement_2=round(second[0]), x_2=round(p2[0]), y_2=round(p2[1]), depth_2=round(p2[2]), east_2=round(p2[3], 3), north_2=round(p2[4], 3), down_2=round(p2[5], 3), distance_2=round(mid(d2)),
                      wrong_2=round(mid(ear / d2 - 1), 3), counts=w["counts"], score=w["score"], pulse=u["pulse"], after_click=u["after_click"], after_surface=u["after_surface"], taken=u["taken"], **{f"mended_{a}": u[f"distance_{a}"] for a in ASKED}, **{f"mended_{a}_wrong": round(float(u[f"distance_{a}"]) / mid(d) - 1, 3) if u[f"distance_{a}"] != u["distance"] else round(mid(ear / d - 1), 3) for a in ASKED}, _v=p[3:5], _t=s.mean()))
        r = R[-1]; print(f"{m} {i}: {len(s):2d} lines, {s[0]:4.0f} to {s[-1]:4.0f} s | agreement {r['agreement']}, by chance up to {r['chance']} | x {r['x']}, y {r['y']}, {r['depth']} m deep, {r['speed']} m/s | distance {r['distance']} m, ear {r['ear']}: {100 * r['wrong']:+.0f} in 100" + (", counts" if w["counts"] == "1" else "") +
                         f" | second way: agreement {r['agreement_2']}, x {r['x_2']}, y {r['y_2']}, {r['distance_2']} m, ear {100 * r['wrong_2']:+.0f} | pulse {u['pulse']} ms, {u['after_click']} after the click, {u['after_surface']} after the surface echo{', taken' if u['taken'] == '1' else ''}" + "".join(f"; if asked for {a} there: {u[f'distance_{a}']} m, {100 * r[f'mended_{a}_wrong']:+.0f}" for a in ASKED if u[f"distance_{a}"] != u["distance"]), flush=True)
    group = list(range(len(R))); one = lambda a, b: (lambda d, gap: d <= 400 and gap <= 300)(*meet(a, b))
    for a in range(len(R)):
        for b in range(a):
            if one(R[a], R[b]): k, l = group[a], group[b]; group = [min(k, l) if g in (k, l) else g for g in group]
    for a, r in enumerate(R):
        r["way"] = 1
        if group.count(group[a]) == 1:
            other = dict(r, x=r["x_2"], y=r["y_2"], _v=(r["east_2"], r["north_2"])); k = [group[b] for b in range(len(R)) if b != a and one(other, R[b])]
            if k: group[a] = k[0]; r["way"] = 2; print(f"{r['microphone']} {r['whale']} meets no other whale on its best way, but on its second one. So we take that")
    names = {g: "PQRSTUVW"[i] for i, g in enumerate(dict.fromkeys(group))}
    for r, g in zip(R, group): r["same"] = names[g]
    print("\nThe same whale:"); [print(f"   {names[g]}:", ", ".join(f"{r['microphone']} {r['whale']} ({r['pulse']} ms, {100 * r['wrong' if r['way'] == 1 else 'wrong_2']:+.0f})" for r, h in zip(R, group) if h == g)) for g in names]
    share = {}; [share.setdefault((w["microphone"], w["likest"]), []).append((float(w["right"]), float(w["given"]))) for w in W if float(w["given"])]; every = [v for g in share.values() for v in g]; one = lambda g: sum(a for a, _ in g) / sum(b for _, b in g)
    print(f"\nRule 4 by clicks, as planned: {100 * one(every):.0f} in 100. With every pair of a whale and a microphone the same, whatever its number of clicks: {100 * np.mean([one(g) for g in share.values()]):.0f}. With every piece the same: {100 * np.mean([a / b for a, b in every]):.0f}")
    c.write(HERE / "after.csv", [{k: v for k, v in r.items() if k[0] != "_"} for r in R])


if __name__ == "__main__": pulses(*sys.argv[2:4]) if sys.argv[1:2] == ["pulses"] else judge()

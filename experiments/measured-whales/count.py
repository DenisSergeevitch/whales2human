#!/usr/bin/env python3
"""One microphone against all: does the ear know how far away each whale is, how deep, and which clicks are its own?

    python3 count.py hear FOLDER [practice]     reads the sound: whales.csv, minutes.csv, clicks.csv (one microphone alone), places.csv and arrivals.csv (the judge)
    python3 count.py [FOLDER_OF_TABLES]         the count and the four verdicts, from these tables alone

FOLDER holds the files 3M_ch4..6 and 3S_ch5..6 of 25 March 2002, for the practice 10M_ch2..3 and 10S_ch1, ch5 of 30 March 2002.
All times are s after 22:40:49 UTC on the clock of the second recorder. The first one is late by 1.4987 s (practice: 2.3395 s).
"""
import csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
TEST = dict(A=("3M_ch4", 1.4987, 18501.34, 9494.38, 1687.63), B=("3M_ch5", 1.4987, 10447.48, 4244.37, 1677.27), C=("3M_ch6", 1.4987, 14119.88, 3034.43, 1627.08), E=("3S_ch5", 0., 12557.48, 7471.71, 1670.99), F=("3S_ch6", 0., 17691.59, 1975.28, 1633.92))
PRACTICE = dict(G=("10M_ch2", 2.3395, 10658.04, 14953.63, 1530.55), H=("10M_ch3", 2.3395, 12788.99, 11897.12, 1556.14), I=("10S_ch1", 0., 14318.86, 16189.18, 1553.58), J=("10S_ch5", 0., 8672.59, 18064.35, 1361.93))
SOUND, NEAR, HOLD = 1495., .012, 45.            # m/s, the speed of T-1254; s: an arrival belongs to a click; s from a place of the judge
WRONG = np.r_[-.33:-.05:.025, .06:.34:.025]     # s: wrong times
SUPPORT, TWICE = .75, 2.                        # microphones above chance that a whale needs; times the next whale
GOOD, FEW, BOTH = 4., 4, 2                      # least score of the way of the ground's copy; least minutes of a whale; least minutes with a place of the judge
RIGHT, LIMIT, SHARE, LOW, PAIRS = .20, .30, .80, .70, 8       # rule 1; rule 4; least number of whales heard by one microphone
DEEP = 700.                                     # m: guess of the depth, that of the practice whale (660 to 757 m)


def table(path): return list(csv.DictReader(open(path)))


def write(path, rows):
    with open(path, "w", newline="") as f: o = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); o.writeheader(); o.writerows(rows)


def hear(folder, out, mics):
    import scipy.io.wavfile as wav
    import ear, place
    W, M, C, A, times = [], [], [], [], []; files = lambda c: sorted(pathlib.Path(folder).glob(c + "_*.wav"), key=lambda p: int(p.stem.split("_")[-1].split("-")[0]))
    for m, (c, late, *_, u) in mics.items():
        x = np.concatenate([wav.read(p)[1] for p in files(c)]).astype("f4"); x = x[:600 * ear.FS] if mics is PRACTICE else x; R = ear.whales(x, u); print(m, len(x) / ear.FS, "s,", len(R), "whales", flush=True)
        for i, w in enumerate(R):
            W.append(dict(microphone=m, whale=i, minutes=len(w["minutes"]), clicks=len(w["clicks"]), score=round(w["score"], 2), own_pulse="" if w["own"] is None else round(w["own"], 2), sure=round(w["sure"], 1)))
            M += [dict(microphone=m, whale=i, s=round(q["mid"] * 60 - late, 1), clicks=q["n"], pure=round(q["pure"], 2), echo=round(q["ms"], 1), drift=round(q["way"], 2), copy=round(q["copy"], 3), distance=round(q["distance"], 1), depth=round(q["depth"], 1)) for q in w["minutes"]]
            C += [dict(microphone=m, whale=i, s=f"{t - late:.4f}") for t in w["clicks"]]
        if mics is TEST: t = place.theirs.clicks(folder, c) - late
        else: t = place.clicks(x) - late
        times.append(t); A += [dict(microphone=m, s=f"{v:.3f}") for v in t]
    T = place.tracks(times, None if mics is TEST else np.array([(x, y, -z) for _, _, x, y, z in mics.values()])); P = [dict(whale=i, s=r[0], x=round(r[1], 1), y=round(r[2], 1), depth=round(-r[3], 1), odd_even=round(r[4], 1)) for i, w in enumerate(T) for r in w]
    for n, r in (("whales", W), ("minutes", M), ("clicks", C), ("arrivals", A), ("places", P)): write(out / f"{n}.csv", r)


class Judge:
    """The tracked whales, and at which microphones each click of them has to arrive."""
    def __init__(self, folder, mics):
        self.P = {}; [self.P.setdefault(int(r["whale"]), []).append([float(r[k]) for k in ("s", "x", "y", "depth")]) for r in table(folder / "places.csv")]; self.P = {k: np.array(v) for k, v in self.P.items()}
        self.A = {m: np.array([float(r["s"]) for r in table(folder / "arrivals.csv") if r["microphone"] == m]) for m in mics}; self.X = {m: np.array(v[2:]) for m, v in mics.items()}

    def at(self, k, s):
        """place of whale k at the times s, by straight lines, and whether the judge has a place within 45 s"""
        p = self.P[k]; s = np.atleast_1d(np.asarray(s, float)); return np.array([np.interp(s, p[:, 0], p[:, i]) for i in (1, 2, 3)]).T, np.abs(s[:, None] - p[None, :, 0]).min(1) <= HOLD

    def far(self, k, m, s): g, ok = self.at(k, s); return np.linalg.norm(g - self.X[m], axis=1), g[:, 2], ok

    def heard(self, k, m, t, shift=0.):
        """for each click t at the microphone m: how many others have an arrival when a click of whale k has to come"""
        r, _, ok = self.far(k, m, t); n = np.zeros(len(t), int)
        for y, a in self.A.items():
            if y != m and len(a): v = t + (self.far(k, y, t)[0] - r) / SOUND + shift; j = np.searchsorted(a, v); n += (np.minimum(np.abs(a[np.minimum(j, len(a) - 1)] - v), np.abs(a[np.maximum(j - 1, 0)] - v)) < NEAR) & ok
        return n, ok

    def support(self, k, m, t):
        """mean number of microphones that hear the click at its time, less the same at 24 wrong times"""
        n, ok = self.heard(k, m, t); return n[ok].mean() - np.mean([self.heard(k, m, t, s)[0][ok].mean() for s in WRONG]) if ok.sum() >= 20 else -9.

    def who(self, m, t):
        """for each click the whale with most microphones, two or more and more than any other whale; -1 if there is none"""
        H = np.array([self.heard(k, m, t)[0] for k in self.P]); K = np.array(list(self.P)); o = np.sort(np.vstack([H, np.zeros(H.shape[1], int)]), 0)[::-1]; return np.where((o[0] >= 2) & (o[0] > o[1]), K[H.argmax(0)], -1)


def both(ms, copy, u, height=4.5): s = np.clip(copy / (2 * height / 1.5), .02, 1.); t = 1.5 * ms; r = (4 * u * u - t * t) / (2 * t + 4 * u * s); return r, u - r * s       # both() of T-2975
def guess(ms, u, deep): t = 1.5 * ms; return np.maximum((4 * u * deep - t * t) / (2 * t), u - deep)                                                                       # distance() of T-2975


def limits(v, runs=10000, f=np.median):
    """95% limits from drawing the whales heard by one microphone again"""
    v = np.asarray(v, float); d = np.random.default_rng(0).integers(0, len(v), (runs, len(v))); return np.quantile(f(v[d], axis=1), [.025, .975])


def middle(v, n=0): return round(float(np.median(v)), n) if len(v) else ""


def one(w, J, mics, lines, clicks):
    """one whale of one microphone against the judge"""
    m = w["microphone"]; u = mics[m][4]; t = np.array(clicks); S = {k: J.support(k, m, t) for k in J.P}; o = sorted(S, key=S.get, reverse=True); k = o[0]; other = max(S[o[1]], 0) if len(o) > 1 else 0
    s, ms, copy = (np.array([float(r[c]) for r in lines]) for c in ("s", "echo", "copy")); far, deep, ok = J.far(k, m, s); known = S[k] >= SUPPORT and S[k] >= TWICE * other; ok = ok & known
    r, z = both(ms, copy, u); g = guess(ms, u, DEEP); H = J.who(m, t); x = J.A[m]; near = J.who(m, x[np.abs(x[:, None] - s[None]).min(1) <= 30])
    return dict(microphone=m, whale=w["whale"], minutes=len(lines), clicks=len(t), score=float(w["score"]), own_pulse=w["own_pulse"], likest=k, support=round(S[k], 2), next=round(S[o[1]], 2) if len(o) > 1 else "", known=int(known), placed=int(ok.sum()),
                counts=int(known and ok.sum() >= BOTH and float(w["score"]) >= GOOD and len(lines) >= FEW), echo=middle(ms), copy=middle(copy, 2), distance=middle(r[ok]), distance_true=middle(far[ok]), wrong=middle(np.abs(r / far - 1)[ok], 3), wrong_guess=middle(np.abs(g / far - 1)[ok], 3),
                depth=middle(z[ok]), depth_true=middle(deep[ok]), given=int((H >= 0).sum()), right=int((H == k).sum()), all_given=int((near >= 0).sum()), all_right=int((near == k).sum()), _=(ms[ok], copy[ok], np.full(ok.sum(), u), far[ok], deep[ok]))


def count(folder, mics):
    J = Judge(folder, mics); W = table(folder / "whales.csv"); key = lambda r: (r["microphone"], r["whale"]); M, C = {}, {}; [M.setdefault(key(r), []).append(r) for r in table(folder / "minutes.csv")]; [C.setdefault(key(r), []).append(float(r["s"])) for r in table(folder / "clicks.csv")]
    print("The judge:", ", ".join(f"whale {k}: {len(p)} places from {p[0, 0]:.0f} to {p[-1, 0]:.0f} s, {np.median(p[:, 3]):.0f} m deep" for k, p in J.P.items()))
    R = [one(w, J, mics, M[key(w)], C[key(w)]) for w in W]; U = {}; [U.setdefault((r["microphone"], r["likest"]), []).append(r) for r in R if r["counts"]]
    print(f"\n{len(R)} whales heard by single microphones, {sum(r['known'] for r in R)} of them are one of the judge's whales, {sum(r['counts'] for r in R)} count. They are {len(U)} of the {len(J.P) * len(mics)} pairs of a whale and a microphone")
    print("\nmicrophone, whale: minutes, clicks | the judge's whale (support, next) | distance m, true, wrong by | guess wrong by | depth m, true | clicks the judge knows, of this whale")
    for r in R: print(f"  {r['microphone']} {r['whale']:>2s}: {r['minutes']:2d}, {r['clicks']:4d} | {'whale' if r['known'] else 'not sure,'} {r['likest']} ({r['support']}, {r['next']}) | " + (f"{r['distance']:.0f}, {r['distance_true']:.0f}, {100 * r['wrong']:.0f}% | {100 * r['wrong_guess']:.0f}% | {r['depth']:.0f}, {r['depth_true']:.0f}" if r["placed"] else "- | - | -") + f" | {r['given']}, {r['right']}" + ("" if r["counts"] else "   no distance counted" + (f", score {r['score']}" if r["score"] < GOOD else "")))
    if len(U) >= 2: distances(U, J, mics)
    sorting(R, J.P, mics); return R


def word(enough, yes, no): return "TOO FEW" if not enough else "HELD" if yes else "NOT HELD" if no else "UNDECIDED"
def say(x, l, n=1.): return f"{x * n:.0f} ({l[0] * n:.0f} to {l[1] * n:.0f})"
def off(a, b): return float(np.median(np.abs(a / b - 1)))


def distances(U, J, mics):
    """Rules 1 to 3, for the pairs of a whale and a microphone that count."""
    K = list(U); P = {k: [np.concatenate([r["_"][i] for r in v]) for i in range(5)] for k, v in U.items()}; enough = len(K) >= PAIRS
    E = np.array([off(both(a, c, u)[0], f) for a, c, u, f, _ in P.values()]); G, G4 = (np.array([off(guess(a, u, d), f) for a, c, u, f, _ in P.values()]) for d in (DEEP, 430.)); Z = np.array([np.median(np.abs(both(a, c, u)[1] - d)) for a, c, u, _, d in P.values()]); ZG = np.array([np.median(np.abs(DEEP - d)) for *_, d in P.values()])
    drop = {f"microphone {m}": np.array([k[0] != m for k in K]) for m in mics if any(k[0] == m for k in K)} | {f"whale {w}": np.array([k[1] != w for k in K]) for w in J.P if any(k[1] == w for k in K)}; drop = {n: i for n, i in drop.items() if i.any()}
    e, l = np.median(E), limits(E); w = {n: np.median(E[i]) for n, i in drop.items()}; print(f"\nRULE 1  distance wrong by {say(e, l, 100)} in 100, asked for: 20 or less, upper limit 30 or less, 20 or less without any one: {word(enough, e <= RIGHT and l[1] <= LIMIT and max(w.values()) <= RIGHT, l[0] > RIGHT)}\n        without", ", ".join(f"{n}: {100 * v:.0f}" for n, v in w.items()))
    d = E - G; l = limits(d, f=np.mean); w = {n: d[i].mean() for n, i in drop.items()}; print(f"RULE 2  both echoes less the guess of {DEEP:.0f} m by the surface echo alone: {100 * d.mean():+.0f} ({100 * l[0]:+.0f} to {100 * l[1]:+.0f}) in 100, asked for: below 0, also without any one: {word(enough, l[1] < 0 and max(w.values()) < 0, l[0] > 0)}   [guess wrong by {100 * np.median(G):.0f}, with 430 m by {100 * np.median(G4):.0f}]\n        without", ", ".join(f"{n}: {100 * v:+.0f}" for n, v in w.items()))
    d = Z - ZG; l = limits(d, f=np.mean); w = {n: d[i].mean() for n, i in drop.items()}; print(f"RULE 3  depth wrong by {np.median(Z):.0f} m, the guess of {DEEP:.0f} m by {np.median(ZG):.0f} m, difference {d.mean():+.0f} ({l[0]:+.0f} to {l[1]:+.0f}) m, asked for: below 0, also without any one: {word(enough, l[1] < 0 and max(w.values()) < 0, l[0] > 0)}\n        without", ", ".join(f"{n}: {v:+.0f}" for n, v in w.items()))
    print("\nSHAM  the copy of another whale of the same microphone, or of any if it has no other, 1,000 times by lot:"); rng = np.random.default_rng(1); S = []
    for _ in range(1000):
        x = []
        for k in K: o = [q for q in K if q != k and q[0] == k[0]] or [q for q in K if q != k]; q = o[rng.integers(len(o))]; a, _, u, f, _ = P[k]; x.append(off(both(a, np.median(P[q][1]), u)[0], f))
        S.append(np.median(x))
    print(f"   distance wrong by {100 * np.mean(S):.0f} in 100, as good as the real ones in {np.sum(np.array(S) <= e)} of 1000")
    print("\nHEIGHT of the microphone over the ground: distance wrong by, in 100\n  ", ", ".join(f"{h} m: {100 * np.median([off(both(a, c, u, h)[0], f) for a, c, u, f, _ in P.values()]):.0f}" for h in (4., 4.5, 5., 5.5, 6., 6.5)))


def sorting(R, whales, mics):
    """Rule 4, for every whale that the ear hears; and the length of the head, for those with a distance.
    The pieces of one whale at one microphone count together, as in the other rules. Until the review of 26 December, 17:50 UTC, the limits drew every piece alone, and nobody looked what happens without any one whale or microphone."""
    P = [r for r in R if r["given"]]; U = {}; [U.setdefault((r["microphone"], r["likest"]), []).append(r) for r in P]; K = list(U); add = lambda G, a, b: np.array([[sum(r[c] for r in g) for g in G] for c in (a, b)], float); share = lambda x: x[0].sum() / x[1].sum()
    def lot(x): i = np.random.default_rng(0).integers(0, x.shape[1], (10000, x.shape[1])); return np.quantile(x[0][i].sum(1) / x[1][i].sum(1), [.025, .975])
    if P:
        x = add(U.values(), "right", "given"); s, l = share(x), lot(x); drop = {f"microphone {m}": np.array([k[0] != m for k in K]) for m in mics if any(k[0] == m for k in K)} | {f"whale {w}": np.array([k[1] != w for k in K]) for w in whales if any(k[1] == w for k in K)}; w = {n: share(x[:, i]) for n, i in drop.items() if i.any()}; sure = [r for r in R if r["known"]]
        print(f"\nRULE 4  {x[0].sum():.0f} of {x[1].sum():.0f} clicks are of the right whale, {say(s, l, 100)} in 100, asked for: 80 or more, lower limit 70 or more, 80 or more without any one: {word(len(K) >= PAIRS, s >= SHARE and l[0] >= LOW and min(w.values()) >= SHARE, l[1] < SHARE)}   [all clicks of the same minutes, not sorted: {100 * share(add([P], 'all_right', 'all_given')):.0f}; only whales that the judge is sure of: {100 * sum(r['right'] for r in sure) / max(sum(r['given'] for r in sure), 1):.0f}]\n        without", ", ".join(f"{n}: {100 * v:.0f}" for n, v in w.items()))
        l = lot(add([[r] for r in P], "right", "given")); print(f"        the limits draw {len(K)} pairs of a whale and a microphone. With their {len(P)} pieces drawn one by one: {100 * l[0]:.0f} to {100 * l[1]:.0f}")
    Q = [r for r in R if r["counts"] and r["own_pulse"]]; D = [(abs(float(a["own_pulse"]) - float(b["own_pulse"])) <= .15, a["likest"] == b["likest"]) for i, a in enumerate(Q) for b in Q[i + 1:] if a["microphone"] != b["microphone"]]; near = lambda same: f"{sum(x for x, y in D if y == same)} of {sum(y == same for _, y in D)}"; print(f"\nSIZE  the whale's own later pulse at two microphones, within .15 ms: the same whale {near(True)}, two whales {near(False)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "hear": hear(a[1], pathlib.Path("."), PRACTICE if a[2:] == ["practice"] else TEST)
    else:
        f = pathlib.Path(a[0]) if a else HERE; R = count(f, PRACTICE if "G" in {r["microphone"] for r in table(f / "whales.csv")} else TEST); write(f / "every_whale.csv", [{k: v for k, v in r.items() if k != "_"} for r in R])

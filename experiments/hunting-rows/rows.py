#!/usr/bin/env python3
"""Does a quick hunting row end like a call? The forecast of W01 on all clicks of tagged whales, beside calls at the same click, time and pace. The rules are in plan.md.

  python3 -I rows.py clall.txt sperm-whale-dialogues.csv pacific_coda_data.csv sw17_196a_data.mat ListOfTagsUsed.txt GULF

GULF: a folder with calls-1.csv and calls-2.csv of T-3250. NumPy, and SciPy for the .mat file. Prints result.txt
"""
import collections, csv, hashlib, pathlib, runpy, shlex, sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SHA = {"clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2", "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"}
SHORT = set("sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw10_147a sw10_149a sw17_186a sw19_241b sw19_243a sw19_245a sw19_248a sw19_259b".split())
PAUSE, WIDE, NEAR, DRAWS, SEED = 0.6, 100 - 1e-6, (100 + 1e-6, 10 + 1e-6), 2000, 20261226
Row = collections.namedtuple("Row", "unit gaps click time pace word steps depth")


# W01, in ms
def opening(g):
    """the pace, or None if the row does not pass"""
    if len(g) < 8 or min(g[:8]) < 15 - 1e-6 or max(g[:2]) > 230 + 1e-4: return None
    k = 0 if g[0] >= g[1] else 1; p = float(np.median(g[k + 1:k + 7] if g[k] >= WIDE else g[:6])); return p if 30 - 1e-6 <= p <= 60 + 1e-6 else None


def first(g): return next((i + 1 for i in range(7, len(g)) if g[i] >= WIDE), 0)


def word(g): k = first(g); return "no forecast" if not k else "right" if len(g) - k <= 2 else "wrong"


def filled(g):
    """every hole filled with equal gaps"""
    g, i, low = list(g), 0, lambda v: sorted(v)[(len(v) - 1) // 2]
    while i < len(g):
        a, b = g[max(0, i - 4):i], g[i + 1:i + 5]
        if min(len(a), len(b)) > 1 and g[i] >= 1.6 * max(low(a), low(b)): n = max(2, round(2 * g[i] / (low(a) + low(b)))); g[i:i + 1] = [g[i] / n] * n; i = 0
        else: i += 1
    return g


def read(unit, g, depth=0.):
    g = [float(x) for x in g]; p = opening(g)
    if p is None: return None
    f = filled(g); w = word(g) if opening(f) is not None and word(f) == word(g) else "open"; k = first(g)
    return Row(unit, g, k, sum(g[:k]), p, w, bool(k) and g[k - 1] > g[k - 2] > g[k - 3] > g[k - 4], depth)


def split(times):
    """rows of clicks: a new one after PAUSE seconds or a step back in time"""
    t = np.asarray(times, float); d = np.diff(t); return np.split(t, np.flatnonzero((d >= PAUSE) | (d < 0)) + 1)


def tagged(path):
    """all rows of nine clicks and more: tag, gaps in ms, depth of the first click"""
    tag, T, z = None, [], 0.
    with open(path) as f:
        next(f)
        for line in f:
            _, t, b, d = line.split(" "); t = float(t)
            if b != tag or t - T[-1] >= PAUSE or t < T[-1]:
                if len(T) > 8: yield tag.strip('"'), np.diff(T) * 1000, z
                tag, T, z = b, [t], float(d)
            else: T.append(t)
    if len(T) > 8: yield tag.strip('"'), np.diff(T) * 1000, z


# counting
def beside(H, C):
    """for each forecast in H its calls in C, nearest first: same click, time within 100 ms, pace within 10 ms"""
    by = collections.defaultdict(list)
    for j, c in enumerate(C): by[c.click].append(j)
    out = []
    for h in H:
        q = [(abs(C[j].time - h.time) + 4 * abs(C[j].pace - h.pace), j) for j in by[h.click] if abs(C[j].time - h.time) <= NEAR[0] and abs(C[j].pace - h.pace) <= NEAR[1]]; out.append([j for _, j in sorted(q)])
    return out


def ends(v): return np.percentile(v, [2.5, 97.5])


def compare(H, C, name):
    """question 1. H, C: sure forecasts of hunting rows and of calls"""
    B = beside(H, C); keep = [i for i, b in enumerate(B) if b]
    if len(keep) < 2: print(f"{name}: {len(keep)} forecasts with a call beside them"); return None
    ok, call = np.array([h.word == "right" for h in H], float), np.array([c.word == "right" for c in C], float); tag = np.array([h.unit for h in H]); day = np.array([c.unit for c in C]); tags, days = np.unique(tag[keep]), np.unique(day)
    I = {t: [i for i in keep if tag[i] == t] for t in tags}; rng = np.random.default_rng(SEED)
    def score(drawn, times):
        a, b, each = [], [], []
        for t in drawn:
            x, y = [], []
            for i in I[t]:
                q = [j for j in B[i] for _ in range(times[day[j]])][:3]
                if q: x.append(ok[i]); y.append(call[q].mean())
            a += x; b += y
            if len(x) > 2: each.append(np.mean(x) - np.mean(y))
        return np.mean(a) if a else np.nan, np.mean(b) if b else np.nan, np.mean(each) if each else np.nan
    a, b, e = score(tags, collections.Counter({d: 1 for d in days})); D = []
    for _ in range(DRAWS): x, y, z = score(rng.choice(tags, len(tags)), collections.Counter(rng.choice(days, len(days)).tolist())); D.append((x - y, z))
    D = np.array(D); p, q = ends(D[:, 0][~np.isnan(D[:, 0])]), ends(D[:, 1][~np.isnan(D[:, 1])]); n = sum(len(v) > 2 for v in I.values())
    print(f"{name}: {len(keep)} of {len(H)} forecasts have a call beside them, {len(tags)} tags | right {ok[keep].sum():.0f} ({a:.0%}), in their calls {b:.0%} | difference {a - b:+.2f} ({p[0]:+.2f} to {p[1]:+.2f}) | each tag alike ({n} tags) {e:+.2f} ({q[0]:+.2f} to {q[1]:+.2f})")
    return "no verdict" if len(keep) < 30 or len(tags) < 10 else "it belongs to calls" if max(p[1], q[1]) < -.10 else "it is a habit of quick rows" if min(p[0], q[0]) > -.10 else "undecided"


def counting(F, H, name):
    """question 3. F: sure forecasts, H: all rows, the same units"""
    by = collections.defaultdict(list); u = collections.defaultdict(list)
    for h in H: by[h.unit].append(h)
    for f in F:
        q = []
        for h in by[f.unit]:
            if h is f or len(h.gaps) < f.click or max(h.gaps[7:f.click]) >= WIDE: continue
            a, b = abs(sum(h.gaps[:f.click]) - f.time), abs(h.pace - f.pace)
            if a <= NEAR[0] and b <= NEAR[1]: q.append((a + 4 * b, len(h.gaps) - f.click <= 2))
        if q: q = sorted(q, key=lambda x: x[0])[:3]; u[f.unit].append((f.word == "right", np.mean([x[1] for x in q])))
    if len(u) < 2: print(f"{name}: too few to compare"); return
    A = np.array([(len(v), sum(x for x, _ in v), sum(y for _, y in v)) for v in u.values()], float); rng = np.random.default_rng(SEED); S = A[rng.integers(len(A), size=(DRAWS, len(A)))].sum(1); g = ends((S[:, 1] - S[:, 2]) / S[:, 0]); n, x, y = A.sum(0)
    print(f"{name}: {n:.0f} of {len(F)} forecasts have such rows beside them, {len(u)} units | right {x:.0f}, expected {y:.1f} | more by {(x - y) / n:+.2f} ({g[0]:+.2f} to {g[1]:+.2f}): {'yes' if g[0] > 0 else 'not shown'}")


def tell(name, R):
    F = [r for r in R if r.word in ("right", "wrong")]; w = collections.Counter(r.word for r in R); s = lambda q: f"{sum(r.word == 'right' for r in q)} of {len(q)}"; U = collections.defaultdict(list)
    for r in F: U[r.unit].append(r.word == "right")
    if not F: print(f"{name}: {len(R)} rows, no sure forecast"); return
    A = np.array([(sum(v), len(v)) for v in U.values()], float); S = A[np.random.default_rng(SEED).integers(len(A), size=(DRAWS, len(A)))].sum(1); g = ends(S[:, 0] / S[:, 1])
    print(f"{name}: {len(R)} rows, no forecast {w['no forecast']}, open {w['open']} | right {s(F)} ({sum(r.word == 'right' for r in F) / len(F):.0%}, {g[0]:.0%} to {g[1]:.0%}, {len(U)} units) | rows of 9 to 12 clicks {s([r for r in F if len(r.gaps) < 12])}, 13 to 25 {s([r for r in F if 12 <= len(r.gaps) < 25])}, more {s([r for r in F if len(r.gaps) >= 25])} | after three steps up {s([r for r in F if r.steps])}")


def main():
    if "--help" in sys.argv or len(sys.argv) != 7: print(__doc__); return
    lists, s01, s02, mat, where, gulf = map(pathlib.Path, sys.argv[1:])
    for p in (lists, mat):
        if hashlib.sha256(p.read_bytes()).hexdigest() != SHA[p.name]: raise SystemExit(f"{p.name} is another version")
    sea = {r[1]: r[2] for r in (shlex.split(l) for l in open(where).read().splitlines()[1:])}; closing = runpy.run_path(str(HERE.parent / "closing.py"))
    every = [r for r in (read(t, g, z) for t, g, z in tagged(lists) if t != "sw19_243a") if r]; H = [r for r in every if r.depth >= 100 and r.unit not in SHORT]; F = [r for r in H if r.word in ("right", "wrong")]
    dom, pac = ([r for r in (read(f"{s} {d}", [1000 * x for x in g]) for d, g, _ in closing["calls"](s, p)) if r] for s, p in (("dominica", s01), ("pacific", s02))); C = [r for r in dom + pac if r.word in ("right", "wrong")]
    raw = [r for n in (1, 2) for r in (read(q["encounter"], q["gaps_ms"].split()) if q["sea"] == "gulf" and q["place"] != "open" else None for q in csv.DictReader(open(gulf / f"calls-{n}.csv"))) if r]; G = [r for r in raw if r.word in ("right", "wrong")]

    print("THE FORECAST OF W01"); tell("Hunting rows, 100 m and deeper", H); tell("  from 200 m", [r for r in H if r.depth >= 200]); tell("  all lists but sw19_243a", [r for r in every if r.depth >= 100]); tell("Calls off Dominica", dom); tell("Calls in the Pacific", pac); tell("Calls in raw sound, Gulf of Mexico (T-3250)", raw)
    print("\n1. THE SAME MOMENT IN A CALL AND IN A HUNTING ROW"); v = compare(F, C, "All"); print(f"Verdict: {v}")
    big = collections.Counter(r.unit for r in F).most_common(1)[0]; compare([r for r in F if r.unit != big[0]], C, f"Without the tag with most forecasts ({big[0]}, {big[1]})"); compare([r for r in F if r.depth >= 200], C, "From 200 m"); compare(F, G, "Beside the calls in raw sound")
    print("\n2. AFTER THREE STEPS UP"); s = lambda q: [r for r in q if r.steps]; compare(s(F), s(C), "Hunting rows and calls"); compare(s(F), s(G), "Beside the calls in raw sound")
    print("\n3. MORE THAN COUNTING?"); counting(F, H, "Hunting rows"); counting([r for r in dom if r.word in ("right", "wrong")], dom, "Calls off Dominica"); counting([r for r in pac if r.word in ("right", "wrong")], pac, "Calls in the Pacific")

    from scipy.io import loadmat
    print("\n4. ONE WHALE THAT WE HAD NOT OPENED"); m = loadmat(mat, simplify_cells=True); one = []
    for i, d in enumerate(m[next(k for k in m if not k.startswith("_"))]): one += [r for r in (read(f"dive {i + 1}", np.diff(q) * 1000) for q in split(np.ravel(d["CLclean"])) if len(q) > 8) if r]
    tell("sw17_196a, units are dives", one)

    print("\nBY SEA AND TAG")
    for a in sorted(set(sea.get(r.unit, "?") for r in F)): q = [r for r in F if sea.get(r.unit, "?") == a]; print(f"  {a}: {sum(r.word == 'right' for r in q)} of {len(q)}, {len(set(r.unit for r in q))} tags")
    t = collections.defaultdict(list)
    for r in F: t[r.unit].append(r.word == "right")
    print("  " + ", ".join(f"{k} {sum(x)}/{len(x)}" for k, x in sorted(t.items(), key=lambda x: -len(x[1]))))
    W = [r for r in F if r.word == "wrong"]; print(f"\nAFTER A WRONG FORECAST ({len(W)}): clicks that follow, middle {np.median([len(r.gaps) - r.click for r in W]):.0f} | the next gap is below 100 ms in {np.mean([r.gaps[r.click] < WIDE for r in W]):.0%} | the middle of the next four gaps is below 100 ms in {np.mean([np.median(r.gaps[r.click:r.click + 4]) < WIDE for r in W]):.0%}")


if __name__ == "__main__": main()

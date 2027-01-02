"""Counts every number of the page from the tables here, without sound.

python3 silence_count.py live                     the forecasts at their moment, old and new on the same calls
python3 silence_count.py early                    a word before click nine
python3 silence_count.py after S01_TABLE          the same rule on calls that were cut out afterwards (sperm-whale-dialogues.csv of S01)
"""
import collections, csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; csv.field_size_limit(10 ** 8); DRAWS = 4000; SEAS = {"gulf": "Gulf of Mexico", "pacific": "Pacific Islands"}


def read(p):
    with open(p, encoding="utf-8-sig") as f: return list(csv.DictReader(f))


def span(v, unit, scale=100):
    """mean and 95% range, whole encounters drawn again"""
    v = np.asarray(v, float); K, i = np.unique(unit, return_inverse=True); a = np.c_[np.bincount(i, v), np.bincount(i)]; b = a[np.random.default_rng(1).integers(len(K), size=(DRAWS, len(K)))].sum(1)
    return f"{scale * v.mean():.1f} ({scale * np.quantile(b[:, 0] / b[:, 1], .025):.1f} to {scale * np.quantile(b[:, 0] / b[:, 1], .975):.1f})"


def live():
    W = read(HERE / "words.csv")
    for sea, name in SEAS.items():
        A = [r for r in W if r["sea"] == sea]; Q = [r for r in A if r["kind"] == "table"]; U = [r["encounter"] for r in Q]; c = collections.Counter(r["kind"] for r in A)
        print(f"{name}: {len(Q)} rows in {len(set(U))} encounters and {len({r['file'][:8] for r in Q})} dates, {c['not in table']} more that the table of T-3250 does not have, {c['lost']} that were not found again afterwards")
        print(f"  at click nine at most two more clicks come in {100 * np.mean([int(r['left_at_nine']) <= 2 for r in Q]):.1f} of 100 rows")
        for key, nm in [("w01_left", "W01 as published"), ("look_left", "W01, and the look into the gap agrees")] + [(f"left_{S}", f"{S} ms of silence") for S in (100, 125, 150, 175, 200, 250, 300)]:
            L = [(int(r[key]), r["encounter"]) for r in Q if r[key] != ""]; ok = [a <= 2 for a, _ in L]; on = [a for a, _ in L if a]
            print(f"  {nm}: a word in {len(L)} of {len(Q)}, right {sum(ok)} = {span(ok, [e for _, e in L])}; the call is over already in {100 * np.mean([a == 0 for a, _ in L]):.1f} of 100; while clicks still come {len(on)}, right {sum(a <= 2 for a in on)}")
        for S in (150, 200):
            B = [r for r in Q if r["w01_left"] != ""]; a = np.array([int(r["w01_left"]) <= 2 for r in B]); b = np.array([int(r[f"left_{S}"]) <= 2 for r in B])
            print(f"  on the {len(B)} rows where W01 speaks: W01 right {a.sum()}, {S} ms of silence {b.sum()}, difference {span(b * 1. - a, [r['encounter'] for r in B])}; only silence right {(b & ~a).sum()}, only W01 right {(a & ~b).sum()}")
            on = np.array([int(r["w01_left"]) > 0 for r in B]); print(f"    of these the call went on after W01's word in {on.sum()}: W01 right {a[on].sum()}, silence {b[on].sum()}; it was over in {(~on).sum()}: {a[~on].sum()} and {b[~on].sum()}")
            C = [r for r in Q if r["w01_left"] == ""]; print(f"  on the {len(C)} rows where W01 is silent: {S} ms of silence right {sum(int(r[f'left_{S}']) <= 2 for r in C)}")
        ok = [int(r["left_200"]) <= 2 for r in A if r["kind"] != "lost"]; n = len(A); print(f"  200 ms with the rows that the table does not have: {sum(ok)} of {len(ok)} = {100 * np.mean(ok):.1f}; and if all lost rows were wrong {sum(ok)} of {n} = {100 * sum(ok) / n:.1f}")
        B = [r for r in Q if r["w01_left"] != "" and int(r["w01_left"]) > 0 and int(r["left_200"]) > 0]; print(f"  on the {len(B)} rows where clicks still come after both words: W01 right {sum(int(r['w01_left']) <= 2 for r in B)}, 200 ms of silence {sum(int(r['left_200']) <= 2 for r in B)}, difference {span([(int(r['left_200']) <= 2) - (int(r['w01_left']) <= 2) for r in B], [r['encounter'] for r in B])}")
        K = {(r["deployment"], r["file"], r["start"]) for r in A if r["kind"] != "lost"}; same = sum((r["deployment"], r["file"], r["start"]) in K for r in A if r["kind"] == "lost"); print(f"  lost rows that start with the same click as a row that was found again: {same} of {c['lost']}; without them, if all other lost rows were wrong {sum(ok)} of {n - same} = {100 * sum(ok) / (n - same):.1f}")
        E = collections.Counter(U); big = [e for e, _ in E.most_common(3)]; R = [r for r in Q if r["encounter"] not in big]; B = [r for r in R if r["w01_left"] != ""]
        print(f"  without the three richest encounters ({len(Q) - len(R)} rows): 200 ms right {span([int(r['left_200']) <= 2 for r in R], [r['encounter'] for r in R])}, minus W01 on the same rows {span([(int(r['left_200']) <= 2) - (int(r['w01_left']) <= 2) for r in B], [r['encounter'] for r in B])}")
        print(f"  each encounter one vote: {100 * np.mean([np.mean([int(r['left_200']) <= 2 for r in Q if r['encounter'] == e]) for e in E]):.1f}")
        # how large must a later test be? encounters drawn by lot until W01 has spoken in N rows
        B = [r for r in Q if r["w01_left"] != ""]; G = collections.defaultdict(list)
        for r in B: G[r["encounter"]].append((int(r["left_200"]) <= 2) - (int(r["w01_left"]) <= 2))
        g = np.random.default_rng(2); K = sorted(G); s = []
        for N in (150, 300, 600, 900):
            hit = 0; days = []
            for _ in range(400):
                L = []
                while sum(map(len, L)) < N: L.append(G[K[g.integers(len(K))]])
                a = np.array([(sum(x), len(x)) for x in L], float); b = a[g.integers(len(L), size=(400, len(L)))].sum(1); hit += np.quantile(b[:, 0] / b[:, 1], .025) > 0; days.append(len(L))
            s.append(f"{N} rows ({np.median(days):.0f} encounters) {hit / 4:.0f}")
        print("  chance that a later test of this size shows silence above W01, if the truth is as here, of 100:", "; ".join(s))


def near(T, y, Q, K):
    """share of calls that end within two clicks among the K that are most alike: largest difference of any gap, in logarithms"""
    o = []
    for q in np.array_split(Q, max(1, len(Q) // 200 + 1)): i = np.argpartition(np.abs(q[:, None] - T[None]).max(2), K, 1)[:, :K]; o.append((y[i].sum(1) + 1) / (K + 2))
    return np.concatenate(o)


def early():
    S = {s: [(r["encounter"], np.log([float(g) for g in r["first_gaps_ms"].split()]), int(r["clicks"])) for r in read(HERE / f"early-{s}.csv")] for s in SEAS}
    for s, X in S.items():
        print(f"{SEAS[s]}: {len(X)} rows of {min(n for *_, n in X)} clicks or more in {len({e for e, *_ in X})} encounters")
        for k in (4, 5, 6, 7):
            Y = [x for x in X if x[2] > k]; u = np.array([x[0] for x in Y]); L = np.array([x[1][:k] for x in Y]); y = np.array([x[2] - 1 - k <= 2 for x in Y], float); D = sorted(set(u)); part = np.array([D.index(e) % 5 for e in u]); P = np.zeros((3, len(y)))
            for q in range(5):
                t, v = part != q, part == q; P[0, v] = y[t].mean(); P[1, v] = near(L[t].mean(1)[:, None], y[t], L[v].mean(1)[:, None], 60); P[2, v] = near(L[t], y[t], L[v], 40)
            end, on = P[2] >= .85, P[2] <= .1; r = [100 * np.mean((p > .5) == y) for p in P]
            print(f"  at click {k + 1}: {len(y)} rows, at most two more in {100 * y.mean():.0f} of 100; right with one answer for all {r[0]:.0f}, by pace {r[1]:.0f}, by rhythm {r[2]:.0f}; sure 'at most two more' {y[end].sum():.0f} of {end.sum()}" + (f" = {span(y[end], u[end])}" if end.sum() > 9 else "") + f"; sure 'more than two' {(1 - y[on]).sum():.0f} of {on.sum()}" + (f" = {span(1 - y[on], u[on])}" if on.sum() > 9 else ""))


def after(path):
    sys.path.insert(0, str(HERE.parent)); import closing
    S = {"Dominica, S01": [], "Gulf of Mexico": [], "Pacific Islands": []}; D = pathlib.Path(path)
    S["Dominica, S01"] = [(d, g) for d, g, _ in closing.calls("dominica", D)]                  # one call on two tags counts once, as W01 has it
    for k in (1, 2):
        for r in read(HERE.parent / f"own-clicks/calls-{k}.csv"):
            g = [float(x) / 1e3 for x in r["gaps_ms"].split()]
            if r["place"] in ("right", "wrong", "no forecast") and closing.opening(g): S[SEAS[r["sea"]]].append((r["encounter"], g))
    for n, C in S.items():
        u = [d for d, _ in C]; f = [next((len(g) - k for k in range(8, len(g) + 1) if g[k - 1] >= .1), None) for _, g in C]; s = [x for x in f if x is not None]; print(f"{n}: {len(C)} calls that begin as W01 asks; W01 right {sum(x <= 2 for x in s)} of {len(s)}")
        for S_ in (100, 150, 200, 300):
            L = [next((len(g) - k + 1 for k in range(8, len(g) + 1) if g[k - 1] > S_ / 1e3), 0) for _, g in C]; print(f"  {S_} ms of silence: right {sum(x <= 2 for x in L)} = {span([x <= 2 for x in L], u)}; over already {100 * np.mean([x == 0 for x in L]):.1f}")


if __name__ == "__main__": {"live": live, "early": early, "after": after}[sys.argv[1]](*sys.argv[2:])

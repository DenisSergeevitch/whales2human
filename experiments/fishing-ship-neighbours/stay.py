"""Do sperm whales leave a fishing ship when killer whales come to it?

python3 -I stay.py count LINES.tsv       numbers of cases, no outcome
python3 -I stay.py trial LINES.tsv [N]   the whole rule on made-up sperm whale notes
python3 -I stay.py score LINES.tsv       the real notes, once
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from statistics import NormalDist
from lines import load, watched, km

BEFORE, AFTER, DRAWS = 48, 72, 2000
LARGE = 0.35   # a loss this large must be excluded for a NO
RATE = 0.28    # share of watched lines with sperm whales, used to steady the shares of short trips


def pieces(trips):
    """Everything that does not depend on the sperm whale notes: index lines, their past and next lines."""
    out = []
    for n, t in enumerate(trips):
        for i, x in enumerate(t):
            past = [j for j in range(i) if x.time - t[j].time <= BEFORE]
            old = [j for j in range(i) if 24 < x.time - t[j].time <= 72]
            if len(past) >= 2 and not any(t[j].killer for j in past) and watched(t, i):
                nxt = [k for k in range(i + 1, len(t)) if t[k].time - x.time <= AFTER]
                late = [k for k in range(i + 1, len(t)) if AFTER < t[k].time - x.time <= 2 * AFTER]
                fake = [j for j in range(i) if x.time - t[j].time <= 24]
                if any(t[j].killer for j in range(i) if x.time - t[j].time <= 72) or len(old) < 1:
                    fake = []
                out.append((n, i, past, nxt, late, fake, old))
    return out


def table(trips, notes, idx, kind):
    """Rows (index line, next line): group, case, weight, past of the index line + way to the next line, sperm whales yes/no."""
    rows = []
    for n, i, past, nxt, late, fake, old in idx:
        t, s = trips[n], notes[n]
        if kind == "mirror":            # an arrival that has not happened yet: the 24 h before it, judged from the 48 h before those
            past, use = old, fake
            start = past[-1] if past else 0
        else:
            start = i
            use = {"next": nxt, "same": [i], "late": late}[kind]
        if not past or not any(s[j] for j in past) or not use or (kind == "next" and len(nxt) < 2):
            continue
        seen = past[-1] + 1
        share = (sum(s[:seen]) + 4 * RATE) / (seen + 4)
        for k in use:
            far = km(t[start], t[k])
            rows.append((n, i, bool(t[i].killer), 1 / len(use), bool(t[k].killer), far, s[k],
                         1, s[past[-1]], sum(s[j] for j in past) / len(past), np.log(share / (1 - share)), np.log(len(past)),
                         (t[k].time - t[start].time) / 24, np.log1p(far / 20), max(0, -54 - t[k].lat), max(0, t[k].lat + 54) / 4, bool(t[k].bird)))
    return np.array(rows, float).reshape(-1, 17)


def fit(X, y, w, b=None, steps=12):
    b = np.zeros(X.shape[1]) if b is None else b
    pen = np.diag([1e-6] + [1.0] * (X.shape[1] - 1))
    for _ in range(steps):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -20, 20)))
        d = np.linalg.solve((X * (w * p * (1 - p) + 1e-9)[:, None]).T @ X + pen, X.T @ (w * (y - p)) - pen @ b)
        b = b + d
        if np.abs(d).max() < 1e-5:
            break
    return b


def losses(R, draws, seed, cuts=("all",)):
    """For every cut: seen, expected, number of arrivals, and draws of (seen, expected) with whole trips drawn again."""
    trips, pos = np.unique(R[:, 0], return_inverse=True)
    case, w, y, X = R[:, 2] == 1, R[:, 3], R[:, 6], R[:, 7:]
    rng = np.random.default_rng(seed)
    b0 = fit(X[~case], y[~case], w[~case])
    cut = {"all": case, "clear": case & (R[:, 4] == 0), "with": case & (R[:, 4] == 1), "near": case & (R[:, 5] <= 20)}
    weight = {}
    for c in cuts:                                         # each arrival counts once, whatever number of lines it has in the cut
        q = np.zeros(len(R))
        ids = R[cut[c], 0] * 1000 + R[cut[c], 1]
        u, inv, cnt = np.unique(ids, return_inverse=True, return_counts=True)
        q[cut[c]] = 1 / cnt[inv]
        weight[c] = q
    out = {c: [] for c in cuts}
    for d in range(draws + 1):
        m = np.ones(len(trips)) if d == 0 else np.bincount(rng.integers(0, len(trips), len(trips)), minlength=len(trips))
        mw = m[pos]
        b = b0 if d == 0 else fit(X[~case], y[~case], (w * mw)[~case], b0, 4)
        p = 1 / (1 + np.exp(-np.clip(X[case] @ b, -20, 20)))
        for c in cuts:
            q = (weight[c] * mw)[case]
            out[c].append((q @ y[case] / max(q.sum(), 1e-9), q @ p / max(q.sum(), 1e-9), q.sum()))
    return {c: np.array(v) for c, v in out.items()}


def loss(a):
    """Share of the expected sperm whale lines that is missing: value and 95% range over drawn trips."""
    l = 1 - a[:, 0] / np.maximum(a[:, 1], 1e-9)
    return l[0], *np.quantile(l[1:], [.025, .975]), np.quantile(l[1:], .05)


def verdict(trips, notes, idx, draws, seed=1):
    R = table(trips, notes, idx, "next")
    out = losses(R, draws, seed, ("all", "clear", "with", "near"))
    out["bird"] = losses(R[R[:, 16] == 1], draws, seed)["all"]      # only lines at which the observer also wrote a bird
    for kind in ("same", "late", "mirror"):
        out[kind] = losses(table(trips, notes, idx, kind), draws, seed)["all"]
    r = {c: loss(a) for c, a in out.items()}
    if r["all"][1] > 0:
        v = "YES" if r["clear"][3] > 0 and r["mirror"][1] <= 0 else "FEWER, CAUSE OPEN"
    else:
        v = "MORE" if r["all"][2] < 0 else "NO" if r["all"][2] < LARGE else "UNDECIDED"
    # MORE: the whole range is below 0. Named after the review; until then it was printed as NO and NOT FEWER
    there = "FEWER" if r["same"][1] > 0 else "MORE" if r["same"][2] < 0 else "NOT FEWER" if r["same"][2] < LARGE else "UNDECIDED"
    return v, there, r, out


# ---------- made-up notes ----------
def world(trips, rng, spread=1.2, hours=120, reach=100):
    """Sperm whale notes without any link to killer whales. Real ships, lines, places, killer whale notes. Every trip keeps its
    own level (from its real lines more than 48 h away from any killer whale note); whales linger in time and place."""
    nd, notes = NormalDist(), []
    for t in trips:
        free = [i for i in range(len(t)) if watched(t, i) and not any(x.killer and abs(x.time - t[i].time) <= 48 for x in t)]
        rate = (sum(t[i].sperm > 0 for i in free) + 3 * RATE) / (len(free) + 3)
        T = np.array([x.time for x in t]); A = np.array([x.lat for x in t]); O = np.array([x.lon for x in t])
        dist = 111.2 * np.hypot(A[:, None] - A, (O[:, None] - O) * np.cos(np.radians(A.mean())))
        K = spread ** 2 * np.exp(-np.abs(T[:, None] - T) / hours - dist / reach)
        z = np.linalg.cholesky(K + 1e-6 * np.eye(len(t))) @ rng.normal(size=len(t)) + rng.normal(size=len(t))
        notes.append((z < nd.inv_cdf(rate) * np.sqrt(1 + spread ** 2)).astype(float))
    return notes


def arrivals(t):
    return [i for i, x in enumerate(t) if x.killer and not any(y.killer and x.time - y.time <= 48 for y in t[:i])]


def plant(trips, notes, rng, how, size):
    """Changes the made-up notes. The written time is probably that of setting: in half of the runs of lines set within 5 h
    the lines are hauled in the opposite order, so what whales or observers do follows that hidden order, not the written one."""
    out = []
    for t, s in zip(trips, notes):
        s, o = s.copy(), hidden_order(t, rng)
        u = [t[k]._replace(time=x.time) for k, x in zip(o, t)]
        if how == "one species written":                   # artefact: in part of the lines with killer whales sperm whales are not written
            for i, x in enumerate(t):
                if x.killer and rng.random() < size:
                    s[i] = 0
        elif how == "less written without birds":          # artefact: a line without killer whales and without a bird note was often poorly watched
            for i, x in enumerate(t):
                if not x.killer and not x.bird and rng.random() < size:
                    s[i] = 0
        elif how == "gaps in the notes":                   # artefact: runs of 7 lines on average without any writing, cut where killer whales were noted
            i = 0
            while i < len(u):
                n = 1 + rng.geometric(1 / 6)
                if rng.random() < size:
                    for k in range(i, min(len(u), i + n)):
                        if u[k].killer:
                            break
                        s[o[k]] = 0
                i += n
        elif how:
            start = arrivals(u)
            for i in start:
                if rng.random() >= size:
                    continue
                last = max(k for k in range(i, len(u)) if u[k].killer and not any(i < a <= k for a in start))
                for k in range(i, len(u)):
                    h = u[k].time - u[i].time
                    if how == "leave 72 h" and h <= 72 or how == "leave 24 h" and h <= 24 or how == "leave until they go" and k <= last:
                        s[o[k]] = 0
        out.append(s)
    return out


def hidden_order(t, rng, part=.5):
    o, i = list(range(len(t))), 0
    while i < len(t):
        j = i
        while j + 1 < len(t) and t[j + 1].time - t[j].time < 5:
            j += 1
        if j > i and rng.random() < part:
            o[i:j + 1] = o[i:j + 1][::-1]
        i = j + 1
    return o


def trial(trips, runs):
    idx = pieces(trips)
    plan = [("", 0, {}), ("", 0, dict(spread=2, hours=24, reach=20)), ("", 0, dict(spread=.5, hours=48, reach=60)), ("one species written", .5, {}), ("one species written", 1, {}), ("gaps in the notes", .3, {}), ("less written without birds", .4, {}),
            ("leave 72 h", .5, {}), ("leave 72 h", .33, {}), ("leave 72 h", .25, {}), ("leave until they go", .5, {}), ("leave until they go", 1, {}), ("leave 24 h", .5, {}), ("leave 24 h", 1, {})]
    print("made-up notes, %d runs each" % runs)
    for how, size, kind in plan:
        seen, there, V = {}, {}, []
        for r in range(runs):
            rng = np.random.default_rng([r, 7])
            v, there_v, res = verdict(trips, plant(trips, world(trips, rng, **kind), rng, how, size), idx, 200, r)[:3]
            seen[v] = seen.get(v, 0) + 1
            there[there_v] = there.get(there_v, 0) + 1
            V.append([res[c][0] for c in ("all", "clear", "with", "same", "near", "bird", "mirror")] + [(res["all"][2] - res["all"][1]) / 2])
        pc = lambda d: ", ".join(f"{k} {100 * x / runs:.0f}%" for k, x in sorted(d.items()))
        print(f"{how or 'no link'} {size} {kind or ''}\n   next 72 h: {pc(seen)}\n   arrival line: {pc(there)}")
        print("   mean missing: all %.2f clear %.2f with %.2f same %.2f near %.2f bird %.2f mirror %.2f, half-width of the 95%% range %.2f" % tuple(np.mean(V, 0)), flush=True)


def count(trips):
    idx = pieces(trips)
    notes = [[float(x.sperm > 0) for x in t] for t in trips]
    print("trips", len(trips), "lines", sum(map(len, trips)), "watched", sum(watched(t, i) for t in trips for i in range(len(t))))
    print("killer whale arrivals after two or more watched lines in 48 h", sum(trips[n][i].killer > 0 for n, i, *_ in idx))
    for kind in ("next", "same", "late", "mirror"):
        R = table(trips, notes, idx, kind)
        for c, name in ((1, "arrivals"), (0, "comparison")):
            q = R[R[:, 2] == c]
            print(f"{kind:7s}{name:11s} index lines", len({(a, b) for a, b in q[:, :2]}), "trips", len(set(q[:, 0])), "ships", len({trips[int(n)][0].ship for n in q[:, 0]}),
                  "lines scored", len(q), "without killer whales", int((q[:, 4] == 0).sum()), "within 20 km", int((q[:, 5] <= 20).sum()), "with a bird", int(q[:, 16].sum()))


if __name__ == "__main__":
    trips = load(sys.argv[2])
    if sys.argv[1] == "count":
        count(trips)
    elif sys.argv[1] == "trial":
        trial(trips, int(sys.argv[3]) if len(sys.argv) > 3 else 200)
    else:
        idx = pieces(trips)
        notes = [[float(x.sperm > 0) for x in t] for t in trips]
        v, there, r, out = verdict(trips, notes, idx, DRAWS)
        for c, a in out.items():
            print(f"{c:7s} arrivals {int(a[0, 2]):4d}  sperm whales noted {a[0, 0]:.3f}  expected {a[0, 1]:.3f}  missing {r[c][0]:+.2f} ({r[c][1]:+.2f} to {r[c][2]:+.2f}), 95% above {r[c][3]:+.2f}")
        print("VERDICT over the next 72 h:", v, "| at the arrival line:", there)
        import collections, datetime
        for name, of in (("ship", lambda t: t[0].ship), ("year", lambda t: datetime.datetime.fromtimestamp(t[0].time * 3600, datetime.timezone.utc).year), ("trip", lambda t: (t[0].ship, t[0].time))):
            arr = {(int(a), int(b)) for a, b in table(trips, notes, idx, "next")[:, :3][table(trips, notes, idx, "next")[:, 2] == 1][:, :2]}
            big, k = collections.Counter(of(trips[n]) for n, _ in arr).most_common(1)[0]
            v2, there2, r2, _ = verdict(trips, notes, [x for x in idx if of(trips[x[0]]) != big], DRAWS)
            print(f"without the {name} with most arrivals ({k} of {len(arr)}): missing {r2['all'][0]:+.2f} ({r2['all'][1]:+.2f} to {r2['all'][2]:+.2f}) {v2}; arrival line {r2['same'][0]:+.2f} ({r2['same'][1]:+.2f} to {r2['same'][2]:+.2f}) {there2}")

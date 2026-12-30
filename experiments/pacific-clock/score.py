"""Does the next Pacific coda repeat the type more than its own recording session, dealt in another order, would give?
check TIMES S02          structure, chance level and made-up studies; the real order is never used
score TIMES S02 DOMINICA the one score
Run with: uv run --no-project --with numpy python -I score.py ..."""
import csv, random, sys
from collections import Counter, defaultdict
from datetime import datetime
import numpy as np

PAUSE, NEAR, MINPAIRS, FLOOR, BOOT = 300, (1, 10), 20, .05, 10000
BINS = [(1, 2), (3, 5), (6, 10), (11, 20), (21, 60), (61, 300)]
IC = [f"ICI{i}" for i in range(1, 31)]

def pacific(times, table, days="main"):
    """day -> list of (second, type or None, clan, year)"""
    rows = {i: r for i, r in enumerate(csv.DictReader(open(table, encoding="utf-8-sig")), 1)}
    t = [dict(r) for r in csv.DictReader(open(times))]
    doubled = {r["time"][:10] for r in t if r["gaps"] == "doubled"}
    out = defaultdict(list)
    for r in t:
        day, y = r["time"][:10], int(r["time"][:4])
        if days == "main" and (day in doubled or y >= 2013 or r["note"] == "year differs"): continue
        if days == "doubled" and day not in doubled: continue
        if days == "coarse" and y < 2013: continue
        s = rows[int(r["row"])]
        sec = int((datetime.fromisoformat(r["time"]) - datetime(1980, 1, 1)).total_seconds())
        gaps = tuple(float(s[c]) for c in IC)
        out[day].append([sec, s["coda_type"] if s["coda_type"] != "#N/A" else None, s["clan_name"], y, int(s["nclicks"]), gaps])
    return {d: thin(v) for d, v in out.items()}

def thin(v):
    """leave out a second marking of one coda: same clicks (4 or more), within 2 s, every gap within 1 ms"""
    v = sorted(v, key=lambda c: c[0]); keep = []
    for c in v:
        if c[4] >= 4 and any(abs(c[0] - k[0]) <= 2 and k[4] == c[4] and max(abs(a - b) for a, b in zip(c[5], k[5])) <= .001 for k in keep[-30:]): continue
        keep.append(c)
    return [tuple(c[:4]) for c in keep]

def sessions(v, pause=PAUSE):
    out = [[]]
    for c in v:
        if out[-1] and c[0] - out[-1][-1][0] > pause: out.append([])
        out[-1].append(c)
    return out

def chance(types):
    n = len(types)
    return sum(k * (k - 1) for k in Counter(types).values()) / (n * (n - 1)) if n > 1 else None

def pairs(v, whole_day=False):
    """(wait, share of the same type, chance, session) for each step from one time stamp to the next.
    Calls of one second have no known order, so all pairs between the two stamps count, together one."""
    out, dayc = [], chance([c[1] for c in v if c[1]])
    for k, s in enumerate(sessions(v)):
        c = dayc if whole_day else chance([x[1] for x in s if x[1]])
        if c is None: continue
        g = defaultdict(list)
        for x in s: g[x[0]].append(x[1])
        st = sorted(g)
        for a, b in zip(st, st[1:]):
            A, B = [x for x in g[a] if x], [x for x in g[b] if x]
            if A and B: out.append((b - a, sum(x == y for x in A for y in B) / len(A) / len(B), c, k))
    return out

def day_values(data, lo, hi, least=MINPAIRS, **kw):
    out = {}
    for d, v in data.items():
        p = [q for q in pairs(v, **kw) if lo <= q[0] <= hi]
        if len(p) >= least: out[d] = (np.mean([q[1] for q in p]), np.mean([q[2] for q in p]), len(p))
    return out

def by_lag(v, lo, hi):
    """all pairs of one session, not only neighbours, lo to hi seconds apart: share of the same type, chance, pairs"""
    same = exp = n = 0
    for s in sessions(v):
        s = [c for c in s if c[1]]; c0 = chance([c[1] for c in s])
        if c0 is None: continue
        t = np.array([c[0] for c in s]); k = np.unique([c[1] for c in s], return_inverse=True)[1]
        d = t[None] - t[:, None]; m = (d >= lo) & (d <= hi); q = int(m.sum())
        same += int((m & (k[None] == k[:, None])).sum()); exp += c0 * q; n += q
    return (same / n, exp / n, n) if n else (0, 0, 0)

def fall(data, near=NEAR, far=(61, 300), least=20):
    out = {}
    for d, v in data.items():
        a, b = by_lag(v, *near), by_lag(v, *far)
        if min(a[2], b[2]) >= least: out[d] = (a[0] - a[1]) - (b[0] - b[1])
    return out

def band(x, seed=1):
    x = np.asarray(x, float); i = np.random.default_rng(seed).integers(0, len(x), (BOOT, len(x)))
    return np.percentile(x[i].mean(1), [2.5, 97.5])

def rule(days):
    """days: list of (excess, year). Mean of days at least FLOOR, low end above 0, and above 0 without any one year"""
    e = np.array([d[0] for d in days]); y = np.array([d[1] for d in days])
    return bool(e.mean() >= FLOOR and band(e)[0] > 0 and all(e[y != k].mean() > 0 for k in set(y)))

def deal(data, rng, stick, spread=0., scope="session"):
    """A made-up study on the real time stamps: types dealt anew inside the session (or day), then with chance p the
    next call copies the one before; p differs between days (mean stick, sd spread, cut at 0 and .95)."""
    out = {}
    for d, v in data.items():
        p = min(.95, max(0, rng.gauss(stick, spread))); new = []
        for s in (sessions(v) if scope == "session" else [v]):
            t = [c[1] for c in s]; rng.shuffle(t); last = None
            for c, k in zip(s, t):
                if last and k and rng.random() < p: k = last
                last = k or last; new.append((c[0], k) + c[2:])
        out[d] = new
    return out

def study(data): return [(a - b, int(d[:4])) for d, (a, b, n) in day_values(data, *NEAR).items()]
def kappa(v): a, b = np.mean([x[0] for x in v.values()]), np.mean([x[1] for x in v.values()]); return a, b, (a - b) / (1 - b)

def kappa_band(v):
    k = list(v.values()); o, c = np.array([x[0] for x in k]), np.array([x[1] for x in k])
    i = np.random.default_rng(1).integers(0, len(k), (BOOT, len(k))); a, b = o[i].mean(1), c[i].mean(1)
    return np.percentile((a - b) / (1 - b), [2.5, 97.5]), (a - b) / (1 - b)

def check(data):
    v = day_values(data, *NEAR)
    n = {d: x[2] for d, x in v.items()}; years = Counter(d[:4] for d in v)
    print("days in", len(data), "days with 20 pairs or more", len(v), "pairs", sum(n.values()), "largest day", max(n, key=n.get), max(n.values()))
    print("days by year", dict(years)); print("chance level, mean of days %.3f" % np.mean([x[1] for x in v.values()]))
    # question 4, on calls more than 60 s apart, which the score does not use
    rng = random.Random(4); L = []
    for d in v:
        dc = chance([c[1] for c in data[d] if c[1]])
        for s in sessions(data[d]):
            s = [c for c in s if c[1]]; c0 = chance([c[1] for c in s])
            for _ in range(min(200, len(s))):
                a, b = rng.choice(s), rng.choice(s)
                if abs(a[0] - b[0]) > 60: L.append((d, a[1] == b[1], c0, dc))
    y, c, dc = (np.array([l[i] for l in L], float) for i in (1, 2, 3))
    print("question 4: %d far pairs, squared loss: one number %.4f, day share %.4f, session share %.4f" % (len(L), ((y - y.mean()) ** 2).mean(), ((y - dc) ** 2).mean(), ((y - c) ** 2).mean()))
    for name, a in {"nothing, dealt inside the session": (0, 0), "nothing, dealt inside the day": (0, 0, "day"), "perfect, every call copies": (.95, 0), "real, 10 in 100 copy, uneven days": (.10, .15), "real, 20 in 100 copy, uneven days": (.20, .2)}.items():
        rng = random.Random(name); R = 200; got = []; e = []
        for _ in range(R): q = study(deal(data, rng, *a)); got.append(rule(q)); e.append(np.mean([z[0] for z in q]))
        print("  %-38s passes %5.1f%%, mean excess %+.3f" % (name, 100 * np.mean(got), np.mean(e)))
        g = [fall(deal(data, rng, *a)) for _ in range(40)]; print("      second question: passes %3.0f%% of 40, %d days, mean %+.3f" % (100 * np.mean([band(list(q.values()))[0] > 0 for q in g]), len(g[0]), np.mean([np.mean(list(q.values())) for q in g])))

def dominica(path, own):
    out = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if own and r["Focal"] not in ("1", "1.0"): continue
        t = r["guy_coda_type"].strip()
        if r["TsTo"]: out[r["Tag"]].append((int(float(r["TsTo"])), t if t and "NOISE" not in t.upper() else None, r["Unit"], 2015))
    return {k: sorted(v, key=lambda c: c[0]) for k, v in out.items()}

def show(name, v):
    if len(v) < 3: print(name, "too few days", len(v)); return
    a, b, k = kappa(v); e = [x[0] - x[1] for x in v.values()]; lo, hi = band(e); (kl, kh), _ = kappa_band(v)
    print("%-44s days %3d pairs %5d same %.3f chance %.3f excess %+.3f (%+.3f to %+.3f) part of the possible %.2f (%.2f to %.2f) days above 0: %d" % (name, len(v), sum(x[2] for x in v.values()), a, b, np.mean(e), lo, hi, k, kl, kh, sum(z > 0 for z in e)))

def score(times, table, dom):
    data = pacific(times, table); q = study(data); v = day_values(data, *NEAR)
    show("MAIN next call after 1-10 s", v); print("PASS" if rule(q) else "NOT PASSED")
    e = np.array([z[0] for z in q]); D = list(v)
    print("without one day: %.3f to %.3f" % (min(np.delete(e, i).mean() for i in range(len(e))), max(np.delete(e, i).mean() for i in range(len(e)))))
    for y in sorted({z[1] for z in q}): print("  without %d: %+.3f; %d alone: %+.3f (%d days)" % (y, np.mean([z[0] for z in q if z[1] != y]), y, np.mean([z[0] for z in q if z[1] == y]), sum(z[1] == y for z in q)))
    clan = {d: Counter(c[2] for c in data[d]).most_common(1)[0][0] for d in D}
    for c in sorted(set(clan.values())): print("  clan %-5s %+.3f (%d days); without it %+.3f" % (c, np.mean([v[d][0] - v[d][1] for d in D if clan[d] == c]), sum(clan[d] == c for d in D), np.mean([v[d][0] - v[d][1] for d in D if clan[d] != c])))
    show("chance from the whole day", day_values(data, *NEAR, whole_day=True))
    print("by wait, days with 5 pairs or more")
    for lo, hi in BINS: show("  next call after %d-%d s" % (lo, hi), day_values(data, lo, hi, least=5))
    f = fall(data); x = list(f.values()); print("SECOND, all pairs: excess at 1-10 s minus at 61-300 s, same days: %+.3f (%+.3f to %+.3f), %d days, %d above 0" % (np.mean(x), *band(x), len(x), sum(z > 0 for z in x)))
    for y in sorted({d[:4] for d in f}): print("  without %s: %+.3f" % (y, np.mean([f[d] for d in f if d[:4] != y])))
    for lo, hi in BINS: show("  all pairs %d-%d s apart" % (lo, hi), {d: z for d, z in ((d, by_lag(data[d], lo, hi)) for d in f) if z[2] >= 20})
    n1, n2 = Counter(r["time"][:10] for r in csv.DictReader(open(times))), Counter(r["date"] for r in csv.DictReader(open(table, encoding="utf-8-sig")))
    show("days where every call of ours has a time", {d: z for d, z in v.items() if n1[d] == n2[d]})
    show("days of 2013-14, stamps 9 s apart, 1-10 s", day_values(pacific(times, table, "coarse"), *NEAR))
    show("days with doubled gaps, 1-10 s", day_values(pacific(times, table, "doubled"), *NEAR))
    own, al = dominica(dom, True), dominica(dom, False)
    show("Dominica, wearer only, 1-10 s", day_values(own, *NEAR, least=10)); x = day_values(al, *NEAR)
    show("Dominica, all callers, 1-10 s", x)
    print("Dominica all callers by wait")
    for lo, hi in BINS: show("  next call after %d-%d s" % (lo, hi), day_values(al, lo, hi, least=5))
    d = kappa_band(v)[1] - np.random.default_rng(2).permutation(kappa_band(x)[1])
    print("AGREEMENT part of the possible, Pacific minus Dominica (all callers): %+.2f (%+.2f to %+.2f)" % (kappa(v)[2] - kappa(x)[2], *np.percentile(d, [2.5, 97.5])))
    w = csv.writer(open("days_score.csv", "w")); w.writerow(["day", "clan", "pairs", "same", "chance"])
    for d in D: w.writerow([d, clan[d], v[d][2], round(v[d][0], 4), round(v[d][1], 4)])

if __name__ == "__main__":
    if sys.argv[1] == "check": check(pacific(*sys.argv[2:4]))
    else: score(*sys.argv[2:5])

import sys, json, warnings
from collections import Counter, OrderedDict
from bisect import bisect_right
from math import sin, cos, pi
import numpy as np, rdata
warnings.filterwarnings("ignore")

ROOT = sys.argv[1].rstrip("/")
DATES = OrderedDict([("2005-07-18", ["sw05_199a", "sw05_199b", "sw05_199c"]), ("2017-07-01", ["sw17_182a", "sw17_182b"]),
                     ("2017-07-05", ["sw17_186a", "sw17_186b"]), ("2019-08-29", ["sw19_241a", "sw19_241b"]),
                     ("2019-09-02", ["sw19_244a", "sw19_245a"]), ("2019-09-12", ["sw19_254a", "sw19_255b", "sw19_255c"]),
                     ("2019-09-16", ["sw19_259a", "sw19_259b"])])
UNUSED = {"sw19_248a", "sw19_248b", "sw19_250a", "sw19_250b", "sw19_255d"}
GRID = [0, 1, 2, 3, 5, 8, 12]
NULL_DRAWS, PLANT_DRAWS = 2000, 500


def load():
    out = {}
    m = rdata.read_rda(ROOT + "/S148M/Manuscript_mtab_etab.Rd")["mtab"]
    s = rdata.read_rda(ROOT + "/S160W/Supplementary_data.Rdata")
    for f, tag, t, depth, base in (
            ("S148M", m.Tag_ID, m.Start_UTC, m.depth_first, (m.Session == "Baseline").values),
            ("S160W", s["mtab"].ind, s["mtab"].datetime, s["mtab"].depth_first, s["fitBool_baseline"])):
        tag = tag.astype(str).values
        for g in dict.fromkeys(tag):
            k = tag == g
            start = np.round(t.values[k].astype(float), 3)
            assert np.allclose(np.diff(start), 60, atol=2e-3) and np.isfinite(depth.values[k]).all()
            out[g] = dict(file=f, t0=start[0] / 60, n=int(k.sum()), depth=depth.values[k].astype(float),
                          base=np.asarray(base[k], bool))
    return out


def submergences(depth):
    """(first row, one past last row) of each deep run that follows a shallow row."""
    deep = np.r_[False, depth >= 20, False].astype(int)
    edge = np.diff(deep)
    return [(int(a), int(b)) for a, b in zip(np.where(edge == 1)[0], np.where(edge == -1)[0]) if a > 0]


class Caller:
    """All times in minutes; the row index of a time is floor(time - t0)."""
    def __init__(self, tag, k=0, days=0):
        depth, self.base = (np.roll(tag["depth"], k), np.roll(tag["base"], k)) if k else (tag["depth"], tag["base"])
        self.t0, self.n = tag["t0"] + 1440 * days, tag["n"]
        self.sub = submergences(depth)
        self.sub_start = [a for a, _ in self.sub]
        self.dives = [a for a, b in self.sub if b - a >= 10]

    def phase(self, u, coverage=True):
        x = u - self.t0 + 1e-6
        if coverage and not 0 <= x < self.n:
            return "A not covering u", None
        i, ref = bisect_right(self.sub_start, x) - 1, None
        while i >= 0:
            a, b = self.sub[i]
            if b - a >= 10 or x < b:
                ref = a
                break
            i -= 1
        if ref is None:
            return "no A reference", None
        j = bisect_right(self.dives, x - 10)
        known = self.dives[max(0, j - 4):j]
        if len(known) < 2:
            return "no A period", None
        gaps = sorted(q - p for p, q in zip(known, known[1:]))
        T = gaps[1] if len(gaps) == 3 else sum(gaps) / len(gaps)
        lag = x - 1e-6 - ref
        if lag > 1.5 * T:
            return "u - a > 1.5 T", None
        return 2 * pi * lag / T, ref


class Recipient:
    def __init__(self, tag):
        d = [a for a, b in submergences(tag["depth"]) if b - a >= 10]
        self.start = [tag["t0"] + x for x in d]
        self.C = [q - p for p, q in zip(d, d[1:])]
        self.base = [bool(tag["base"][p:q].all()) for p, q in zip(d, d[1:])]


def clock(C, n):
    w = sorted(C[max(0, n - 3):n])
    return w[1] if len(w) == 3 else (w[0] + w[1]) / 2


def cases(B, A, pull=None, baseline=True, coverage=True, why=None):
    """Rows (sin, cos, y) for one ordered pair; pull = planted minutes per cycle."""
    out, C = [], (list(B.C) if pull else B.C)
    u = B.start[0] if B.start else None
    for n in range(len(C)):
        if not pull:
            u = B.start[n]
        reason = None
        if n < 2 and not pull:
            reason = "n < 2"
        else:
            ph, ref = A.phase(u, coverage)
            if ref is None:
                reason = ph
            else:
                if pull:
                    C[n] = C[n] - pull * sin(ph)
                if n < 2:
                    reason = "n < 2"
                elif baseline and not B.base[n]:
                    reason = "B cycle not baseline"
                elif baseline and not A.base[ref]:
                    reason = "A reference not baseline"
        if reason is None:
            out.append((sin(ph), cos(ph), C[n] - clock(C, n)))
        if why is not None:
            why[reason or "eligible"] += 1
        if pull:
            u += C[n]
    return out


def held_out(x, g, drop=None):
    """Errors without and with phase; every date predicted from the others."""
    if drop is not None:
        x, g = x[g != drop], g[g != drop]
    X = np.c_[np.ones(len(x)), x[:, :2]]
    e0, e1 = np.empty(len(x)), np.empty(len(x))
    for d in np.unique(g):
        te, tr = g == d, g != d
        e0[te] = x[te, 2] - x[tr, 2].mean()
        e1[te] = x[te, 2] - X[te] @ np.linalg.lstsq(X[tr], x[tr, 2], rcond=None)[0]
    return e0, e1, g


def skill(x, g, drop=None):
    e0, e1, _ = held_out(x, g, drop)
    return 1 - (e1 @ e1) / (e0 @ e0)


tags = load()
recip = {g: Recipient(tags[g]) for d in DATES.values() for g in d}
real = {g: Caller(tags[g]) for g in recip}
PAIRS = [(i, a, b) for i, d in enumerate(DATES.values()) for a in d for b in d if a != b]


def gather(callers, **kw):
    x, g = [], []
    for i, a, b in PAIRS:
        c = cases(recip[b], callers[a], **kw)
        x += c
        g += [i] * len(c)
    return np.array(x).reshape(-1, 3), np.array(g)


names = list(DATES)
count = lambda g: dict(zip(names, np.bincount(g, minlength=7).tolist()))
why, pair_counts = Counter(), {}
for i, a, b in PAIRS:
    w = Counter()
    cases(recip[b], real[a], why=w)
    why += w
    pair_counts[f"{a}->{b}"] = dict(w)
x, g = gather(real)
print("tags: dives", {k: len(v.start) for k, v in recip.items()})
print("exclusions", dict(why))
print("eligible", len(x), count(g))
xn, gn = gather(real, coverage=False)
print("without coverage rule", len(xn), count(gn))
xa, ga = gather(real, baseline=False)
xb, gb = gather(real, baseline=False, coverage=False)
print("all rows", len(xa), count(ga), "| no coverage rule", len(xb))
if "--counts" in sys.argv:
    for k, v in pair_counts.items():
        print(k, v)
    sys.exit()

e0, e1, _ = held_out(x, g)
obs = skill(x, g)
table = {}
for i, d in enumerate(names):
    k = g == i
    table[d] = dict(cases=int(k.sum()), sse_without=float(e0[k] @ e0[k]), sse_with=float(e1[k] @ e1[k]),
                    mae_without=float(abs(e0[k]).mean()), mae_with=float(abs(e1[k]).mean()),
                    wins=int((abs(e1[k]) < abs(e0[k])).sum()), losses=int((abs(e1[k]) > abs(e0[k])).sum()),
                    skill=float(1 - (e1[k] @ e1[k]) / (e0[k] @ e0[k])))
    print(d, json.dumps(table[d]))
pooled = dict(skill=float(obs), sse_without=float(e0 @ e0), sse_with=float(e1 @ e1), mae_without=float(abs(e0).mean()),
              mae_with=float(abs(e1).mean()), wins=int((abs(e1) < abs(e0)).sum()), losses=int((abs(e1) > abs(e0)).sum()))
coef = np.linalg.lstsq(np.c_[np.ones(len(x)), x[:, :2]], x[:, 2], rcond=None)[0]
print("pooled", json.dumps(pooled), "all-case c,a,b", coef.tolist())

scoring = [i for i in range(7) if (g == i).sum() >= 8]
rng = np.random.default_rng(20261221)
rotated = lambda: {t: Caller(tags[t], int(rng.integers(30, tags[t]["n"] - 30 + 1))) for t in recip}
null, null_drop, null_n = [], {i: [] for i in scoring}, []
for _ in range(NULL_DRAWS):
    xx, gg = gather(rotated())
    null.append(skill(xx, gg)); null_n.append(len(xx))
    for i in scoring:
        null_drop[i].append(skill(xx, gg, i))
null = np.array(null)
p = (1 + (null >= obs).sum()) / (NULL_DRAWS + 1)
q95 = float(np.percentile(null, 95))
print("null: mean", null.mean(), "5/50/95", np.percentile(null, [5, 50, 95]).tolist(), "p", p, "mean cases", np.mean(null_n))
drops = {}
for i in scoring:
    s = skill(x, g, i)
    drops[names[i]] = dict(skill=float(s), p=float((1 + (np.array(null_drop[i]) >= s).sum()) / (NULL_DRAWS + 1)))
print("drop one scoring date", json.dumps(drops))

sx, sg, stranger_pairs = [], [], 0
for i, d in enumerate(DATES.values()):
    for b in d:
        for a, A in tags.items():
            if a in UNUSED or A["file"] != tags[b]["file"] or abs(A["t0"] - tags[b]["t0"]) < 2880:
                continue
            c = cases(recip[b], Caller(A, days=round((tags[b]["t0"] - A["t0"]) / 1440)))
            stranger_pairs += 1
            sx += c
            sg += [i] * len(c)
sx, sg = np.array(sx), np.array(sg)
stranger = float(skill(sx, sg))
print("strangers", stranger_pairs, "pairs", len(sx), count(sg), "skill", stranger)

planted = {}
for k in GRID:
    s = np.array([skill(*gather(rotated(), pull=k)) for _ in range(PLANT_DRAWS)])
    planted[k] = dict(mean=float(s.mean()), p5=float(np.percentile(s, 5)), detection=float((s > q95).mean()))
    print("planted", k, planted[k])
k_up = None
for k in reversed(GRID):
    if obs >= planted[k]["p5"]:
        break
    k_up = k
limit = 3 if planted[3]["detection"] >= .8 else next((k for k in GRID if planted[k]["detection"] >= .8), None)

positive = [names[i] for i in scoring if table[names[i]]["skill"] > 0]
supported = (obs > 0 and p <= .01 and len(scoring) >= 4 and len(positive) >= 2 / 3 * len(scoring)
             and all(v["skill"] > 0 and v["p"] <= .05 for v in drops.values()) and stranger < q95)
refuted = limit is not None and k_up is not None and k_up <= limit
verdict = "supported or holds" if supported else "fails" if refuted else "inconclusive"
print("scoring dates", [names[i] for i in scoring], "positive", positive, "k_up", k_up, "limit", limit, "VERDICT", verdict)

all_rows = float(skill(xa, ga))
no2005 = float(skill(x, g, 0))
print("secondary: all rows", all_rows, "without 2005", no2005)
json.dump(dict(
    counts=dict(eligible=len(x), eligible_by_date=count(g), b_cycles_by_reason=dict(why), by_pair=pair_counts,
                eligible_without_coverage_rule=len(xn), by_date_without_coverage_rule=count(gn), all_rows=len(xa),
                all_rows_by_date=count(ga), all_rows_without_coverage_rule=len(xb),
                dives={k: len(v.start) for k, v in recip.items()}, scoring_dates=len(scoring),
                positive_scoring_dates=len(positive), stranger_pairs=stranger_pairs, stranger_cases=len(sx)),
    scores=dict(pooled=pooled, by_date=table, coefficients_all_cases=dict(zip("cab", coef.tolist())),
                null=dict(p=float(p), mean=float(null.mean()), p95=q95, draws=NULL_DRAWS), drop_one_date=drops,
                stranger_skill=stranger, planted=planted, k_up=k_up, sensitivity_limit=limit,
                all_rows_skill=all_rows, without_2005_skill=no2005),
    verdict=verdict, verdict_reason="", blocked=None, saw_published_result=False), open("result.json", "w"), indent=1)

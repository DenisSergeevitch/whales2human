"""Corrections asked for in review of #4403, written after the score. The rules of plan.md stay, except where a line says so.
Usage: uv run --no-project --with numpy --with pandas --with openpyxl python -I review.py ETP.xlsx pacific_coda_data.csv S19A.csv times.csv"""
import csv, importlib.util, os, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
import numpy as np, pandas as pd

spec = importlib.util.spec_from_file_location("score", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
ETP, S02, S19A, TIMES = sys.argv[1:5]
DRAWS = 10000
MONTH = {"מרץ": "03", "מאי": "05"}                          # two Hebrew month names in the Date column of S19A
mean = lambda x: float(np.mean(x))

def thin_decimal(v):
    """the plan's rule for a second marking, with gaps compared in whole microseconds, so that exactly 1 ms counts as within 1 ms"""
    keep = []
    for c in sorted(v, key=lambda c: c[0]):
        if c[4] >= 4 and any(abs(c[0] - k[0]) <= 2 and k[4] == c[4] and max(abs(round(a * 1e6) - round(b * 1e6)) for a, b in zip(c[5], k[5])) <= 1000 for k in keep[-30:]): continue
        keep.append(c)
    return [tuple(c[:4]) for c in keep]

def line(name, days):
    """days: {day: (same, chance, steps)}"""
    e = [a - b for a, b, _ in days.values()]; lo, hi = S.band(e)
    print("%-46s same %.4f chance %.4f excess %+.4f (%+.3f to %+.3f), %d days, %d steps, above 0 on %d" % (name, mean([v[0] for v in days.values()]), mean([v[1] for v in days.values()]), mean(e), lo, hi, len(e), sum(v[2] for v in days.values()), sum(x > 0 for x in e)))

print("1. TIES OF EXACTLY 1 ms")
binary = S.pacific(TIMES, S02); line("as scored, binary subtraction", S.day_values(binary, 1, 10))
S.thin = thin_decimal
data = S.pacific(TIMES, S02); main = S.day_values(data, 1, 10); line("whole microseconds, used from here on", main)
print("calls kept: %d by binary subtraction, %d by whole microseconds" % (sum(len(v) for v in binary.values()), sum(len(v) for v in data.values())))

print("\n2. DAYS THAT FOLLOW EACH OTHER DRAWN TOGETHER")
ds = sorted(main); runs = [[ds[0]]]
for a, b in zip(ds, ds[1:]):
    if date.fromisoformat(b) - date.fromisoformat(a) == timedelta(1): runs[-1].append(b)
    else: runs.append([b])
g = np.random.default_rng(1); e = {d: main[d][0] - main[d][1] for d in ds}
B = [mean([e[d] for i in g.integers(0, len(runs), len(runs)) for d in runs[i]]) for _ in range(DRAWS)]
print("58 days are %d runs of days in a row: %+.4f (%+.3f to %+.3f)" % (len(runs), mean(list(e.values())), *np.percentile(B, [2.5, 97.5])))

print("\n3. LOCAL COMPARISON: two typed calls drawn without replacement from the same session, at most w s from the middle of the step")
def local(v, w):
    out = []
    for s in S.sessions(v):
        typed = [c for c in s if c[1]]
        if S.chance([c[1] for c in typed]) is None: continue
        g = defaultdict(list)
        for c in s: g[c[0]].append(c[1])
        st = sorted(g)
        for a, b in zip(st, st[1:]):
            A, C = [x for x in g[a] if x], [x for x in g[b] if x]
            if not (1 <= b - a <= 10 and A and C): continue
            m = (a + b) / 2
            out.append((sum(x == y for x in A for y in C) / len(A) / len(C), S.chance([c[1] for c in typed if abs(c[0] - m) <= w])))
    return out
line("whole session (planned)", main)
for w in (300, 120, 60, 30, 20):
    x = {d: local(data[d], w) for d in main}
    line("within %d s" % w, {d: (mean([q[0] for q in v]), mean([q[1] for q in v]), len(v)) for d, v in x.items()})

print("\n4. BY WAIT, with the least number of steps a day needs. The plan names 20 for the main score only; score.txt used 5 for this table")
for least in (5, 20):
    for lo, hi in S.BINS:
        v = S.day_values(data, lo, hi, least=least)
        if len(v) >= 3: line("  at least %2d steps, %d-%d s" % (least, lo, hi), v)
        else: print("   at least %2d steps, %d-%d s: %d days, too few" % (least, lo, hi, len(v)))

print("\n5. DOMINICA, ALL CALLERS: tags of one date are views of the same calls")
day = {}
for r in csv.DictReader(open(S19A, encoding="utf-8-sig")):
    d, m, y = r["Date"].split("-"); day.setdefault(r["Tag"], set()).add("-".join((y, MONTH.get(m, m), d)))
assert all(len(v) == 1 for v in day.values()); day = {k: min(v) for k, v in day.items()}
tags = S.day_values(S.dominica(S19A, False), 1, 10); by = defaultdict(list)
for t in tags: by[day[t]].append(t)
print("%d tags, %d dates, %d dates with more than one tag" % (len(tags), len(by), sum(len(v) > 1 for v in by.values())))
views = {"each tag alone (as scored, wrong unit)": tags,
         "tags averaged inside each date": {d: (mean([tags[t][0] for t in v]), mean([tags[t][1] for t in v]), sum(tags[t][2] for t in v)) for d, v in by.items()},
         "one view: the tag with most steps on each date": {d: tags[max(v, key=lambda t: tags[t][2])] for d, v in by.items()}}
def part(v, i): o, c = np.array([x[0] for x in v])[i].mean(-1), np.array([x[1] for x in v])[i].mean(-1); return (o - c) / (1 - c)
P = list(main.values()); kp = part(P, np.arange(len(P)))
for name, v in views.items():
    line(name, v); D = list(v.values()); g = np.random.default_rng(3); kd = part(D, np.arange(len(D)))
    z = part(P, g.integers(0, len(P), (DRAWS, len(P)))) - part(D, g.integers(0, len(D), (DRAWS, len(D))))
    print("    part of the possible excess: Pacific %.3f, Dominica %.3f, difference %+.3f (%+.3f to %+.3f)" % (kp, kd, kp - kd, *np.percentile(z, [2.5, 97.5])))

print("\n6. TIME RUNNING BACK, two orders of rows. A pair counts when both rows stand next to each other in the order named and carry the same date in the time stamp")
x = pd.read_excel(ETP); x.columns = [str(c).strip() for c in x.columns]
x["t"] = x.FullDateTime.map(lambda v: pd.to_datetime(v, format="%m/%d/%Y %H:%M:%S") if isinstance(v, str) else pd.Timestamp(v))
def back(t):
    t = list(t); b = [a.date() for a, c in zip(t, t[1:]) if a.date() == c.date() and c < a]; return len(b), len(set(b)), sum(a.date() == c.date() for a, c in zip(t, t[1:])), len({a.date() for a in t})
print("S20, all %d rows in its own order: %d times on %d days, of %d pairs on %d days" % (len(x), *back(x.t)))
t = pd.read_csv(TIMES, keep_default_na=False); t["t"] = pd.to_datetime(t.time)
print("S02, the %d matched rows in the order of S02 (times.csv), rows without a time skipped: %d times on %d days, of %d pairs on %d days" % (len(t), *back(t.t)))
u = [(a, c) for a, c, i, j in zip(t.t, t.t[1:], t.row, t.row[1:]) if j == i + 1 and a.date() == c.date()]
print("  the same, only rows with neighbouring numbers in S02: %d times on %d days, of %d pairs" % (sum(c < a for a, c in u), len({a.date() for a, c in u if c < a}), len(u)))

print("\n7. ROWS OF S02 WITHOUT A TIME")
r = pd.read_csv(S02, encoding="utf-8-sig", keep_default_na=False, low_memory=False); r["row"] = range(1, len(r) + 1)
r["has"] = r.row.isin(t.row); k = r.groupby("date").has.agg(["size", "sum"])
print("%d of %d rows; on %d of %d days no row has a time (%d rows), on %d some have (%d rows without), on %d all have" % ((~r.has).sum(), len(r), (k["sum"] == 0).sum(), len(k), k[k["sum"] == 0]["size"].sum(), ((k["sum"] > 0) & (k["sum"] < k["size"])).sum(), (k["size"] - k["sum"])[k["sum"] > 0].sum(), (k["sum"] == k["size"]).sum()))
y = r.groupby(r.date.str[:4]).has.agg(["size", "sum"]); print("year: rows without a time / rows", ", ".join("%s %d/%d" % (i, a - b, a) for i, a, b in zip(y.index, y["size"], y["sum"])))
print("time stamps between 6 and 18 h: %.3f" % t.t.dt.hour.between(6, 17).mean())

print("\n8. ANOTHER JOIN, coda numbers not used: same date, clicks and all gaps to 1.5 ms (or twice them, to 5.5 ms), only where unique on both sides")
IC = ["ICI%d" % i for i in range(1, 12)]; x["d"] = x.t.dt.strftime("%Y-%m-%d")
A = x[IC].apply(pd.to_numeric, errors="coerce").fillna(0).to_numpy(float); C = r[IC].apply(pd.to_numeric).to_numpy(float); hit = []
ri = r.groupby(["date", "nclicks"]).indices
for (d, n), i in x.groupby(["d", "NumClicks"]).indices.items():
    j = ri.get((d, n), ri.get((d, str(n))))
    if j is None: continue
    m = (np.abs(A[i][:, None] - C[j][None]).max(2) <= .0015) | (np.abs(A[i][:, None] - 2 * C[j][None]).max(2) <= .0055)
    for a, b in zip(*np.where(m & (m.sum(1) == 1)[:, None] & (m.sum(0) == 1)[None])): hit.append((j[b] + 1, x.t.iloc[i[a]]))
w = dict(zip(t.row, t.t)); print("%d rows found, %d of them with the time given in times.csv, %d not in times.csv, %d with another time" % (len(hit), sum(w.get(a) == b for a, b in hit), sum(a not in w for a, _ in hit), sum(a in w and w[a] != b for a, b in hit)))
print("the others:", [(int(a), str(b), str(w.get(a))) for a, b in hit if w.get(a) != b])

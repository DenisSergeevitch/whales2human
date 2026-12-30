"""The main numbers of nine older studies that score inside (date, group, type, clicks) with 10 codas or more. python3 older.py FOLDER OUT.csv
Values of one date are averaged first. Published numbers were typed from the pages."""
import collections, csv, math, sys
import numpy as np
import engine as E, tables as T

BAD = {"", "NA", "#N/A", "N/A", "NAN"}
PUBLISHED = {(3513, "S02"): .0092, (3513, "S782M"): .2925, (3513, "S01"): -.1076, (3513, "S19A"): -.0895, (4080, "S02"): .2137, (4080, "S782M"): .3750, (4080, "S01"): .1289, (4080, "S19A"): .1293,
             (4081, "S02"): -.0071, (4081, "S782M"): .0484, (4081, "S01"): .0098, (4081, "S19A"): .0011, (4082, "S02"): .0389, (4082, "S782M"): .1352, (4082, "S01"): -.0081, (4082, "S19A"): -.0073,
             (4083, "S02"): -.0055, (4083, "S782M"): .1039, (4083, "S01"): -.1506, (4083, "S19A"): -.1349, (3635, "S19A"): .0441, (4077, "S19A"): .0708, (2466, "S03"): -.0851, (2459, "S02"): -.2553, (2459, "S782M"): -.1674, (2459, "S01"): .0459, (2459, "S19A"): .1510}
WHAT = {3513: ("last gap / mean of the others, even codas", ""), 4080: ("longest gap is the first or the last, share minus 2/m, even codas", ""), 4081: ("gap 1 / gap 2, even codas", ""), 4082: ("last gap / gap before, even codas", ""),
        4083: ("mean step of the inner gaps, even codas", ""), 3635: ("duration", "mean IPI"), 4077: ("duration", "SD / mean of IPI"), 2466: ("mean ln gap", "first peak"), 2459: ("mean ln gap", "SD of ln gaps")}


def exact(r, m):
    g = [T.number(r.get(f"ICI{k}")) for k in range(1, m + 1)]; return tuple(g) if all(v is not None and v > 0 for v in g) else None


def load(folder):
    out = {}
    for t, day, kind, group, n in (("S02", "date", "coda_type", "clan_name", "nclicks"), ("S782M", "date", "codatype", "loc", "nclicks"), ("S01", "Date", "CodaType", "Unit", "nClicks")):
        L = []
        for _, r in T.raw(t, folder):
            m = int(T.number(r[n]) or 0) - 1; c = r[kind].strip(); d = r[day].strip().replace("-", "/") if t == "S01" else r[day].strip()
            if t == "S782M" and r["codacontam"].strip().lower() != "clean": continue
            if not d or not c or m < 2 or not (g := exact(r, m)): continue
            L.append((d, (r[group].strip() if r[group].strip() not in BAD else r.get("loc", "").strip()), r.get("grpvar", r[group]).strip(), c, g))
        out[t] = L
    dates = {r["codaNUM2018"].strip(): T.day(r["Date"]) for _, r in T.raw("S01", folder) if r["codaNUM2018"].strip() and T.day(r["Date"])}; S = []
    for _, r in T.raw("S19A", folder):
        m = int(T.number(r["nClicks"]) or 0) - 1
        if r["Focal"].strip() in ("1", "1.0") and r["guy_coda_type"].strip() and m >= 2 and (g := exact(r, m)): S.append([dates.get(r["codaNUM2018"].strip()), r["Tag"].strip(), r["guy_coda_type"].strip(), g, [T.number(r.get(f"IPI{k}")) for k in range(1, min(m + 1, 40) + 1)]])
    out["S19A"] = S; return out


def wearer(S, keep):
    """One tag, one date; codas that another tag of the date has within 2 ms are out on both sides. keep: which pulses count, None if the coda does not"""
    R = [(d, t, c, g, v) for d, t, c, g, i in S if (v := keep(i)) is not None]; usual = collections.defaultdict(collections.Counter)
    for d, t, *_ in R: usual[t][d] += d is not None
    R = [(d or usual[t].most_common(1)[0][0], t, c, g, v) for d, t, c, g, v in R]; by = collections.defaultdict(list); twice = set()
    for i, r in enumerate(R): by[r[0], len(r[3])].append(i)
    for q in by.values():
        for a, i in enumerate(q):
            for j in q[a + 1:]:
                if R[i][1] != R[j][1] and max(abs(x - y) for x, y in zip(R[i][3], R[j][3])) <= .002: twice |= {i, j}
    return [r for i, r in enumerate(R) if i not in twice]


def cells(rows, score, least=10, middle=False, clicks=True):
    """rows: (date, group, type, gaps, extra). score(list of (gaps, extra)) or None. middle: average the types of a tag first"""
    c = collections.defaultdict(list); D = collections.defaultdict(lambda: collections.defaultdict(list))
    for d, g, k, x, e in rows: c[d, g, k, len(x) if clicks else 0].append((x, e))
    for (d, g, *_), v in c.items():
        if len(v) >= least and (s := score(v)) is not None and not math.isnan(s): D[d][g if middle else 0].append(s)
    m = [np.mean([np.mean(v) for v in q.values()]) for q in D.values()]; return len(m), float(np.mean(m))


def even(f, least):
    def s(v):
        G = np.array([x for x, _ in v]).T
        if len(G) < least or G.mean(1).max() / G.mean(1).min() > 1.5: return None
        return float(np.mean(f(G)))
    return s


LEVEL = {3513: even(lambda G: np.log(G[-1] / G[:-1].mean(0)), 3), 4080: even(lambda G: np.isin(G.argmax(0), (0, len(G) - 1)) - 2 / len(G), 4), 4081: even(lambda G: np.log(G[0] / G[1]), 3),
         4082: even(lambda G: np.log(G[-1] / G[-2]), 4), 4083: even(lambda G: np.log(G[-2] / G[1]) / (len(G) - 3), 4)}
link = lambda f: lambda v: float(E.rho(*np.array([f(*x) for x in v]).T))


def main(folder):
    L = load(folder); out = {}
    for t in ("S02", "S782M", "S01"):
        for n, f in LEVEL.items(): out[n, t] = cells([(d, q if n == 3513 else g, c, x, 0) for d, g, q, c, x in L[t]], f)
        out[2459, t] = cells([(d, 0, c, x, 0) for d, g, q, c, x in L[t] if 3 <= len(x) <= 39 and min(x) > 0.005 and c.upper() not in BAD and "NOISE" not in c.upper()], link(lambda x, _: (round(np.log(x).mean(), 12), round(np.log(x).std(ddof=1), 12))), clicks=False)
    every = wearer(L["S19A"], lambda i: 0)
    for n, f in LEVEL.items(): out[n, "S19A"] = cells(every, f)
    pulse = lambda low, high, least: lambda i: None if len(v := [x for x in i if x is not None and x > 0 and low <= x <= high]) < least else v
    out[3635, "S19A"] = cells(wearer(L["S19A"], pulse(0, 1e9, 1)), link(lambda x, i: (math.log(sum(x)), sum(i) / len(i))), middle=True)
    out[4077, "S19A"] = cells(wearer(L["S19A"], pulse(2, 9, 3)), link(lambda x, i: (math.log(sum(x)), np.std(i, ddof=1) / np.mean(i))), middle=True)
    first = []; seen = collections.defaultdict(list)                              # 2459: a shared coda stays on the first tag by name, the date is the tag without its last letter
    for _, t, c, g, _ in sorted(L["S19A"], key=lambda r: r[1]):
        if t == "sw133b" or not 3 <= len(g) <= 39 or min(g) <= .005 or "NOISE" in c.upper(): continue
        if not any(u != t and max(abs(a - b) for a, b in zip(g, h)) <= .002 for u, h in seen[t[:-1], len(g)]): first.append((t[:-1], t, c, g, 0))
        seen[t[:-1], len(g)].append((t, g))
    out[2459, "S19A"] = cells(first, link(lambda x, _: (round(np.log(x).mean(), 12), round(np.log(x).std(ddof=1), 12))), clicks=False)
    R = []
    for _, r in T.raw("S03", folder):
        g = T.gaps(r, 25); a = T.number(r["mean_pk1"])
        if len(g) >= 2 and a is not None and T.number(r["mismatchpct"]) is not None and r["date"].strip() and min(g) > .005: R.append((r["date"], 0, 0, g, a))
    out[2466, "S03"] = cells(R, link(lambda x, a: (round(np.log(x).mean(), 12), a)), 8); return out


if __name__ == "__main__":
    got = main(sys.argv[1]); w = csv.writer(open(sys.argv[2], "w", newline=""), lineterminator="\n"); w.writerow("pr table rows filter score measure_a measure_b published_dates published ours_dates ours difference".split()); ok = 0
    for (n, t), p in sorted(PUBLISHED.items()):
        k, m = got.get((n, t), (0, float("nan"))); ok += abs(m - p) <= .005; a, b = WHAT[n]; w.writerow([n, t, "older cells", "date, group, type, clicks", "rho" if b else "level", a, b, "", p, k, round(m, 4), round(m - p, 4)])
        if not abs(m - p) <= .005: print("DIFFERS", n, t, "published", p, "ours", k, round(m, 4))
    print(ok, "of", len(PUBLISHED), "within .005")

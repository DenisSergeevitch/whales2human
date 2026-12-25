"""Reviewer's own count, written from the words of plan.md; imports nothing from the author's programs.
Usage: check.py Haifa_annotations.csv DominicaCodas.csv REMOTE_DIR S19A.csv DEPTH_DIR [MORE_DEPTH_DIRS]"""
import collections, csv, pathlib, re, sys
import numpy as np
import xlrd
from scipy.io import loadmat

C = collections.Counter
quick = lambda g: len(g) > 3 and g[0] + g[1] + g[2] + g[3] < .5
five = lambda g: len(g) == 4 and sum(g) < .5 and max(g) / min(g) <= 2.5
SIGNS = (("quick even five", five), ("quick start", quick))
BEFORE, AFTER = [277, 278, 279, 280, 281, 282, 283, 285, 286], [290, 291, 292, 293, 294]
rng = np.random.default_rng(99)


def boot(k, n, draws=20000):
    k, n = np.array(k, float), np.array(n, float)
    i = rng.integers(0, len(k), (draws, len(k)))
    return np.percentile(k[i].sum(1) / n[i].sum(1), [2.5, 97.5])


print("A. Birth, rows and votes")
raw, bad, dup = collections.defaultdict(list), 0, 0
for r in csv.DictReader(open(sys.argv[1])):
    x = [0. if (r[f"ICI{i}"] or "NaN") == "NaN" else float(r[f"ICI{i}"]) for i in range(1, 40)]
    g = []
    while len(g) < 39 and x[len(g)] > 0:
        g.append(x[len(g)])
    if any(x[len(g):]):
        bad += 1
    else:
        raw[int(r["Recording"].split("-")[1])].append((float(r["TfS"]), g))
print(sum(map(len, raw.values())), "rows kept,", bad, "broken")
rows = []
for rec, v in raw.items():
    clicks = [s + np.concatenate([[0], np.cumsum(g)]) for s, g in v]
    everything = np.sort(np.concatenate(clicks))
    for (s, g), c in zip(v, clicks):
        if len(g) > 3:
            around = np.sum((everything >= c[0] - .3) & (everything <= c[-1] + .3))
            rows.append((rec, int(s // 300), g, around == len(c), s))
for name, f in SIGNS:
    for label, keep in (("all", lambda r: True), ("alone", lambda r: r[3])):
        v = [r for r in rows if r[0] in BEFORE and keep(r)]
        for unit, key in (("5-min pieces", lambda r: r[:2]), ("whole recordings", lambda r: r[0])):
            n, k = C(map(key, v)), C(key(r) for r in v if f(r[2]))
            lo, hi = boot([k[b] for b in n], list(n.values()))
            print(f"  {name}, {label}: {sum(k.values())}/{len(v)} = {sum(k.values()) / len(v):.2%}; {len(n)} {unit}: {lo:.2%} to {hi:.2%}")
    v = [r for r in rows if r[0] in BEFORE]
    out = [np.mean([f(r[2]) for r in v if r[0] != q]) for q in BEFORE]
    print(f"  {name}, leaving one recording out: {min(out):.2%} to {max(out):.2%}")
    for label, keys in (("after", AFTER), ("287", [287]), ("288-289", [288, 289])):
        w = [f(r[2]) for r in rows if r[0] in keys]
        print(f"  {name}, {label}: {sum(w)}/{len(w)}")

print("B. What the quick starts at the birth are, before the first feeding dive")
v = [r for r in rows if r[0] in BEFORE]
q = [r for r in v if quick(r[2])]
band = lambda g: "5" if len(g) == 4 else "6-10" if len(g) < 10 else "11-13" if len(g) < 13 else "14 or more"
print("  by clicks:", dict(C(band(r[2]) for r in q)), "; all calls:", dict(C(band(r[2]) for r in v)))
for m, w in ((13, "without calls of 14 clicks or more (the paper's 'coda creaks')"), (10, "without calls of more than 10 clicks")):
    a = [r for r in v if len(r[2]) + 1 <= m]
    n, k = C(r[:2] for r in a), C(r[:2] for r in a if quick(r[2]))
    print(f"  {w}: {sum(k.values())}/{len(a)} = {sum(k.values()) / len(a):.2%}, range", " to ".join(f"{x:.2%}" for x in boot([k[b] for b in n], list(n.values()))))

print("C. Unit A on other days, quick even five / quick start / calls")
day = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    if r["Unit"] == "A" and int(r["Date"][-4:]) <= 2010 and int(r["nClicks"]) > 4:
        day[r["Date"]].append([float(r[f"ICI{i}"]) for i in range(1, min(10, int(r["nClicks"])))])
REC = {"070": "03-01", "086": "03-02", "104": "03-03", "109": "03-04", "116": "03-04", "131": "03-05", "157": "03-07", "184": "03-10", "192": "03-10"}
for n, d in REC.items():
    s = xlrd.open_workbook(f"{sys.argv[3]}/CETI23-{n}.xls").sheet_by_index(0)
    for i in range(s.nrows):
        t = []
        for x in s.row_values(i):
            try:
                t.append(float(x))
            except ValueError:
                pass
        t = np.unique(t)
        if len(t) > 4:
            day["2023-" + d].append(list(np.diff(t)))
for d, v in day.items():
    print(f"  {d}: {sum(map(five, v))} / {sum(map(quick, v))} / {len(v)}")
a = [g for v in day.values() for g in v]
print(f"  together {sum(map(five, a))} / {sum(map(quick, a))} / {len(a)}")
big = {d: v for d, v in day.items() if len(v) >= 10}
low = [d for d, v in big.items() if np.mean([five(g) for g in v]) <= 25 / 2326]
print(f"  days of ten calls or more: {len(big)}, as low as the birth {len(low)}: a day of unknown behaviour gives a BELOW-like share with chance {len(low) / len(big):.0%}")

print("D. Tags: way down as on the page of T-1947 (nose over 45 degrees down, sinking faster than 0.5 m/s over 20 s)")
off = {}
for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv")):
    off["sw" + r["tag"].split("_")[1]] = float(r["off_whale_s"] or 1e9)
calls = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[4])):
    n = int(float(r["nClicks"]))
    if r["Focal"] == "1.0" and float(r["TsTo"]) <= off.get(r["Tag"], 1e9):
        calls[r["Tag"]].append(dict(t=float(r["TsTo"]), g=[float(r[f"ICI{i}"]) for i in range(1, min(n, 40))], type=r["guy_coda_type"], who=r["Name"], date=r["Date"]))
tags = sorted(calls)
for x in tags:                      # a call credited to both wearers of one day is left out on both
    for y in tags:
        if x < y and x[:5] == y[:5]:
            m = [(b["t"] - a["t"], a, b) for a in calls[x] for b in calls[y] if len(a["g"]) == len(b["g"]) and all(abs(i - j) < .003 for i, j in zip(a["g"][:4], b["g"][:4]))]
            if len(m) > 2:
                mode = max((d for d, *_ in m), key=lambda d: sum(abs(d - e) < 3 for e, *_ in m))
                near = [e for e in m if abs(e[0] - mode) < 3]
                if len(near) > 2:
                    for _, a, b in near:
                        a["twice"] = b["twice"] = True
files = {"sw" + re.search(r"_(\d+[a-c])", p.name)[1]: p for d in sys.argv[5:] for p in pathlib.Path(d).glob("*.mat")}
T = []
for tag, v in calls.items():
    if tag not in files:
        continue
    m = loadmat(files[tag], variable_names=["p", "pitch", "fs"])
    fs, p, tilt = float(m["fs"].ravel()[0]), np.nan_to_num(m["p"].ravel().astype(float)), np.nan_to_num(m["pitch"].ravel())
    for c in v:
        i, w = int(c["t"] * fs), int(10 * fs)
        if c.get("twice") or len(c["g"]) < 4 or i < w or i + w >= len(p):
            continue
        c["down"] = np.degrees(np.median(tilt[i - w:i + w])) < -45 and (p[i + w] - p[i - w]) / 20 > .5
        c["z"], c["tag"] = float(np.median(p[max(0, i - int(.5 * fs)):i + 1])), tag
        after = p[i:i + int(120 * fs)]
        c["deeper"] = bool((after > 10).any())
        T.append(c)
for name, f in (("going down", lambda c: c["down"]), ("not going down, below 10 m", lambda c: not c["down"] and c["z"] > 10), ("not going down, 10 m or shallower", lambda c: not c["down"] and c["z"] <= 10), ("all", lambda c: True)):
    v = [c for c in T if f(c)]
    print(f"  {name}: {len(v)} calls, quick start {sum(quick(c['g']) for c in v)}, quick even five {sum(five(c['g']) for c in v)}")

print("E. What the quick starts at 10 m or shallower on the tags are")
top = [c for c in T if not c["down"] and c["z"] <= 10]
q = [c for c in top if quick(c["g"])]
print("  by type:", C(c["type"] for c in q).most_common())
print("  by clicks:", dict(C(band(c["g"]) for c in q)))
print("  by whale:", {w: f"{n}/{sum(c['who'] == w for c in top)}" for w, n in C(c["who"] for c in q).most_common()})
print("  by tag:", {w: f"{n}/{sum(c['tag'] == w for c in top)}" for w, n in C(c["tag"] for c in q).most_common()})
print("  dates with such calls:", len({c["date"] for c in q}), "of", len({c["date"] for c in top}))
w = [c for c in top if c["tag"] != "sw061b"]
print(f"  without the tag of ATWOOD (sw061b): {sum(quick(c['g']) for c in w)}/{len(w)}")
n, k = C(c["tag"] for c in top), C(c["tag"] for c in q)
print("  share", f"{len(q) / len(top):.1%}, range from drawing whole tags", " to ".join(f"{x:.1%}" for x in boot([k[t] for t in n], list(n.values()))), f"({len(n)} tags)")
print("  the wearer goes deeper than 10 m within two minutes after", sum(c["deeper"] for c in q), "of", len(q), "quick and", sum(c["deeper"] and not quick(c["g"]) for c in top), "of", len(top) - len(q), "slower starts")
for label, v in (("10i", [c for c in T if c["type"] == "10i"]), ("all quick starts but 10i", [c for c in T if quick(c["g"]) and c["type"] != "10i"])):
    print(f"  {label}: going down {sum(c['down'] for c in v)}, not going down below 10 m {sum(not c['down'] and c['z'] > 10 for c in v)}, 10 m or shallower {sum(not c['down'] and c['z'] <= 10 for c in v)}")

print("F. The line of 5% lies midway, as a ratio, between the tag shares of the quick even five. The same for each sign:")
v = [r for r in rows if r[0] in BEFORE]
for name, f in SIGNS:
    d, n, a = ([f(c["g"]) for c in T if keep(c)] for keep in (lambda c: c["down"], lambda c: not c["down"], lambda c: True))
    b = [f(r[2]) for r in v]
    print(f"  {name}: tags not going down {np.mean(n):.1%}, all {np.mean(a):.1%}, midway {np.sqrt(np.mean(n) * np.mean(a)):.1%}; birth {np.mean(b):.1%}; way down against birth {np.mean(d) / np.mean(b):.0f} to 1, against tags not going down {np.mean(d) / np.mean(n):.0f} to 1")
    hit, miss = [c["down"] for c in T if f(c["g"])], [c["down"] for c in T if not f(c["g"])]
    print(f"    listed tag calls made on the way down: {np.mean([c['down'] for c in T]):.0%} of all, {np.mean(hit):.0%} after the sign, {np.mean(miss):.0%} after other calls")
print("G. How often would an ordinary boat day of unit A look BELOW?")
print(f"  days of ten calls or more with a share under 5%: {sum(np.mean([five(g) for g in v]) < .05 for v in big.values())} of {len(big)}")
w = [c for c in top if c["type"] != "10i"]
print(f"H. At 10 m or shallower without 10i: quick starts {sum(quick(c['g']) for c in w)}/{len(w)}")

"""Reviewer's recount, written from plan.md without the scorer's code. python -I check.py W21/si_002.xlsx > check.txt
Standard library and NumPy. The workbook is only read as data."""
import collections as C
import math
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

import numpy as np

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def table(path):
    with zipfile.ZipFile(path) as z:
        words = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(NS + "si")]
        names = None
        for _, row in ET.iterparse(z.open("xl/worksheets/sheet1.xml")):
            if row.tag != NS + "row":
                continue
            cell = {}
            for c in row.findall(NS + "c"):
                v = c.find(NS + "v")
                if v is not None and v.text is not None:
                    cell[re.sub(r"\d", "", c.get("r"))] = words[int(v.text)] if c.get("t") == "s" else v.text
            row.clear()
            if names is None:
                names = cell
            else:
                yield {names[k]: v for k, v in cell.items() if k in names}


def number(x):
    try:
        x = float(x)
        return 0. if math.isnan(x) else x
    except (TypeError, ValueError):
        return 0.


raw = list(table(sys.argv[1]))
enc, hit, seen = C.Counter(), C.Counter(), C.defaultdict(C.Counter)
rows = C.defaultdict(list)
for r in raw:
    v = r["VIDYearSSeq"].split(":")[0]
    enc[v] += r["Enc"] != "NoEnc"
    hit[v] += r["Enc"] == "Strike"
    seen[r["VIDYearSSeq"]][float(r["Jul"])] += 1
    rows[r["VIDYearSSeq"], float(r["Jul"])].append(r)
silent = {v for v in enc if enc[v] >= 10 and hit[v] == 0}


def sightings(species, silent_strikes=True):
    out = []
    for (key, t), g in rows.items():
        a = g[0]
        lonely = len(g) == 1 and not seen[key][t - 1] and not seen[key][t + 1]
        s = [r for r in g if r["Species"] == species]
        if a["Activity"] != "Unspecified" or lonely or not s or float(a["Lat"]) <= 10:
            continue
        doy = (float(a["Month"]) - 1) * 30.4 + float(a["Day"])
        out.append((key.split(":")[0], t, float(a["Lat"]), float(a["Lon"]) % 360, int(float(a["Year"])), doy, a["Source"] == "CoML", sum(number(r["NStruck"]) for r in s)))
    return out


def first_day(lat, lon, t, km):
    """Earliest day within km of each day, by dot products of unit vectors; also how many days share that anchor's date."""
    p = np.column_stack([np.cos(np.radians(lat)) * np.cos(np.radians(lon)), np.cos(np.radians(lat)) * np.sin(np.radians(lon)), np.sin(np.radians(lat))])
    limit = math.cos(math.radians(km / (60 * 1.852)))
    return np.array([t[p @ q > limit].min() for q in p])


class Days:
    def __init__(self, species, lo, hi, km=1000, top=10 ** 9):
        s = [r for r in sightings(species) if r[2] < top]
        v, t, lat, lon, year, doy, coml, struck = map(np.array, zip(*s))
        lag = (t - first_day(lat, lon, t, km)) / 365.25
        keep = (lat > lo) & (lat < hi)
        self.inside, self.silent = keep, np.isin(v, list(silent))
        self.c = dict(v=v, t=t, lat=lat, lon=lon, year=year, doy=doy, coml=coml.astype(float), y=struck, lag=lag)
        g = np.where(lon < 180, "K", "E")
        g[(lon < 156) & (lat >= 44)] = "O"
        g[(lon < 142.5) & (lat < 52)] = "J"
        self.c["g"] = g

    def take(self, mask):
        return {k: a[mask] for k, a in self.c.items()}


def poisson(X, y, w, b=None):
    if b is None:
        b = np.zeros(X.shape[1])
        b[0] = math.log((w @ y) / w.sum())
    old = np.inf
    for _ in range(100):
        eta = np.clip(X @ b, -25, 8)
        mu = np.exp(eta)
        dev = -(w * (y * eta - mu)).sum()
        b = b + np.clip(np.linalg.lstsq((X.T * (w * mu)) @ X, X.T @ (w * (y - mu)), rcond=1e-12)[0], -2, 2)
        if abs(old - dev) < 1e-9 * (1 + abs(dev)):
            break
        old = dev
    return b


def design(d, early, *terms):
    a = 2 * np.pi * d["doy"] / 365.25
    cols = [np.ones(len(a)), early.astype(float), np.sin(a), np.cos(a), d["coml"]]
    for z in terms:
        if z.dtype.kind == "f":
            cols.append(z)
        else:
            cols += [(z == k).astype(float) for k in np.unique(z)[1:]]
    X = np.column_stack(cols)
    return X[:, [0, 1] + [i for i in range(2, X.shape[1]) if np.ptp(X[:, i]) > 0]]


def run(label, d, early, *terms, unit=None, draws=1000, seed=11):
    X, y = design(d, early, *terms), d["y"].astype(float)
    b = poisson(X, y, np.ones(len(y)))
    names, at = np.unique(d["v"] if unit is None else unit, return_inverse=True)
    rng, many = np.random.default_rng(seed), []
    for _ in range(draws):
        w = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names))[at].astype(float)
        if w[early].any() and w[~early].any():
            k = w > 0
            many.append(poisson(X[k], y[k], w[k], b)[1])
    lo, hi = np.percentile(many, [2.5, 97.5])
    print(f"{label:66} early {early.sum():5} late {(~early).sum():5}  b {b[1]:+.3f} ({lo:+.3f} to {hi:+.3f})", flush=True)
    return b[1]


era = lambda y: np.digitize(y, [1844, 1846, 1848, 1850])
R = Days("Right", 30, 61)
c = R.c
ok = R.inside & ~R.silent
print("COUNTS")
print("right whale days north of 10 N", len(c["v"]), "voyages", len(set(c["v"])), "| 30 to 61 N", R.inside.sum(), "| silent", (R.inside & R.silent).sum(), len(set(c["v"][R.inside & R.silent])))
for n, a, b in (("early", 0, 2.4), ("middle", 2.4, 5), ("late", 5, 26), ("later", 26, 1e9)):
    m = ok & (c["lag"] >= a) & (c["lag"] < b)
    print(f"  {n:7}", m.sum(), "days", len(set(c["v"][m])), "voyages, struck a day", round(float(c["y"][m].mean()), 3), {g: int((c["g"][m] == g).sum()) for g in "EKOJ"})
use = ok & ((c["lag"] < 2.4) | ((c["lag"] >= 5) & (c["lag"] < 26)))
d = R.take(use)
e = d["lag"] < 2.4
print("  scored", len(e), "days", len(set(d["v"])), "voyages, in both arms", len(set(d["v"][e]) & set(d["v"][~e])), "| correlation of lag and year", round(np.corrcoef(d["lag"], d["year"])[0, 1], 2))

print("\nMAIN COMPARISON")
run("planned test: ground, five groups of years", d, e, d["g"], era(d["year"]), draws=10000)
for g in "EKOJ":
    m = d["g"] != g
    q = {k: a[m] for k, a in d.items()}
    run(f"  without {g}", q, e[m], q["g"], era(q["year"]), draws=300)
run("years free", d, e, d["g"], draws=2000)
both = np.isin(d["v"], list(set(d["v"][e]) & set(d["v"][~e])))
q = {k: a[both] for k, a in d.items()}
run("same voyage early and late", q, e[both], q["g"], q["v"])
run("every calendar year by itself", d, e, d["g"], d["year"])

print("\nATTACKS (not in the plan)")
print("a. shape: raw struck a day by years since the first sighting, sperm whales (10 to 50 N) beside right whales (30 to 61 N), silent voyages out")
S = Days("Sperm", 10, 50, top=50)
for n, D in (("sperm", S), ("right", R)):
    k = D.inside & ~D.silent
    print("  ", n, {f"{a}-{b}": (int(m.sum()), round(float(D.c["y"][m].mean()), 2)) for a, b in ((0, 1), (1, 2.4), (2.4, 5), (5, 8), (8, 11), (11, 26)) for m in [k & (D.c["lag"] >= a) & (D.c["lag"] < b)]})
for a, b in ((0, 1), (1, 2.4), (2.4, 5)):
    m = ok & (((c["lag"] >= a) & (c["lag"] < b)) | ((c["lag"] >= 5) & (c["lag"] < 26)))
    q = R.take(m)
    run(f"   right, years {a} to {b} against 5 to 26, years held", q, q["lag"] < 5, q["g"], era(q["year"]))
for n, D in (("sperm", S), ("right", R)):
    k = D.inside & ~D.silent & (D.c["lag"] < 5)
    q = D.take(k)
    place = [(q["lat"] - 30) / 10, ((q["lat"] - 30) / 10) ** 2, (q["lon"] - 190) / 10, ((q["lon"] - 190) / 10) ** 2]
    run(f"   {n}, first 2.4 years against the next 2.6, smooth place", q, q["lag"] < 2.4, *place)
print("b. the sperm whale model (smooth place), same latitudes for both species, and the calendar year as a line")
for n, sp, lo, hi, top in (("sperm 10-50 N", "Sperm", 10, 50, 50), ("right 30-61 N", "Right", 30, 61, 99), ("right 10-50 N", "Right", 10, 50, 50), ("right 10-50 N, dated from all", "Right", 10, 50, 99)):
    D = Days(sp, lo, hi, top=top)
    q = D.take(D.inside & ~D.silent & ((D.c["lag"] < 2.4) | ((D.c["lag"] >= 5) & (D.c["lag"] < 26))))
    place = [(q["lat"] - 30) / 10, ((q["lat"] - 30) / 10) ** 2, (q["lon"] - 190) / 10, ((q["lon"] - 190) / 10) ** 2]
    run(f"   {n}, year free", q, q["lag"] < 2.4, *place)
    run(f"   {n}, year held", q, q["lag"] < 2.4, *place, (q["year"] - 1840) / 10)
print("c. old grounds only: does success fall with the calendar year at one place?")
m = ok & (c["lag"] >= 5) & (c["lag"] < 26)
for g in "EKOJ":
    print("  ", g, "late days by year: days, struck a day", {int(y): (int(z.sum()), round(float(c["y"][z].mean()), 2)) for y in range(1840, 1853) for z in [m & (c["g"] == g) & (c["year"] == y)] if z.sum() >= 10})
print("d. who dates the grounds: the days that are the first sighting of the most early days")
k = np.flatnonzero(ok & (c["lag"] < 2.4))
first = c["t"][k] - np.round(c["lag"][k] * 365.25)
for t, n in C.Counter(first).most_common(8):
    i = np.flatnonzero(c["t"] == t)
    print("  ", int(n), "early days from", [(int(c["year"][j]), round(float(c["lat"][j])), round(float(c["lon"][j])), "silent" if R.silent[j] else "") for j in i][:4])
print("e. how weak is the 'single years' form for half the published fall? 200 made-up tables, voyage SD .5, ground-year SD .2")
rng = np.random.default_rng(3)
vn, va = np.unique(d["v"], return_inverse=True)
cn, ca = np.unique([f"{g}{y}" for g, y in zip(d["g"], d["year"])], return_inverse=True)
X = design(d, e, d["g"], d["year"])
for planted in (0, .37, .75):
    est, above = [], 0
    for _ in range(200):
        y = rng.poisson(.3 * np.exp(planted * e) * rng.gamma(4, .25, len(vn))[va] * rng.gamma(25, .04, len(cn))[ca]).astype(float)
        b = poisson(X, y, np.ones(len(y)))
        boot = []
        for _ in range(60):
            w = np.bincount(rng.integers(0, len(vn), len(vn)), minlength=len(vn))[va].astype(float)
            boot.append(poisson(X[w > 0], y[w > 0], w[w > 0], b)[1])
        est.append(b[1])
        above += b[1] - 1.96 * np.std(boot) > 0
    print(f"   planted {planted}: mean {np.mean(est):+.2f} SD {np.std(est):.2f}, interval above 0 in {above / 2:.0f}%")
print("f. Okhotsk Sea days north of 53 N, where bowheads live, left out")
m = ~((d["g"] == "O") & (d["lat"] > 53))
q = {k: a[m] for k, a in d.items()}
print("   days dropped, early and late:", int((~m & e).sum()), int((~m & ~e).sum()))
run("   planned model", q, e[m], q["g"], era(q["year"]))
print("g. early days by ground and year: days, struck a day")
for g in "EKOJ":
    z0 = ok & (c["lag"] < 2.4) & (c["g"] == g)
    print("  ", g, "early days by year:", {int(y): (int(z.sum()), round(float(c["y"][z].mean()), 2)) for y in range(1839, 1850) for z in [z0 & (c["year"] == y)] if z.sum() >= 10})
print("h. was the Japan Sea new in 1847? kept or dropped rows there by year in this workbook, any species or none")
box = C.Counter()
for (key, t), g in rows.items():
    a = g[0]
    if a.get("Lat") and a.get("Lon"):
        la, lo = float(a["Lat"]), float(a["Lon"]) % 360
        if 34 < la < 52 and 128 < lo < 142.5 and not (la < 41.5 and lo > 140):
            box[int(float(a["Year"]))] += 1
print("  ", dict(sorted(box.items())))
print("i. first year only and the rest of the early time, with every calendar year by itself")
for a, b in ((0, 1), (1, 2.4)):
    m = ok & (((c["lag"] >= a) & (c["lag"] < b)) | ((c["lag"] >= 5) & (c["lag"] < 26)))
    q = R.take(m)
    run(f"   right, years {a} to {b} against 5 to 26, single years", q, q["lag"] < 5, q["g"], q["year"])

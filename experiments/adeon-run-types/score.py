"""Usage: python3 -s -E experiments/adeon-run-types/score.py DominicaCodas.csv pacific_coda_data.csv S28V.xlsx OUT_DIR

Distance of every run to the nearest known coda type, against planted rhythms (method.md). Prints score.txt, writes runs.csv.
"""

import csv, hashlib, itertools, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S01, S02, BOOK, OUT = (Path(p) for p in sys.argv[1:5])
for p, h in (
    (S01, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    (S02, "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
):
    if hashlib.sha256(p.read_bytes()).hexdigest() != h:
        raise SystemExit(f"{p.name} is not the pinned file")
E = str(HERE.parent) + "/"
rd = lambda p, enc="utf-8": list(csv.DictReader(open(p, encoding=enc)))
rng = np.random.default_rng(1524)
arr = lambda s: np.array([float(v) for v in s.split()])
shape = lambda g: g / g.mean()  # = gaps/duration x number of gaps
rms = lambda a, b: np.sqrt(((np.asarray(a) - b) ** 2).mean(-1))

s01 = defaultdict(list)
for r in rd(S01, "utf-8-sig"):
    n = int(r["nClicks"])
    if 6 <= n <= 10 and "NOISE" not in r["CodaType"]:
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
        if g.min() > 0:
            s01[n, r["CodaType"]].append(g)
types = {k: np.array(v) for k, v in s01.items() if len(v) >= 10}
cent = {k: np.mean([shape(g) for g in v], 0) for k, v in types.items()}
logc = {k: np.log(v).mean(0) for k, v in types.items()}
lib = defaultdict(list)
sys.argv = [sys.argv[0], ".", str(BOOK), "."]
from find import caribbean  # noqa: E402

for _, g in caribbean(BOOK):
    lib[len(g) + 1].append(shape(g))
lib = {n: np.array(v) for n, v in lib.items() if len(v) >= 20}
pac = defaultdict(list)
for r in rd(S02, "utf-8-sig"):
    n = int(r["nclicks"])
    if 6 <= n <= 10 and r["coda_type"] not in ("", "#N/A"):
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
        if g.min() > 0:
            pac[n, r["coda_type"]].append(shape(g))
pcent = {k: np.mean(v, 0) for k, v in pac.items() if len(v) >= 10}


def near(g, table, f=shape):
    q = [(rms(f(g), c), k[1]) for k, c in table.items() if k[0] == len(g) + 1]
    return min(q) if q else (np.nan, "")


def fifth(g):
    L = lib.get(len(g) + 1)
    return np.nan if L is None else np.sort(rms(L, shape(g)))[4]


MEASURES = dict(type=lambda g: near(g, cent)[0], tempo=lambda g: near(g, logc, np.log)[0], single=fifth, pacific=lambda g: near(g, pcent)[0])

planted = [(r["kind"], r["date"], arr(r["gaps_s"])) for r in rd(HERE / "planted.csv") if r["gaps_s"]]
null = {}
for kind in ("free", "smooth"):
    for n in range(6, 13):
        G = [g for k, _, g in planted if k == kind and len(g) + 1 == n][:300]
        for m, f in MEASURES.items():
            null[kind, n, m] = np.sort([f(g) for g in G])


def place(g, kind, m):
    z = null[kind, len(g) + 1, m]
    d = MEASURES[m](g)
    if np.isnan(d):
        return np.nan
    return (np.searchsorted(z, d, "left") + np.searchsorted(z, d, "right")) / 2 / len(z)


met = {}  # (site, date) -> encounter
for site in {r["site"] for r in rd(E + "adeon-codas-files.csv")}:
    last = first = None
    for d in sorted({r["file"].split(".")[1][:8] for r in rd(E + "adeon-codas-files.csv") if r["site"] == site}):
        t = date(int(d[:4]), int(d[4:6]), int(d[6:]))
        first = d if last is None or (t - last).days > 2 else first
        met[site, d] = f"{site} {first}"
        last = t
site_of = {r["file"][:-5]: r["site"] for r in rd(E + "adeon-codas-files.csv")}
R = []
for part in ("dev", "held"):
    for r in rd(E + f"adeon-codas-{part}.csv"):
        if r["echo_s"]:
            continue
        site = site_of[r["file"]]
        split = r.get("split") or "dev"
        R.append(dict(site=site, split=split, way="forward", file=r["file"], t=float(r["start_s"]), az=float(r["azimuth"]), g=arr(r["gaps_ms"]) / 1000))
pub = {(r["file"], f"{r['t']:.2f}") for r in R}
finds = rd(HERE / "finds.csv")
mine = {(r["file"], r["start_s"]) for r in finds if r["way"] == "forward"}
clear = {l.split()[2] for l in open(HERE / "files.txt")}
print("replay on cleared dates: forward runs published", sum(k[0] in clear for k in pub), "recomputed", len(mine), "same", len(mine & pub))
for r in finds:
    if r["way"] == "reversed":
        R.append(dict(site=r["site"], split=r["split"], way="reversed", file=r["file"], t=float(r["start_s"]), az=float(r["azimuth"]), g=arr(r["gaps_s"])))
for r in R:
    r["enc"] = met[r["site"], r["file"].split(".")[1][:8]]
    r["n"] = len(r["g"]) + 1
    r["dur"] = r["g"].sum()
    r["d"], r["type"] = near(r["g"], cent)
    for m in MEASURES:
        for k in ("free", "smooth"):
            r[m, k] = place(r["g"], k, m)
    lo_hi = np.percentile(types[r["n"], r["type"]].sum(1), [5, 95]) if r["type"] else None
    r["fits"] = None if lo_hi is None else bool(lo_hi[0] <= r["dur"] <= lo_hi[1])
    o = [
        q
        for q in R
        if q["file"] == r["file"] and q["way"] == r["way"] and q is not r and abs(q["t"] - r["t"]) <= 60 and abs((q["az"] - r["az"] + 180) % 360 - 180) >= 20
    ]
    r["two"] = bool(o)


def flip(x):
    x = np.array(x)
    if len(x) > 14:
        s = rng.choice([-1, 1], (99999, len(x)))
        return (1 + (s @ x >= x.sum() - 1e-12).sum()) / 1e5
    s = np.array(list(itertools.product([-1, 1], repeat=len(x))))
    return (s @ x >= x.sum() - 1e-12).mean()


def by(rows, key, col):
    d = defaultdict(list)
    for r in rows:
        if not np.isnan(r[col]):
            d[r[key]].append(r[col])
    return {k: np.mean(v) for k, v in d.items()}


real = [{"enc": d} | {(m, k): place(g, k, m) for m in MEASURES for k in ("free", "smooth")} for kind, d, g in planted if kind == "real"]
f = lambda q: q["way"] == "forward" and q["site"] == "BLE"
APR = met["BLE", "20190416"]
G = {
    "Real Caribbean codas (control)": real,
    "BLE held out": [r for r in R if f(r) and r["split"] == "held"],
    "  without April 2019": [r for r in R if f(r) and r["split"] == "held" and r["enc"] != APR],
    "  April 2019 only": [r for r in R if f(r) and r["enc"] == APR and r["split"] == "held"],
    "BLE shared": [r for r in R if f(r) and r["split"] == "shared"],
    "BLE development": [r for r in R if f(r) and r["split"] == "dev"],
    "Reversed, cleared dates": [r for r in R if r["way"] == "reversed"],
    "  Reversed, BLE": [r for r in R if r["way"] == "reversed" and r["site"] == "BLE"],
    "Other sites, forward": [r for r in R if r["way"] == "forward" and r["site"] != "BLE"],
}
print("types", {f"{k[1]}": len(v) for k, v in sorted(types.items())})
print("null sizes", {k[:2]: len(v) for k, v in null.items() if k[2] == "type"})
print("median distance of planted by clicks", {k[:2]: round(float(np.median(v)), 3) for k, v in null.items() if k[2] == "type" and not np.isnan(v).all()})
for m in MEASURES:
    print(f"\n== {m}: group | runs | with a reference | encounters | mean position free, p | smooth, p")
    for name, rows in G.items():
        a, b = by(rows, "enc", (m, "free")), by(rows, "enc", (m, "smooth"))
        print(
            f"{name:32s} {len(rows):4d} {sum(not np.isnan(r[m, 'free']) for r in rows):4d} {len(a):3d}  {np.mean(list(a.values())):.2f} p={flip([0.5 - v for v in a.values()]):.3f}  {np.mean(list(b.values())):.2f} p={flip([0.5 - v for v in b.values()]):.3f}"
        )
    false = {k + "r": v for k, v in by(G["Reversed, cleared dates"], "enc", (m, "smooth")).items()} | by(G["Other sites, forward"], "enc", (m, "smooth"))
    for name in ("BLE held out", "  without April 2019", "BLE development"):
        x = list(by(G[name], "enc", (m, "smooth")).values())
        y = list(false.values())
        z = np.array(x + y)
        real_ = np.mean(y) - np.mean(x)
        p = np.array([rng.permutation(z) for _ in range(9999)])
        s = p[:, len(x) :].mean(1) - p[:, : len(x)].mean(1)
        print(
            f"   {name.strip()} against false finds (smooth): {np.mean(x):.2f} v {np.mean(y):.2f} ({len(x)}, {len(y)} encounters) p={(1 + (s >= real_ - 1e-12).sum()) / 1e4:.3f}"
        )
print(
    "\ngroup | clicks 6..12 | median clicks | duration median (10-90%) | nearest types | median distance | duration fits type | runs with other direction within 60 s"
)
for name, rows in list(G.items())[1:]:
    c = Counter(r["n"] for r in rows)
    du = np.array([r["dur"] for r in rows])
    t = [r for r in rows if r["type"]]
    print(
        name,
        "|",
        [c[n] for n in range(6, 13)],
        "|",
        np.median([r["n"] for r in rows]),
        "|",
        f"{np.median(du):.2f} ({np.percentile(du, 10):.2f}-{np.percentile(du, 90):.2f})",
        "|",
        dict(Counter(r["type"] for r in t).most_common()),
        "|",
        f"{np.median([r['d'] for r in t]):.3f}",
        "|",
        f"{sum(r['fits'] for r in t)} of {len(t)}",
        "|",
        sum(r["two"] for r in rows),
    )
for kind in ("free", "smooth", "real"):
    t = Counter(near(g, cent)[1] for k, _, g in planted if k == kind and len(g) < 10)
    print("planted", kind, "nearest", dict(t.most_common()))
print("\nper encounter, BLE held out:")
for e in sorted({r["enc"] for r in G["BLE held out"]}):
    q = [r for r in G["BLE held out"] if r["enc"] == e]
    w = [r for r in q if r["type"]]
    print(
        e,
        len(q),
        "runs,",
        len(w),
        "with type, free",
        round(np.mean([r["type", "free"] for r in w]), 2) if w else "",
        "smooth",
        round(np.mean([r["type", "smooth"] for r in w]), 2) if w else "",
        dict(Counter(r["type"] for r in q)),
    )
with open(OUT / "runs.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(
        "site split way file start_s encounter clicks duration_s nearest_type distance position_free position_smooth duration_fits other_direction_60s gaps_ms".split()
    )
    for r in R:
        w.writerow(
            [
                r["site"],
                r["split"],
                r["way"],
                r["file"],
                f"{r['t']:.2f}",
                r["enc"],
                r["n"],
                f"{r['dur']:.3f}",
                r["type"],
                f"{r['d']:.3f}",
                f"{r['type', 'free']:.3f}",
                f"{r['type', 'smooth']:.3f}",
                r["fits"],
                r["two"],
                " ".join(f"{1000 * x:.0f}" for x in r["g"]),
            ]
        )

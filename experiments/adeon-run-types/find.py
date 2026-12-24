"""Usage: python3 -s -E experiments/adeon-run-types/find.py WORK_DIR S28V.xlsx OUT_DIR

WORK_DIR holds clicks/ from adeon_codas.py --scan. Only the 1,257 files in files.txt are opened: dates that no other plan
of ours holds out. Writes finds.csv (runs in both directions of time) and planted.csv (rhythms hidden in click tables and
returned by the unchanged finder of adeon_codas.py). Method: method.md.
"""

import csv, hashlib, re, sys, zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CL, BOOK, OUT = Path(sys.argv[1]) / "clicks", Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(HERE.parent))
import adeon_codas as A  # noqa: E402,E702

NEED, SEED = 300, 1524
files = [l.split() for l in open(HERE / "files.txt")]  # site split stem
MD5 = {r["file"][:-5]: r["md5"] for r in csv.DictReader(open(HERE.parent / A.PINNED))}
if gaps := [f[2] for f in files if not A.intact(Path(sys.argv[1]), {"path": f[2] + ".flac", "md5": MD5[f[2]]})]:
    raise SystemExit(f"{len(gaps)} of {len(files)} files are not scanned (first: {gaps[0]}); run adeon_codas.py --scan dev and --scan held")


def caribbean(book):
    """[(date, gaps in s)] of the codas with six or more clicks in sheet FULL of S28V."""
    if hashlib.sha256(book.read_bytes()).hexdigest() != "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8":
        raise SystemExit("not the S28V workbook")
    z, ns = zipfile.ZipFile(book), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    text = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.parse(z.open("xl/sharedStrings.xml")).getroot()]
    names = [s.get("name") for s in ET.parse(z.open("xl/workbook.xml")).getroot().iter(ns + "sheet")]
    head, out = None, []
    for row in ET.parse(z.open(f"xl/worksheets/sheet{names.index('FULL') + 1}.xml")).getroot().iter(ns + "row"):
        d = {}
        for c in row:
            v = c.find(ns + "v")
            if v is not None:
                d[re.match("[A-Z]+", c.get("r"))[0]] = text[int(v.text)] if c.get("t") == "s" else v.text
        if head is None:
            head = d
            continue
        r = {head[c]: v for c, v in d.items() if c in head}
        g = [float(r.get(f"ICI{i}") or 0) for i in range(1, int(float(r["NumClicks"])))]
        if len(g) >= 5 and min(g) > 0:
            out.append(("{}-{:02d}-{:02d}".format(*(int(float(r[k])) for k in ("Year", "Month", "Day"))), np.array([float(f"{x:.4f}") for x in g])))
    return out


def load(stem):
    with np.load(CL / f"{stem}.npz") as z:
        return z["c"], float(z["seconds"])


def scan(f):
    site, split, stem = f
    c, s = load(stem)
    out = []
    for way, q in zip(("forward", "reversed"), A.both_ways(c, s)):
        out += [
            [site, split, stem, way, f"{x['t0']:.2f}", x["n"], f"{A.azimuth(x['u']):.0f}", f"{x['level']:.0f}", " ".join(f"{g:.5f}" for g in x["gaps"])]
            for x in q
            if x["echo"] is None
        ]
    return out


def make(kind, n, rng):
    g = [rng.uniform(*A.FIRST)]
    if kind == "free":
        top = rng.uniform(1, 1.9)
        g += [g[0] * rng.uniform(0.88, 1.12) for _ in range(2)]
        while len(g) < n - 1:
            g.append(g[-1] * np.exp(rng.uniform(np.log(0.93), np.log(max(top, 0.94)))))
        return np.array(g)
    k, r = rng.integers(3, n - 1), rng.uniform(1.02, 1.9)  # k: index of the first longer gap
    return g[0] * r ** np.maximum(0, np.arange(n - 1) - k + 1) * rng.normal(1, 0.03, n - 1)


def rows_at(t0, g, u, level, rng):
    t = t0 + np.r_[0, np.cumsum(g)]
    return np.column_stack([t, level + rng.normal(0, 1, len(t)), np.full(len(t), 20.0), np.zeros(len(t)), np.tile(u, (len(t), 1))])


def passes(g):
    if len(g) + 1 > A.MOST or min(g) <= A.MERGE:
        return False
    return any(len(q["gaps"]) == len(g) for q in A.codas(rows_at(10, g, np.array([1.0, 0, 0]), 25, np.random.default_rng(0)), (5, 60)))


def plant(job):
    k, (_, _, stem), todo = job
    rng = np.random.default_rng([SEED, 9, k])
    c, s = load(stem)
    lo, hi = A.searched(s)
    put, extra = [], []
    for t0, (kind, tag, g) in zip(np.arange(lo + 2, hi - 8, 12), todo):
        az, el = rng.uniform(-np.pi, np.pi), np.radians(rng.uniform(5, 45))
        u = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        t0 += rng.uniform(0, 4)
        extra.append(rows_at(t0, g, u, rng.uniform(15, 35), rng))
        put.append((kind, tag, t0, u, g))
    if not put:
        return []
    x = np.vstack([c, *extra])
    x = x[np.argsort(x[:, 0], kind="stable")]
    found = A.codas(x, (lo, hi))
    out = []
    for kind, tag, t0, u, g in put:
        hit = [q for q in found if q["echo"] is None and abs(q["t0"] - t0) < 0.5 and A.angle(q["u"], u) < 4]
        out.append([kind, tag, len(g) + 1, " ".join(f"{v:.5f}" for v in hit[0]["gaps"]) if hit else ""])
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        got = [r for q in pool.map(scan, files, chunksize=8) for r in q]
        csv.writer(open(OUT / "finds.csv", "w", newline=""), lineterminator="\n").writerows(
            [("site", "split", "file", "way", "start_s", "clicks", "azimuth", "level", "gaps_s"), *got]
        )
        print("finds", len(got), flush=True)
        rng, todo = np.random.default_rng(SEED), []
        for kind in ("free", "smooth"):
            for n in range(6, 13):
                ok = tries = 0
                while ok < 2 * NEED and tries < 400000:
                    tries += 1
                    g = make(kind, n, rng)
                    if max(g) <= A.LONGEST and g[-1] >= A.END * g[:3].mean() * 0.98 and passes(g):
                        todo.append((kind, "", g))
                        ok += 1
                print(kind, n, "accepted", ok, "of", tries, flush=True)
        real = [r for r in caribbean(BOOK) if r[0] < "1996" or r[0] > "2019"]
        n0 = len(todo)
        todo += [("real", r[0], g) for r in real if passes(g := r[1])]
        print("real codas accepted", len(todo) - n0, "of", len(real), flush=True)
        todo = [todo[i] for i in rng.permutation(len(todo))]
        base = [f for f in files if f[0] == "BLE" and f[1] == "dev"]
        jobs, at, k = [], 0, 0
        while at < len(todo):
            jobs.append((k, base[k % len(base)], todo[at : at + 40]))
            at += 40
            k += 1
        put = [r for q in pool.map(plant, jobs) for r in q]
    csv.writer(open(OUT / "planted.csv", "w", newline=""), lineterminator="\n").writerows([("kind", "date", "clicks", "gaps_s"), *put])
    for kind in ("free", "smooth", "real"):
        z = [r for r in put if r[0] == kind]
        print(kind, "planted", len(z), "returned", sum(bool(r[3]) for r in z))

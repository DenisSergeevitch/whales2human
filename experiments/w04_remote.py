"""W04 on the 2022-2023 CETI remote sheets (S62R). See w04-remote-plan.md.

Usage:
  python3 -I experiments/w04_remote.py REMOTE_DIR --cues-only   # no outcomes
  python3 -I experiments/w04_remote.py REMOTE_DIR               # frozen score

REMOTE_DIR holds the 33 Haifa .xls sheets named in paired-opening.sha256.
Needs xlrd. All times are in seconds.
"""
import hashlib
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOL_DUP = 0.002          # duplicate views: same click count, every gap within 2 ms
SHARP = 1 / 3


def manifest():
    want = {}
    for line in (HERE / "paired-opening.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.startswith("Remote/") and name.endswith(".xls"):
            want[name[len("Remote/"):]] = digest
    return want


def read_rows(folder):
    """Yield (file, row index, click times) for every numeric row of sheet 1."""
    import xlrd
    want = manifest()
    for name in sorted(want):
        path = Path(folder) / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != want[name]:
            raise SystemExit(f"{name} differs from paired-opening.sha256")
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(sheet.nrows):
            cells = [c for c in sheet.row_values(i) if c != ""]
            if not cells or not all(isinstance(c, float) for c in cells):
                raise SystemExit(f"non-numeric row {name}:{i}")
            yield name[:-4], i, [float(c) for c in cells]


def key_of(file, per_file=False):
    return file if per_file else re.sub(r"[a-z]$", "", file)


def build(folder):
    rows, dropped, bad_order = [], [], []
    kept_by_n = defaultdict(list)
    for file, i, t in read_rows(folder):
        gaps = [round(b - a, 6) for a, b in zip(t, t[1:])]
        if any(g <= 0 for g in gaps):
            bad_order.append((file, i))
            continue
        dup = next((f"{of}:{oi}" for of, oi, og in kept_by_n[len(t)]
                    if max((abs(a - b) for a, b in zip(gaps, og)), default=0) < TOL_DUP), None)
        if dup:
            dropped.append((f"{file}:{i}", dup))
            continue
        kept_by_n[len(t)].append((file, i, gaps))
        rows.append(dict(file=file, row=i, start=t[0], end=t[-1], n=len(t), gaps=gaps))
    # overlap flag for sensitivity S2: span overlaps another kept row in the same file
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    for rs in by_file.values():
        for r in rs:
            r["overlap"] = any(o is not r and o["start"] < r["end"] and r["start"] < o["end"] for o in rs)
    return rows, dropped, bad_order


def opening(r):
    g = r["gaps"]
    if len(g) < 3 or g[0] < .220 or g[1] < .220 or not (.015 <= g[2] < .160):
        return None
    return "sharp" if g[2] / ((g[0] + g[1]) / 2) < SHARP else "mild"


def peers_for(case, mild):
    g1, g2 = case["gaps"][:2]
    out = []
    for order, m in enumerate(mild):
        h1, h2 = m["gaps"][:2]
        if max(g1, h1) / min(g1, h1) <= 1.15 and max(g2, h2) / min(g2, h2) <= 1.15:
            d = math.log(g1 / h1) ** 2 + math.log(g2 / h2) ** 2
            out.append((d, order, m))
    return [m for _, _, m in sorted(out, key=lambda x: (x[0], x[1]))[:3]]


def analyse(rows, per_file=False, keep=lambda r: True):
    groups = defaultdict(lambda: {"sharp": [], "mild": []})
    for r in rows:
        if not keep(r):
            continue
        kind = opening(r)
        if kind:
            groups[key_of(r["file"], per_file)][kind].append(r)
    cases = []
    for key in sorted(groups):
        mild = groups[key]["mild"]
        for c in groups[key]["sharp"]:
            ps = peers_for(c, mild)
            cases.append(dict(key=key, case=c, peers=ps))
    return groups, cases


def cue_report(rows, dropped, bad_order):
    groups, cases = analyse(rows)
    n_sharp = sum(len(g["sharp"]) for g in groups.values())
    n_mild = sum(len(g["mild"]) for g in groups.values())
    matched = [c for c in cases if c["peers"]]
    print(f"rows kept {len(rows)}, duplicate views dropped {len(dropped)}, non-increasing rows {len(bad_order)}")
    print(f"eligible openings {n_sharp + n_mild}: sharp {n_sharp}, mild {n_mild}")
    print(f"sharp with >=1 peer {len(matched)} on {len({c['key'] for c in matched})} recording keys")
    for k in sorted({c['key'] for c in matched}):
        print(f"  {k}: {sum(1 for c in matched if c['key'] == k)} matched sharp")


def score(cases, label):
    matched = [c for c in cases if c["peers"]]
    by_key = defaultdict(lambda: [0, 0.0, 0])
    for c in matched:
        o = c["case"]["n"] >= 7
        e = sum(p["n"] >= 7 for p in c["peers"]) / len(c["peers"])
        k = by_key[c["key"]]
        k[0] += o; k[1] += e; k[2] += 1
    O = sum(v[0] for v in by_key.values()); E = sum(v[1] for v in by_key.values())
    up = sum(v[0] > v[1] + 1e-12 for v in by_key.values())
    down = sum(v[0] < v[1] - 1e-12 for v in by_key.values())
    if by_key:
        top = max(by_key, key=lambda k: (by_key[k][0] - by_key[k][1], k))
        O_d, E_d = O - by_key[top][0], E - by_key[top][1]
    else:
        top, O_d, E_d = None, 0, 0.0
    n, nk = len(matched), len(by_key)
    if O - E <= 1 + 1e-12 or O <= 1.25 * E + 1e-12:
        verdict = "FAILS"
    elif n >= 10 and nk >= 4 and O >= 2 * E and O - E >= 3 and O_d > E_d and up > down:
        verdict = "HOLDS"
    else:
        verdict = "INCONCLUSIVE"
    print(f"{label}: matched {O}/{n} vs {E:.2f} expected on {nk} keys "
          f"(up {up}, down {down}); without {top}: {O_d} vs {E_d:.2f} -> {verdict}")
    return by_key, O, E, verdict


def bootstrap(by_key, reps=10000, seed=20261221):
    keys = sorted(by_key)
    rnd = random.Random(seed)
    diffs = []
    for _ in range(reps):
        pick = [rnd.choice(keys) for _ in keys]
        diffs.append(sum(by_key[k][0] - by_key[k][1] for k in pick))
    diffs.sort()
    return diffs[int(.025 * reps)], diffs[int(.975 * reps) - 1]


def main():
    folder = sys.argv[1]
    rows, dropped, bad_order = build(folder)
    cue_report(rows, dropped, bad_order)
    if "--cues-only" in sys.argv:
        return
    groups, cases = analyse(rows)
    all_sharp = [c["case"] for c in cases]
    all_mild = [m for g in groups.values() for m in g["mild"]]
    print(f"raw: sharp reached seven {sum(r['n'] >= 7 for r in all_sharp)}/{len(all_sharp)}, "
          f"mild {sum(r['n'] >= 7 for r in all_mild)}/{len(all_mild)}")
    by_key, O, E, verdict = score(cases, "PRIMARY (recording key)")
    if len(by_key) > 1:
        lo, hi = bootstrap(by_key)
        print(f"  key bootstrap of O-E (10,000): {lo:.2f} to {hi:.2f}")
    print("  per key: O / matched vs E")
    for k in sorted(by_key):
        print(f"    {k}: {by_key[k][0]}/{by_key[k][2]} vs {by_key[k][1]:.2f}")
    # Label corrected after the first run: this lists every sharp case, matched or not.
    print("  every sharp case (file:row, clicks, gaps 1-3 ms, peers' clicks):")
    for c in cases:
        r = c["case"]
        g = ", ".join(f"{x * 1000:.0f}" for x in r["gaps"][:3])
        ps = ", ".join(f"{p['file']}:{p['row']}={p['n']}" for p in c["peers"]) or "no peer"
        print(f"    {r['file']}:{r['row']} n={r['n']} [{g}] peers {ps}")
    _, cs1 = analyse(rows, per_file=True)
    score(cs1, "S1 each file its own key")
    _, cs2 = analyse(rows, keep=lambda r: not r["overlap"])
    score(cs2, "S2 rows not overlapping another row")
    _, cs3 = analyse(rows, keep=lambda r: r["file"].startswith("CETI23"))
    score(cs3, "S3 CETI23 only")


if __name__ == "__main__":
    main()

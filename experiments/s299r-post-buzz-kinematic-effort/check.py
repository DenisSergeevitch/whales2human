#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s299r-post-buzz-kinematic-effort.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

SHA_EXP = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def sha_ok(p: Path) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != SHA_EXP:
        raise SystemExit("SHA mismatch")


def fval(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t or t.upper() in ("NA", "NAN", "NULL"):
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def gauss(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge(Xtr: list[list[float]], ytr: list[float], Xte: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(Xtr)
    p = len(Xtr[0])
    mu = [sum(Xtr[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((Xtr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)) for j in range(p)]
    sd = [s if s > 0.0 else 1.0 for s in sd]
    Ztr = [[(Xtr[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(n)]
    Zte = [[(Xte[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(len(Xte))]
    ym = sum(ytr) / n
    yc = [v - ym for v in ytr]
    A = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    b = [0.0] * p
    for i in range(n):
        zi, yi = Ztr[i], yc[i]
        for r in range(p):
            zr = zi[r]
            b[r] += zr * yi
            for c in range(p):
                A[r][c] += zr * zi[c]
    beta = gauss(A, b)
    return [ym + sum(z[j] * beta[j] for j in range(p)) for z in Zte]


def flt10(rows):
    cnt = defaultdict(int)
    for r in rows:
        cnt[r["cl"]] += 1
    return [r for r in rows if cnt[r["cl"]] >= 10]


def lodco_py(rows, yk, cfn):
    cls = sorted({r["cl"] for r in rows})
    m0s, m1s, rels = [], [], []
    for cl in cls:
        tr = [r for r in rows if r["cl"] != cl]
        te = [r for r in rows if r["cl"] == cl]
        p0 = ridge([r["x0"] for r in tr], [r[yk] for r in tr], [r["x0"] for r in te])
        p1 = ridge([r["x0"] + [cfn(r)] for r in tr], [r[yk] for r in tr], [r["x0"] + [cfn(r)] for r in te])
        yt = [r[yk] for r in te]
        m0 = sum((a - b) ** 2 for a, b in zip(yt, p0)) / len(yt)
        m1 = sum((a - b) ** 2 for a, b in zip(yt, p1)) / len(yt)
        m0s.append(m0)
        m1s.append(m1)
        rels.append(100.0 * (m0 - m1) / m0)
    return len(rows), len(cls), sum(m0s) / len(cls), sum(m1s) / len(cls), sum(rels) / len(cls)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    p = Path(args.data_dir) / "s299r_supplement.csv"
    if not p.exists():
        p = Path(args.data_dir) / "Supplement_data.csv"
    sha_ok(p)

    fs = {}
    bt = defaultdict(list)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind", "") or "").strip()
            t0 = fval(r.get("sfromtot"))
            et = (r.get("ExposureType", "") or "").strip()
            if not ind or t0 is None:
                continue
            if et in ("CAS", "HPS", "MPS"):
                if ind not in fs or t0 < fs[ind]:
                    fs[ind] = t0
                continue
            if et != "BP":
                continue
            dur = fval(r.get("duration"))
            if dur is None:
                continue
            bt[ind].append({
                "cl": ind[:8], "t0": t0, "dur": dur,
                "lab": (r.get("label", "") or "").strip(),
                "nlab": (r.get("nextLabel", "") or "").strip(),
                "df": fval(r.get("depth_first")), "pf": fval(r.get("pitch_first")),
                "vs": fval(r.get("vspeed_mean")), "od": fval(r.get("odba_rms")),
                "fl": fval(r.get("fluken")), "im": fval(r.get("ICI_med")),
            })

    elig = []
    for ind in sorted(bt):
        cut = fs.get(ind, math.inf)
        seen, kept = set(), []
        for x in bt[ind]:
            if x["t0"] >= cut or x["t0"] in seen:
                continue
            seen.add(x["t0"])
            kept.append(x)
        kept.sort(key=lambda x: x["t0"])
        for i in range(1, len(kept)):
            c, pr = kept[i], kept[i - 1]
            if c["lab"] != "RC" or pr["lab"] not in ("BUZZ", "RC"):
                continue
            gap = c["t0"] - (pr["t0"] + pr["dur"])
            if not (0.0 <= gap <= 300.0) or c["dur"] <= 0.0:
                continue
            if any(c[k] is None for k in ("df", "pf", "vs", "od", "fl", "im")):
                continue
            if c["od"] <= 0.0 or c["fl"] < 0.0 or not (0.20 <= c["im"] <= 2.50):
                continue
            elig.append({
                "cl": c["cl"], "gap": gap, "df": c["df"], "nlab": c["nlab"],
                "pb": 1.0 if pr["lab"] == "BUZZ" else 0.0,
                "x0": [c["df"], c["pf"], c["vs"], math.log(c["im"]), math.log(c["dur"]), math.log(gap + 1.0)],
                "y_odba": math.log(c["od"]), "y_fluke": c["fl"] / c["dur"],
            })
    elig = flt10(elig)

    tasks = [
        ("p1", elig, "y_odba", lambda r: r["pb"]),
        ("s1", elig, "y_fluke", lambda r: r["pb"]),
        ("fut_placebo", flt10([r for r in elig if r["nlab"] in ("BUZZ", "RC")]), "y_odba", lambda r: 1.0 if r["nlab"] == "BUZZ" else 0.0),
        ("g1_gap", flt10([r for r in elig if r["gap"] <= 60.0]), "y_odba", lambda r: r["pb"]),
        ("g2_deep", flt10([r for r in elig if r["df"] >= 200.0]), "y_odba", lambda r: r["pb"]),
    ]
    md = 0.0
    for k, sub, yk, fn in tasks:
        nt, nc, m0, m1, rel = lodco_py(sub, yk, fn)
        exp = ref[k]
        assert nt == exp["n_trains"] and nc == exp["n_clusters"]
        for a, b in ((m0, exp["eq_mse0"]), (m1, exp["eq_mse1"]), (rel, exp["eq_rel_gain"])):
            d = abs(a - b)
            md = max(md, d)
            assert d < 1e-9, f"{k} diff {d}"
    print(f"check.py PASSED ({len(tasks)} evaluations verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

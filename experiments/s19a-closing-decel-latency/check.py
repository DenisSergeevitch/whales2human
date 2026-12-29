#!/usr/bin/env python3
"""Independent stdlib-only verifier for s19a-closing-decel-latency.

Does NOT import score.py and uses no third-party packages. Re-loads S19A.csv,
recomputes every arm, and verifies numerical agreement with results.json.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MIN_N = 8
TOL = 1e-10
SEED = 20261229


def clean_date(s: str) -> str:
    s = s.strip().replace("\u05de\u05e8\u05e5", "03").replace("\u05de\u05d0\u05d9", "05").replace("/", "-")
    p = s.split("-")
    if len(p) == 3 and len(p[0]) == 2 and len(p[2]) == 4:
        return f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}"
    return s


def med(vals: list[float]) -> float:
    sv = sorted(vals)
    m = len(sv)
    return sv[m // 2] if m % 2 == 1 else 0.5 * (sv[m // 2 - 1] + sv[m // 2])


def rankdata_avg(vals: list[float]) -> list[float]:
    idx = sorted(range(len(vals)), key=vals.__getitem__)
    out = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[idx[j + 1]] == vals[idx[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for t in range(i, j + 1):
            out[idx[t]] = r
        i = j + 1
    return out


def spearman_r(x: list[float], y: list[float]) -> float:
    rx = rankdata_avg(x)
    ry = rankdata_avg(y)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    return cov / math.sqrt(vx * vy) if vx > 0 and vy > 0 else 0.0


def resid(y: list[float], x: list[float]) -> list[float]:
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    if sxx == 0:
        return [yi - my for yi in y]
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sxx
    a = my - b * mx
    return [yi - (a + b * xi) for xi, yi in zip(x, y)]


def exact_signflip(rs: list[float]) -> float:
    u = len(rs)
    if u == 0:
        return 1.0
    obs = abs(sum(rs) / u)
    if u <= 16:
        hits = 0
        for m in range(1 << u):
            tot = 0.0
            for i in range(u):
                tot += rs[i] if ((m >> i) & 1) else -rs[i]
            if abs(tot / u) >= obs - 1e-15:
                hits += 1
        return hits / (1 << u)
    rng = random.Random(SEED)
    hits = 0
    for _ in range(100000):
        tot = sum(r if rng.getrandbits(1) else -r for r in rs)
        if abs(tot / u) >= obs - 1e-15:
            hits += 1
    return (hits + 1) / 100001


def main() -> None:
    here = Path(__file__).resolve().parent
    repo = here.parents[1]
    data_file = repo.parent / "data" / "S19A.csv"
    pairs_file = repo / "tools" / "coda-pairs.csv"
    res = json.loads((here / "results.json").read_text(encoding="utf-8"))

    sha = hashlib.sha256(data_file.read_bytes()).hexdigest()
    assert sha == EXPECTED_SHA, f"bad sha: {sha}"

    rows = []
    with data_file.open(encoding="utf-8") as fh:
        rdr = csv.DictReader(fh)
        for ln, rec in enumerate(rdr, start=2):
            tag = rec["Tag"].strip()
            if tag == "sw133b":
                continue
            ts = float(rec["TsTo"])
            if tag == "sw14_106a" and ts >= 30625.0:
                continue
            dt = clean_date(rec["Date"])
            icis = []
            for i in range(1, 41):
                raw = rec[f"ICI{i}"].strip()
                if raw:
                    v = float(raw)
                    if math.isfinite(v) and v > 0:
                        icis.append(v)
            nc = int(float(rec["nClicks"])) if rec["nClicks"].strip() else -1
            ok = len(icis) >= 3 and len(icis) == nc - 1
            dur = sum(icis) if icis else (float(rec["Duration"]) if rec["Duration"].strip() else 0.0)
            rho = math.log(icis[-1] / med(icis[:-1])) if ok else None
            focal = 1 if rec["Focal"].strip() in ("1", "1.0") else 0
            rows.append(
                (
                    ln,
                    dt,
                    tag,
                    rec["REC"].strip(),
                    rec["Bout"].strip(),
                    rec["Whale"].strip(),
                    rec["guy_coda_type"].strip(),
                    focal,
                    ts,
                    ts + dur,
                    dur,
                    icis[-1] if ok else None,
                    ok,
                    rho,
                )
            )

    # Pick one tag per date
    dt_tag_cnt: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in rows:
        dt_tag_cnt[r[1]][r[2]] += 1
    pick = {dt: min(tc.keys(), key=lambda t: (-tc[t], t)) for dt, tc in dt_tag_cnt.items()}
    kept = [r for r in rows if pick[r[1]] == r[2]]
    kept_lines = {r[0] for r in kept}

    # Check coda-pairs.csv
    dup_rem = 0
    with pairs_file.open(encoding="utf-8") as fh:
        for pr in csv.DictReader(fh):
            if pr["table"].strip() == "S19A":
                if int(pr["line"]) in kept_lines and int(pr["other_line"]) in kept_lines:
                    dup_rem += 1
    assert dup_rem == res["pair_audit"]["remaining_both_kept_in_selected_views"]

    # Extract turns
    grp: dict[tuple[str, str, str, str], list[tuple]] = defaultdict(list)
    for r in kept:
        grp[(r[1], r[2], r[3], r[4])].append(r)

    turns = []
    for k in sorted(grp):
        g = sorted(grp[k], key=lambda x: (x[8], x[9]))
        for i in range(len(g) - 1):
            a, b = g[i], g[i + 1]
            if not a[5] or not b[5] or a[5] == b[5]:
                continue
            if not a[12] or a[13] is None or a[10] <= 0:
                continue
            gap = b[8] - a[9]
            if not (0.0 < gap <= 5.0):
                continue
            ogap = b[8] - a[8]
            if ogap <= 0:
                continue
            anext = None
            for j in range(i + 2, len(g)):
                c = g[j]
                if c[5] == a[5] and c[8] > b[8] and c[12] and c[13] is not None:
                    anext = c[13]
                    break
            turns.append(
                {
                    "dt": a[1],
                    "rec": a[3],
                    "ct": a[6],
                    "fb": b[7],
                    "rho": a[13],
                    "ldur": math.log(a[10]),
                    "llast": math.log(a[11]),
                    "lgap": math.log(gap),
                    "logap": math.log(ogap),
                    "anext": anext,
                }
            )

    assert len(turns) == res["total_qualifying_turns"], f"turn mismatch {len(turns)}"
    by_dt: dict[str, list[dict]] = defaultdict(list)
    for t in turns:
        by_dt[t["dt"]].append(t)

    def eval_arm(pairs_by_dt: dict[str, tuple[list[float], list[float]]]) -> tuple[int, int, float, float]:
        rs = []
        nt = 0
        for d in sorted(pairs_by_dt):
            xs, ys = pairs_by_dt[d]
            if len(xs) >= MIN_N:
                rs.append(spearman_r(xs, ys))
                nt += len(xs)
        return len(rs), nt, (sum(rs) / len(rs) if rs else 0.0), exact_signflip(rs)

    checks_map = {
        "P1": eval_arm({d: ([t["rho"] for t in ts], [t["lgap"] for t in ts]) for d, ts in by_dt.items()}),
        "G1": eval_arm(
            {
                d: ([t["rho"] for t in ts], resid([t["lgap"] for t in ts], [t["ldur"] for t in ts]))
                for d, ts in by_dt.items()
                if len(ts) >= MIN_N
            }
        ),
        "G2": eval_arm({d: ([t["rho"] for t in ts], [t["logap"] for t in ts]) for d, ts in by_dt.items()}),
        "G3": eval_arm(
            {
                d: (
                    [t["rho"] for t in ts if not t["rec"].startswith("sw061b00")],
                    [t["lgap"] for t in ts if not t["rec"].startswith("sw061b00")],
                )
                for d, ts in by_dt.items()
            }
        ),
        "G4": eval_arm(
            {
                d: ([t["rho"] for t in ts if t["fb"] == 1], [t["lgap"] for t in ts if t["fb"] == 1])
                for d, ts in by_dt.items()
            }
        ),
        "G5": eval_arm(
            {
                d: (
                    [
                        t["rho"]
                        - (
                            sum(u["rho"] for u in ts if u["ct"] == t["ct"])
                            / sum(1 for u in ts if u["ct"] == t["ct"])
                        )
                        for t in ts
                    ],
                    [t["lgap"] for t in ts],
                )
                for d, ts in by_dt.items()
                if len(ts) >= MIN_N
            }
        ),
        "G6_past": eval_arm(
            {
                d: (
                    [t["rho"] for t in ts if t["anext"] is not None],
                    [t["lgap"] for t in ts if t["anext"] is not None],
                )
                for d, ts in by_dt.items()
            }
        ),
        "G6_future": eval_arm(
            {
                d: (
                    [t["anext"] for t in ts if t["anext"] is not None],
                    [t["lgap"] for t in ts if t["anext"] is not None],
                )
                for d, ts in by_dt.items()
            }
        ),
        "G7": eval_arm(
            {
                d: (resid([t["rho"] for t in ts], [t["llast"] for t in ts]), [t["lgap"] for t in ts])
                for d, ts in by_dt.items()
                if len(ts) >= MIN_N
            }
        ),
    }

    max_diff = 0.0
    out_lines = [
        f"sha256: {sha} (MATCH)",
        f"coda_pairs_remaining: {dup_rem}",
        f"qualifying_turns: {len(turns)}",
    ]
    for name, (u, nt, mr, pv) in checks_map.items():
        ref = res["arms"][name]
        assert u == ref["n_dates"], f"{name} U mismatch: {u} != {ref['n_dates']}"
        assert nt == ref["n_turns"], f"{name} n_turns mismatch: {nt} != {ref['n_turns']}"
        d_r = abs(mr - ref["mean_r"])
        d_p = abs(pv - ref["sign_flip_p"])
        max_diff = max(max_diff, d_r, d_p)
        out_lines.append(f"{name:<9} U={u:>2} n={nt:>5} mean_r={mr:+.8f} (diff={d_r:.2e}) p={pv:.8f} (diff={d_p:.2e})")

    assert max_diff < TOL, f"max_abs_diff {max_diff} >= {TOL}"
    out_lines.append(f"max_abs_diff: {max_diff:.2e}")
    out_lines.append(f"verdict: {res['verdict']}")
    out_lines.append("CHECK_PASS")

    text = "\n".join(out_lines) + "\n"
    (here / "recount.txt").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()

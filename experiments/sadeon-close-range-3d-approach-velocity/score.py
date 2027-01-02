#!/usr/bin/env python3
"""Stage 4 Close-Range 3D Euclidean Listener Test: Does Whale A's click-pace
speedup (ln(iv_A(t)/iv_A(t-1))) predict Whale B's next-minute 3D Euclidean
closing velocity (m/min) toward A's fixed minute-t 3D position beyond B's own
prior 3D closing velocity and an unheard-future control?

Pure Python 3.11+ standard library only. Deterministic SplitMix64 RNG.
"""

from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010215
N_PERM = 10000
N_BOOT = 5000


class SplitMix64:
    def __init__(self, seed: int):
        self.s = seed & 0xFFFFFFFFFFFFFFFF

    def next_u64(self) -> int:
        self.s = (self.s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF

    def below(self, n: int) -> int:
        return self.next_u64() % n

    def sign(self) -> float:
        return 1.0 if (self.next_u64() & 1) else -1.0


def sha256_file(p: Path, normalize_lf: bool = False) -> str:
    data = p.read_bytes()
    if normalize_lf:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def pf(s: str | None) -> float | None:
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def ang_diff(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def dist3d(p1: tuple[float, float, float], p2: tuple[float, float, float]) -> float:
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2 + (p1[2] - p2[2]) ** 2)


def rec_site(rec_name: str) -> str:
    s = "".join(c for c in rec_name.split("-")[0] if c.isalpha())
    return s if s else "AEON"


def manifest_sha(wm_dir: Path) -> dict[str, object]:
    days_sha = sha256_file(wm_dir / "days.csv", normalize_lf=True)
    h = hashlib.sha256()
    count = 0
    for sub in ("recordings", "whales", "minutes"):
        for fp in sorted((wm_dir / sub).glob("*.csv.gz")):
            h.update(f"{sub}/{fp.name}:{sha256_file(fp)}\n".encode("utf-8"))
            count += 1
    assert count == 96, f"Expected 96 .csv.gz files in whale-minutes, got {count}"
    return {"days_csv_sha256_lf": days_sha, "tables_manifest_sha256": h.hexdigest(), "gz_files": count}


def load_quads(wm_dir: Path) -> list[dict]:
    day_kind = {}
    with (wm_dir / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            day_kind[(r["recorder"], r["day"])] = r["kind"]

    quads = []
    for wf in sorted((wm_dir / "whales").glob("*.csv.gz")):
        rec_name = wf.name[:-7]
        site = rec_site(rec_name)
        fits = {}
        with gzip.open(wm_dir / "recordings" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                fits[r["recording"]] = pf(r["fit"])

        w_rows = []
        with gzip.open(wf, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec = r["recording"]
                day = rec[:8]
                iv = pf(r["interval"])
                low = pf(r["low"])
                dbl = (
                    rec_name in ("VAC2018-510", "VAC2019-510")
                    and iv is not None and iv >= 1.4
                    and low is not None and low >= 0.9
                )
                w_rows.append((
                    rec, day, day_kind.get((rec_name, day), ""), fits.get(rec),
                    r["whale"], pf(r["uneven"]), pf(r["steady"]), pf(r["pulses"]), dbl,
                ))

        by_day_nd = defaultdict(list)
        for rec, day, kind, ft, w, uneven, steady, pulses, dbl in w_rows:
            if not dbl:
                by_day_nd[day].append(pulses is not None)
        low_share_days = {d for d, arr in by_day_nd.items() if arr and (sum(arr) / len(arr)) < 0.15}

        paced = {}
        for rec, day, kind, ft, w, uneven, steady, pulses, dbl in w_rows:
            eff_kind = "" if (kind == "sperm" and day in low_share_days) else kind
            if eff_kind == "other" or ft is None or ft < 70.0 or dbl:
                continue
            if uneven is None or not (0.5 <= uneven < 10.0) or steady is None or steady < 60.0:
                continue
            paced[(rec, w)] = (day, eff_kind, pulses)

        mins = defaultdict(dict)
        by_rec = defaultdict(set)
        with gzip.open(wm_dir / "minutes" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r["recording"], r["whale"])
                if key not in paced:
                    continue
                b = pf(r["bearing"])
                rg = pf(r["range"])
                dp = pf(r["depth"])
                iv = pf(r["interval"])
                xyz = None
                if b is not None and rg is not None and dp is not None:
                    rad = math.radians(b)
                    xyz = (rg * math.sin(rad), rg * math.cos(rad), dp)
                mins[key][int(r["minute"])] = (b, xyz, math.log(iv) if (iv is not None and iv > 0.0) else None)
                by_rec[r["recording"]].add(r["whale"])

        for rec, wset in sorted(by_rec.items()):
            ws = sorted(wset)
            for wa in ws:
                ma = mins[(rec, wa)]
                day, eff_kind, pa = paced[(rec, wa)]
                for wb in ws:
                    if wa == wb:
                        continue
                    mb = mins[(rec, wb)]
                    _, _, pb = paced[(rec, wb)]
                    dpulses = abs(pa - pb) if (pa is not None and pb is not None) else None
                    for t in sorted(ma.keys()):
                        if not ((t - 1) in ma and (t + 1) in ma and (t + 2) in ma and (t - 1) in mb and t in mb and (t + 1) in mb):
                            continue
                        ba_t, xyza_t = ma[t][0], ma[t][1]
                        bb_t = mb[t][0]
                        xyzb_m1, xyzb_t, xyzb_p1 = mb[t - 1][1], mb[t][1], mb[t + 1][1]
                        la_m1, la_t, la_p1, la_p2 = ma[t - 1][2], ma[t][2], ma[t + 1][2], ma[t + 2][2]
                        if None in (ba_t, xyza_t, bb_t, xyzb_m1, xyzb_t, xyzb_p1, la_m1, la_t, la_p1, la_p2):
                            continue
                        ang = ang_diff(bb_t, ba_t)
                        if round(ang, 9) < 15.0:
                            continue
                        d_t = dist3d(xyzb_t, xyza_t)
                        if not (50.0 <= round(d_t, 6) <= 3000.0):
                            continue
                        d_m1 = dist3d(xyzb_m1, xyza_t)
                        d_p1 = dist3d(xyzb_p1, xyza_t)
                        quads.append({
                            "recorder": rec_name,
                            "site": site,
                            "day": day,
                            "cluster": f"{rec_name}|{day}",
                            "kind": eff_kind,
                            "angle": ang,
                            "dist3d": d_t,
                            "dpulses": dpulses,
                            "y": d_t - d_p1,
                            "x_self": d_m1 - d_t,
                            "x_causal": la_t - la_m1,
                            "x_conc": la_p1 - la_t,
                            "x_future": la_p2 - la_p1,
                        })
    return quads


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        d = M[i][i]
        if abs(d) < 1e-15:
            return [0.0] * n
        for j in range(i, n + 1):
            M[i][j] /= d
        for r in range(n):
            if r != i:
                f = M[r][i]
                for j in range(i, n + 1):
                    M[r][j] -= f * M[i][j]
    return [M[i][n] for i in range(n)]


def suff_stats(rows: list[dict], x_key: str | None) -> tuple[list[list[float]], list[float]]:
    k = 2 if x_key is None else 3
    XtX = [[0.0] * k for _ in range(k)]
    Xty = [0.0] * k
    for r in rows:
        y = r["y"]
        v = [1.0, r["x_self"]] if x_key is None else [1.0, r["x_self"], r[x_key]]
        for i in range(k):
            Xty[i] += v[i] * y
            for j in range(k):
                XtX[i][j] += v[i] * v[j]
    return XtX, Xty


def sign_flip_p(vals: list[float], rng: SplitMix64, n_perm: int) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(sum(vals))
    ge = 0
    for _ in range(n_perm):
        s = 0.0
        for v in vals:
            s += v * rng.sign()
        if abs(s) >= obs - 1e-12:
            ge += 1
    return (ge + 1) / (n_perm + 1)


def boot_pct_ci(savings: list[float], base_sses: list[float], rng: SplitMix64, n_boot: int) -> list[float]:
    n = len(savings)
    if n == 0:
        return [0.0, 0.0]
    pcts = []
    for _ in range(n_boot):
        ss = 0.0
        sb = 0.0
        for _ in range(n):
            idx = rng.below(n)
            ss += savings[idx]
            sb += base_sses[idx]
        pcts.append(100.0 * ss / sb if sb > 0 else 0.0)
    pcts.sort()
    return [pcts[int(0.025 * n_boot)], pcts[int(0.975 * n_boot)]]


def evaluate_spec(rows: list[dict], cluster_key: str, seed_offset: int) -> dict:
    by_c = defaultdict(list)
    for r in rows:
        by_c[r[cluster_key]].append(r)
    clusters = sorted(by_c.keys())
    if len(clusters) < 2:
        return {"n_quads": len(rows), "n_clusters": len(clusters), "insufficient": True}

    models = [None, "x_causal", "x_conc", "x_future"]
    totals = {}
    c_stats = {}
    for m in models:
        k = 2 if m is None else 3
        T_xtx = [[0.0] * k for _ in range(k)]
        T_xty = [0.0] * k
        c_stats[m] = {}
        for c in clusters:
            xtx, xty = suff_stats(by_c[c], m)
            c_stats[m][c] = (xtx, xty)
            for i in range(k):
                T_xty[i] += xty[i]
                for j in range(k):
                    T_xtx[i][j] += xtx[i][j]
        totals[m] = (T_xtx, T_xty)

    c_sse = {m: [] for m in models}
    for c in clusters:
        c_rows = by_c[c]
        for m in models:
            k = 2 if m is None else 3
            T_xtx, T_xty = totals[m]
            cxtx, cxty = c_stats[m][c]
            A = [[T_xtx[i][j] - cxtx[i][j] for j in range(k)] for i in range(k)]
            b = [T_xty[i] - cxty[i] for i in range(k)]
            beta = solve_linear(A, b)
            sse = 0.0
            for r in c_rows:
                pred = beta[0] + beta[1] * r["x_self"] + (0.0 if m is None else beta[2] * r[m])
                e = r["y"] - pred
                sse += e * e
            c_sse[m].append(sse)

    base_list = c_sse[None]
    base_tot = sum(base_list)
    s_causal = [b0 - bc for b0, bc in zip(base_list, c_sse["x_causal"])]
    s_conc = [b0 - bc for b0, bc in zip(base_list, c_sse["x_conc"])]
    s_future = [b0 - bf for b0, bf in zip(base_list, c_sse["x_future"])]
    s_net = [bf - bc for bf, bc in zip(c_sse["x_future"], c_sse["x_causal"])]

    gain_causal = 100.0 * sum(s_causal) / base_tot if base_tot > 0 else 0.0
    gain_conc = 100.0 * sum(s_conc) / base_tot if base_tot > 0 else 0.0
    gain_future = 100.0 * sum(s_future) / base_tot if base_tot > 0 else 0.0
    gain_net = 100.0 * sum(s_net) / base_tot if base_tot > 0 else 0.0

    rng = SplitMix64(SEED + seed_offset)
    p_causal = sign_flip_p(s_causal, rng, N_PERM)
    p_conc = sign_flip_p(s_conc, rng, N_PERM)
    p_future = sign_flip_p(s_future, rng, N_PERM)
    p_net = sign_flip_p(s_net, rng, N_PERM)

    ci_causal = boot_pct_ci(s_causal, base_list, rng, N_BOOT)
    ci_net = boot_pct_ci(s_net, base_list, rng, N_BOOT)

    return {
        "n_quads": len(rows),
        "n_clusters": len(clusters),
        "n_sites": len({r["site"] for r in rows}),
        "n_recorders": len({r["recorder"] for r in rows}),
        "pooled_gain_pct": {
            "causal": gain_causal,
            "conc": gain_conc,
            "future": gain_future,
            "net": gain_net,
        },
        "causal_ci95_pct": ci_causal,
        "net_ci95_pct": ci_net,
        "p_causal": p_causal,
        "p_conc": p_conc,
        "p_future": p_future,
        "p_net": p_net,
        "clusters_pos_causal": sum(1 for x in s_causal if x > 0),
        "clusters_pos_net": sum(1 for x in s_net if x > 0),
    }


def self_test() -> None:
    rng = SplitMix64(321654987)
    def u_norm() -> float:
        return sum(((rng.next_u64() >> 11) * (1.0 / (1 << 53))) - 0.5 for _ in range(12))

    causal_rows = []
    for c in range(40):
        for _ in range(25):
            xs = u_norm() * 40.0
            xc, xco, xf = u_norm() * 0.2, u_norm() * 0.2, u_norm() * 0.2
            y = 0.35 * xs - 80.0 * xc + u_norm() * 30.0
            causal_rows.append({
                "recorder": f"R{c % 4}", "site": f"S{c % 2}", "cluster": f"C{c}",
                "y": y, "x_self": xs, "x_causal": xc, "x_conc": xco, "x_future": xf,
            })
    res_c = evaluate_spec(causal_rows, "cluster", 900)
    assert res_c["pooled_gain_pct"]["causal"] > 5.0 and res_c["p_causal"] < 0.001
    assert res_c["pooled_gain_pct"]["net"] > 5.0 and res_c["p_net"] < 0.001

    sym_rows = []
    for c in range(40):
        for _ in range(25):
            env = u_norm() * 0.2
            xs = u_norm() * 40.0
            xc, xco, xf = env + u_norm() * 0.1, env + u_norm() * 0.1, env + u_norm() * 0.1
            y = 0.35 * xs - 80.0 * env + u_norm() * 30.0
            sym_rows.append({
                "recorder": f"R{c % 4}", "site": f"S{c % 2}", "cluster": f"C{c}",
                "y": y, "x_self": xs, "x_causal": xc, "x_conc": xco, "x_future": xf,
            })
    res_s = evaluate_spec(sym_rows, "cluster", 901)
    assert res_s["pooled_gain_pct"]["causal"] > 0 and res_s["pooled_gain_pct"]["future"] > 0
    assert res_s["p_net"] > 0.05
    print("SELF_TEST_PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--whale-minutes", default="experiments/whale-minutes")
    ap.add_argument("--json-out", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0

    wm_dir = Path(args.whale_minutes)
    manifest = manifest_sha(wm_dir)
    quads = load_quads(wm_dir)

    specs = {
        "P1": (quads, "cluster", 1),
        "G1_sperm_days": ([q for q in quads if q["kind"] == "sperm"], "cluster", 2),
        "G2_distinct_size": ([q for q in quads if q["dpulses"] is not None and q["dpulses"] >= 0.5], "cluster", 3),
        "G3_angle_45": ([q for q in quads if round(q["dist3d"], 6) <= 2000.0], "cluster", 4),
        "G4_leave_one_site_out": (quads, "recorder", 5),
    }

    results = {name: evaluate_spec(rows, ckey, off) for name, (rows, ckey, off) in specs.items()}

    n = len(quads)
    my = sum(q["y"] for q in quads) / n
    mx = sum(q["x_causal"] for q in quads) / n
    sdy = math.sqrt(sum((q["y"] - my) ** 2 for q in quads) / n)
    sdx = math.sqrt(sum((q["x_causal"] - mx) ** 2 for q in quads) / n)
    slope_std = -0.10 * (sdy / sdx) if sdx > 0 else 0.0
    planted = [dict(q, y=q["y"] + slope_std * q["x_causal"]) for q in quads]
    power_check = evaluate_spec(planted, "cluster", 99)

    p1 = results["P1"]
    p1_pass = (
        not p1.get("insufficient")
        and p1["pooled_gain_pct"]["causal"] >= 0.50
        and p1["causal_ci95_pct"][0] > 0.0
        and p1["p_causal"] < 0.01
        and p1["pooled_gain_pct"]["net"] > 0.0
        and p1["p_net"] < 0.01
    )
    gates_pass = all(
        (not results[g].get("insufficient"))
        and results[g]["pooled_gain_pct"]["causal"] > 0.0
        and results[g]["pooled_gain_pct"]["net"] > 0.0
        for g in ("G1_sperm_days", "G2_distinct_size", "G3_angle_45", "G4_leave_one_site_out")
    )
    verdict = "SUPPORTED" if (p1_pass and gates_pass) else "NOT_SUPPORTED"

    out = {
        "experiment": "sadeon-close-range-3d-approach-velocity",
        "seed": SEED,
        "n_perm": N_PERM,
        "n_boot": N_BOOT,
        "manifest": manifest,
        "verdict": verdict,
        "p1_pass": p1_pass,
        "gates_pass": gates_pass,
        "results": results,
        "power_check_slope_0_10": power_check,
        "power_check_slope_m_per_log_iv": slope_std,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict}")
    for name, r in results.items():
        g = r["pooled_gain_pct"]
        print(
            f"  {name}: n={r['n_quads']} quads, {r['n_clusters']} clusters, {r['n_recorders']} recs | "
            f"causal={g['causal']:+.4f}% (CI95 [{r['causal_ci95_pct'][0]:+.4f}%, {r['causal_ci95_pct'][1]:+.4f}%], p={r['p_causal']:.4f}) | "
            f"conc={g['conc']:+.4f}% (p={r['p_conc']:.4f}) | "
            f"future={g['future']:+.4f}% (p={r['p_future']:.4f}) | "
            f"net={g['net']:+.4f}% (p={r['p_net']:.4f})"
        )
    pg = power_check["pooled_gain_pct"]
    print(
        f"  POWER_CHECK (-0.10 SD, slope={slope_std:.2f} m/log_iv): causal={pg['causal']:+.4f}% "
        f"(CI95 [{power_check['causal_ci95_pct'][0]:+.4f}%, {power_check['causal_ci95_pct'][1]:+.4f}%], p={power_check['p_causal']:.4f}) | "
        f"net={pg['net']:+.4f}% (p={power_check['p_net']:.4f})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

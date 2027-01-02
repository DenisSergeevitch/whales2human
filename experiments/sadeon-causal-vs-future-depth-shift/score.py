#!/usr/bin/env python3
"""Stage 4 Listener Test: Does Whale A's minute-to-minute 3D depth shift predict
Whale B's next-minute depth shift beyond B's own prior vertical velocity and an
unheard-future control?

Pure Python 3.11+ standard library only. Deterministic SplitMix64 RNG.
Uses committed T-2986 four-channel seafloor tracks (experiments/whale-minutes/).
"""

from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010202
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


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()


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


def manifest_sha(wm_dir: Path) -> dict[str, object]:
    days_sha = sha256_file(wm_dir / "days.csv")
    h = hashlib.sha256()
    count = 0
    for sub in ("recordings", "whales", "minutes"):
        for fp in sorted((wm_dir / sub).glob("*.csv.gz")):
            h.update(f"{sub}/{fp.name}:{sha256_file(fp)}\n".encode("utf-8"))
            count += 1
    assert count == 96, f"Expected 96 .csv.gz files in whale-minutes, got {count}"
    return {"days_csv_sha256": days_sha, "tables_manifest_sha256": h.hexdigest(), "gz_files": count}


def load_quads(wm_dir: Path) -> list[dict]:
    day_kind = {}
    with (wm_dir / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            day_kind[(r["recorder"], r["day"])] = r["kind"]

    quads = []
    for wf in sorted((wm_dir / "whales").glob("*.csv.gz")):
        rec_name = wf.name[:-7]
        site = rec_name[:3]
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
                d = pf(r["depth"])
                if b is None or d is None:
                    continue
                m = int(r["minute"])
                mins[key][m] = (b, d)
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
                        if (
                            (t - 1) in ma and (t + 1) in ma and (t + 2) in ma
                            and (t - 1) in mb and t in mb and (t + 1) in mb
                        ):
                            ang = ang_diff(ma[t][0], mb[t][0])
                            if ang < 15.0:
                                continue
                            quads.append({
                                "recorder": rec_name,
                                "site": site,
                                "day": day,
                                "cluster": f"{rec_name}|{day}",
                                "kind": eff_kind,
                                "angle": ang,
                                "dpulses": dpulses,
                                "y": mb[t + 1][1] - mb[t][1],
                                "x_self": mb[t][1] - mb[t - 1][1],
                                "x_causal": ma[t][1] - ma[t - 1][1],
                                "x_conc": ma[t + 1][1] - ma[t][1],
                                "x_future": ma[t + 2][1] - ma[t + 1][1],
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
    obs = abs(sum(vals) / n)
    ge = 0
    for _ in range(n_perm):
        s = 0.0
        for v in vals:
            s += v * rng.sign()
        if abs(s / n) >= obs - 1e-15:
            ge += 1
    return (ge + 1) / (n_perm + 1)


def boot_ci(vals: list[float], rng: SplitMix64, n_boot: int) -> list[float]:
    n = len(vals)
    if n == 0:
        return [0.0, 0.0]
    means = []
    for _ in range(n_boot):
        s = 0.0
        for _ in range(n):
            s += vals[rng.below(n)]
        means.append(s / n)
    means.sort()
    return [means[int(0.025 * n_boot)], means[int(0.975 * n_boot)]]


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

    pooled_sse = {m: 0.0 for m in models}
    c_mse = {m: [] for m in models}

    for c in clusters:
        c_rows = by_c[c]
        nc = len(c_rows)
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
            pooled_sse[m] += sse
            c_mse[m].append(sse / nc)

    base_sse = pooled_sse[None]
    pooled_gain_pct = {
        "causal": 100.0 * (base_sse - pooled_sse["x_causal"]) / base_sse if base_sse > 0 else 0.0,
        "conc": 100.0 * (base_sse - pooled_sse["x_conc"]) / base_sse if base_sse > 0 else 0.0,
        "future": 100.0 * (base_sse - pooled_sse["x_future"]) / base_sse if base_sse > 0 else 0.0,
    }

    d_causal = [b0 - bc for b0, bc in zip(c_mse[None], c_mse["x_causal"])]
    d_conc = [b0 - bc for b0, bc in zip(c_mse[None], c_mse["x_conc"])]
    d_future = [b0 - bf for b0, bf in zip(c_mse[None], c_mse["x_future"])]
    d_net = [bf - bc for bf, bc in zip(c_mse["x_future"], c_mse["x_causal"])]

    rng = SplitMix64(SEED + seed_offset)
    mean_c = sum(d_causal) / len(d_causal)
    mean_conc = sum(d_conc) / len(d_conc)
    mean_f = sum(d_future) / len(d_future)
    mean_net = sum(d_net) / len(d_net)

    p_causal = sign_flip_p(d_causal, rng, N_PERM)
    p_conc = sign_flip_p(d_conc, rng, N_PERM)
    p_future = sign_flip_p(d_future, rng, N_PERM)
    p_net = sign_flip_p(d_net, rng, N_PERM)

    ci_causal = boot_ci(d_causal, rng, N_BOOT)
    ci_net = boot_ci(d_net, rng, N_BOOT)

    return {
        "n_quads": len(rows),
        "n_clusters": len(clusters),
        "n_sites": len({r["site"] for r in rows}),
        "n_recorders": len({r["recorder"] for r in rows}),
        "pooled_mse_base": base_sse / len(rows),
        "pooled_gain_pct": pooled_gain_pct,
        "delta_causal_mean": mean_c,
        "delta_causal_ci95": ci_causal,
        "delta_causal_p": p_causal,
        "delta_causal_pos": sum(1 for x in d_causal if x > 0),
        "delta_conc_mean": mean_conc,
        "delta_conc_p": p_conc,
        "delta_future_mean": mean_f,
        "delta_future_p": p_future,
        "delta_net_mean": mean_net,
        "delta_net_ci95": ci_net,
        "delta_net_p": p_net,
        "delta_net_pos": sum(1 for x in d_net if x > 0),
    }


def self_test() -> None:
    rng = SplitMix64(999111222)
    def u_norm() -> float:
        return sum(((rng.next_u64() >> 11) * (1.0 / (1 << 53))) - 0.5 for _ in range(12))

    # 1. Synthetic causal listener: y = 0.35*x_self + 0.45*x_causal + noise (x_future independent)
    causal_rows = []
    for c in range(40):
        for _ in range(30):
            xs = u_norm() * 20.0
            xc = u_norm() * 20.0
            xco = u_norm() * 20.0
            xf = u_norm() * 20.0
            y = 0.35 * xs + 0.45 * xc + u_norm() * 10.0
            causal_rows.append({
                "recorder": f"R{c % 4}", "site": f"S{c % 2}", "cluster": f"C{c}",
                "y": y, "x_self": xs, "x_causal": xc, "x_conc": xco, "x_future": xf,
            })
    res_c = evaluate_spec(causal_rows, "cluster", 900)
    assert res_c["pooled_gain_pct"]["causal"] > 10.0, f"Causal gain too low: {res_c}"
    assert res_c["delta_causal_mean"] > 0 and res_c["delta_causal_p"] < 0.001
    assert res_c["delta_net_mean"] > 0 and res_c["delta_net_p"] < 0.001

    # 2. Synthetic time-symmetric shared-environment control: x_causal and x_future equally coupled to y
    sym_rows = []
    for c in range(40):
        for _ in range(30):
            env = u_norm() * 15.0
            xs = u_norm() * 15.0
            xc = env + u_norm() * 8.0
            xf = env + u_norm() * 8.0
            xco = env + u_norm() * 8.0
            y = 0.35 * xs + 0.40 * env + u_norm() * 10.0
            sym_rows.append({
                "recorder": f"R{c % 4}", "site": f"S{c % 2}", "cluster": f"C{c}",
                "y": y, "x_self": xs, "x_causal": xc, "x_conc": xco, "x_future": xf,
            })
    res_s = evaluate_spec(sym_rows, "cluster", 901)
    assert res_s["delta_causal_mean"] > 0 and res_s["delta_future_mean"] > 0
    assert res_s["delta_net_p"] > 0.05, f"Symmetric control wrongly flagged causal > future: {res_s}"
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
        "G3_angle_45": ([q for q in quads if q["angle"] >= 45.0], "cluster", 4),
        "G4_leave_one_recorder_out": (quads, "recorder", 5),
    }

    results = {}
    for name, (rows, ckey, off) in specs.items():
        results[name] = evaluate_spec(rows, ckey, off)

    p1 = results["P1"]
    p1_pass = (
        not p1.get("insufficient")
        and p1["delta_causal_mean"] > 0
        and p1["delta_causal_p"] < 0.01
        and p1["pooled_gain_pct"]["causal"] >= 0.5
        and p1["delta_net_mean"] > 0
        and p1["delta_net_p"] < 0.01
    )
    gates_pass = all(
        (not results[g].get("insufficient"))
        and results[g]["delta_causal_mean"] > 0
        and results[g]["delta_net_mean"] > 0
        for g in ("G1_sperm_days", "G2_distinct_size", "G3_angle_45", "G4_leave_one_recorder_out")
    )
    verdict = "SUPPORTED" if (p1_pass and gates_pass) else "NOT_SUPPORTED"

    out = {
        "experiment": "sadeon-causal-vs-future-depth-shift",
        "seed": SEED,
        "n_perm": N_PERM,
        "n_boot": N_BOOT,
        "manifest": manifest,
        "verdict": verdict,
        "p1_pass": p1_pass,
        "gates_pass": gates_pass,
        "results": results,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict}")
    for name, r in results.items():
        if r.get("insufficient"):
            print(f"  {name}: INSUFFICIENT (n={r['n_quads']}, clusters={r['n_clusters']})")
        else:
            print(
                f"  {name}: n={r['n_quads']} quads, {r['n_clusters']} clusters, {r['n_recorders']} recs | "
                f"causal={r['pooled_gain_pct']['causal']:+.4f}% (d={r['delta_causal_mean']:+.4f}, p={r['delta_causal_p']:.4f}) | "
                f"future={r['pooled_gain_pct']['future']:+.4f}% (p={r['delta_future_p']:.4f}) | "
                f"net={r['delta_net_mean']:+.4f} (p={r['delta_net_p']:.4f})"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

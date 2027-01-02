#!/usr/bin/env python3
"""Stage 4 Listener Test: Does Whale A's minute-to-minute click-pace shift predict
Whale B's next-minute pace shift beyond B's own prior shift and an unheard-future control?

Pure Python 3.11+ standard library only. Deterministic SplitMix64 RNG.
Uses committed T-2986 four-channel seafloor tracks (experiments/whale-minutes/).
"""

from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010201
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


def manifest_sha(wm_dir: Path) -> dict[str, str]:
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
        by_rec = defaultdict(list)
        with gzip.open(wm_dir / "minutes" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r["recording"], r["whale"])
                if key not in paced:
                    continue
                iv = pf(r["interval"])
                brg = pf(r["bearing"])
                if iv is not None and iv > 0.0 and brg is not None:
                    mins[key][int(r["minute"])] = (iv, brg)

        for rec, w in mins:
            by_rec[rec].append(w)

        for rec in sorted(by_rec):
            wlist = sorted(by_rec[rec])
            if len(wlist) < 2:
                continue
            for wa in wlist:
                for wb in wlist:
                    if wa == wb:
                        continue
                    ma, mb = mins[(rec, wa)], mins[(rec, wb)]
                    day, eff_kind, pa = paced[(rec, wa)]
                    _, _, pb = paced[(rec, wb)]
                    diff_ipi = abs(pa - pb) if (pa is not None and pb is not None) else None
                    for t in sorted(ma):
                        if (t - 1) in ma and (t + 1) in ma and (t + 2) in ma and (t - 1) in mb and t in mb and (t + 1) in mb:
                            ad = ang_diff(ma[t][1], mb[t][1])
                            if ad < 15.0:
                                continue
                            quads.append({
                                "cluster": f"{rec_name}:{day}",
                                "site": site,
                                "kind": eff_kind,
                                "diff_ipi": diff_ipi,
                                "angle": ad,
                                "y": math.log(mb[t + 1][0] / mb[t][0]),
                                "x_self": math.log(mb[t][0] / mb[t - 1][0]),
                                "x_past": math.log(ma[t][0] / ma[t - 1][0]),
                                "x_conc": math.log(ma[t + 1][0] / ma[t][0]),
                                "x_fut": math.log(ma[t + 2][0] / ma[t + 1][0]),
                            })
    assert len(quads) > 0
    return quads


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        if abs(M[col][col]) < 1e-15:
            return [0.0] * n
        inv = 1.0 / M[col][col]
        for j in range(col, n + 1):
            M[col][j] *= inv
        for r in range(n):
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def loco_ols_mse(rows: list[dict], cluster_key: str, x_name: str | None) -> dict[str, tuple[float, int]]:
    """Fast exact leave-one-cluster-out OLS mean squared error per cluster."""
    p = 2 if x_name is None else 3
    by_c = defaultdict(list)
    for r in rows:
        by_c[r[cluster_key]].append(r)

    # Precompute sufficient statistics XtX and Xty per cluster
    g_xtx = [[0.0] * p for _ in range(p)]
    g_xty = [0.0] * p
    c_stats = {}
    for c, arr in by_c.items():
        xtx = [[0.0] * p for _ in range(p)]
        xty = [0.0] * p
        for r in arr:
            xs = (1.0, r["x_self"]) if x_name is None else (1.0, r["x_self"], r[x_name])
            y = r["y"]
            for i in range(p):
                xty[i] += xs[i] * y
                for j in range(p):
                    xtx[i][j] += xs[i] * xs[j]
        c_stats[c] = (xtx, xty)
        for i in range(p):
            g_xty[i] += xty[i]
            for j in range(p):
                g_xtx[i][j] += xtx[i][j]

    out = {}
    for c, arr in by_c.items():
        xtx_c, xty_c = c_stats[c]
        A = [[g_xtx[i][j] - xtx_c[i][j] for j in range(p)] for i in range(p)]
        b = [g_xty[i] - xty_c[i] for i in range(p)]
        beta = solve_linear(A, b)
        se = 0.0
        for r in arr:
            if x_name is None:
                yhat = beta[0] + beta[1] * r["x_self"]
            else:
                yhat = beta[0] + beta[1] * r["x_self"] + beta[2] * r[x_name]
            d = r["y"] - yhat
            se += d * d
        out[c] = (se / len(arr), len(arr))
    return out


def cluster_inference(vals: list[float], seed: int) -> dict:
    n = len(vals)
    if n == 0:
        return {"mean": None, "p_val": None, "pos": 0, "ci95": [None, None]}
    obs = sum(vals) / n
    rng = SplitMix64(seed)
    ge = 0
    for _ in range(N_PERM):
        s = 0.0
        for v in vals:
            s += rng.sign() * v
        if abs(s / n) >= abs(obs) - 1e-15:
            ge += 1
    p_val = (1 + ge) / (N_PERM + 1)
    boots = []
    for _ in range(N_BOOT):
        s = 0.0
        for _k in range(n):
            s += vals[rng.below(n)]
        boots.append(s / n)
    boots.sort()
    lo = boots[int(0.025 * (N_BOOT - 1))]
    hi = boots[int(0.975 * (N_BOOT - 1))]
    return {
        "mean": obs,
        "p_val": p_val,
        "pos": sum(1 for v in vals if v > 0.0),
        "ci95": [lo, hi],
    }


def evaluate_spec(quads: list[dict], spec: str, seed: int) -> dict:
    if spec == "P1":
        rows = quads
        ckey = "cluster"
    elif spec == "G1":
        rows = [r for r in quads if r["kind"] == "sperm"]
        ckey = "cluster"
    elif spec == "G2":
        rows = [r for r in quads if r["diff_ipi"] is not None and r["diff_ipi"] >= 0.5]
        ckey = "cluster"
    elif spec == "G3":
        rows = [r for r in quads if r["angle"] >= 45.0]
        ckey = "cluster"
    elif spec == "G4":
        rows = quads
        ckey = "site"
    else:
        raise ValueError(spec)

    m_base = loco_ols_mse(rows, ckey, None)
    m_caus = loco_ols_mse(rows, ckey, "x_past")
    m_conc = loco_ols_mse(rows, ckey, "x_conc")
    m_fut = loco_ols_mse(rows, ckey, "x_fut")

    keys = sorted(m_base)
    d_caus = [m_base[k][0] - m_caus[k][0] for k in keys]
    d_conc = [m_base[k][0] - m_conc[k][0] for k in keys]
    d_fut = [m_base[k][0] - m_fut[k][0] for k in keys]
    d_net = [dc - df for dc, df in zip(d_caus, d_fut)]

    tot_n = sum(m_base[k][1] for k in keys)
    pool_base = sum(m_base[k][0] * m_base[k][1] for k in keys) / tot_n
    pool_caus = sum(m_caus[k][0] * m_caus[k][1] for k in keys) / tot_n
    pool_conc = sum(m_conc[k][0] * m_conc[k][1] for k in keys) / tot_n
    pool_fut = sum(m_fut[k][0] * m_fut[k][1] for k in keys) / tot_n

    return {
        "units": len(keys),
        "items": tot_n,
        "pooled_mse_base": pool_base,
        "pooled_gain_causal_pct": 100.0 * (pool_base - pool_caus) / pool_base,
        "pooled_gain_conc_pct": 100.0 * (pool_base - pool_conc) / pool_base,
        "pooled_gain_future_pct": 100.0 * (pool_base - pool_fut) / pool_base,
        "causal": cluster_inference(d_caus, seed + 1),
        "concurrent": cluster_inference(d_conc, seed + 2),
        "future": cluster_inference(d_fut, seed + 3),
        "net_causal_minus_future": cluster_inference(d_net, seed + 4),
    }


def run_self_test():
    rng = SplitMix64(12345)
    def unif():
        return (rng.next_u64() / float(1 << 64)) - 0.5

    # 1. Synthetic causal listener: dB(t+1) = -0.3 * dB(t) + 0.5 * dA(t) + noise
    syn_causal = []
    for c in range(20):
        for _ in range(30):
            x_self = unif()
            x_past = unif()
            x_conc = unif()
            x_fut = unif()
            y = -0.3 * x_self + 0.5 * x_past + 0.1 * unif()
            syn_causal.append({
                "cluster": f"C{c:02d}", "site": f"S{c % 8}", "kind": "sperm",
                "diff_ipi": 1.0, "angle": 60.0,
                "y": y, "x_self": x_self, "x_past": x_past, "x_conc": x_conc, "x_fut": x_fut,
            })
    rc = evaluate_spec(syn_causal, "P1", 10)
    assert rc["causal"]["mean"] > 0 and rc["causal"]["p_val"] < 0.01
    assert rc["net_causal_minus_future"]["mean"] > 0 and rc["net_causal_minus_future"]["p_val"] < 0.01

    # 2. Synthetic time-symmetric shared-environment shock: no causal advantage over future
    syn_sym = []
    for c in range(20):
        for _ in range(30):
            env = unif()
            x_self = 0.2 * env + unif()
            x_past = 0.5 * env + 0.2 * unif()
            x_conc = 0.8 * env + 0.2 * unif()
            x_fut = 0.5 * env + 0.2 * unif()
            y = 0.8 * env + 0.2 * unif()
            syn_sym.append({
                "cluster": f"C{c:02d}", "site": f"S{c % 8}", "kind": "sperm",
                "diff_ipi": 1.0, "angle": 60.0,
                "y": y, "x_self": x_self, "x_past": x_past, "x_conc": x_conc, "x_fut": x_fut,
            })
    rs = evaluate_spec(syn_sym, "P1", 20)
    assert rs["concurrent"]["mean"] > rs["causal"]["mean"]
    assert rs["net_causal_minus_future"]["p_val"] > 0.05
    print("SELF_TEST_PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wm-dir", type=Path, default=Path(__file__).resolve().parents[2] / "experiments" / "whale-minutes")
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    msha = manifest_sha(args.wm_dir)
    quads = load_quads(args.wm_dir)
    specs = ["P1", "G1", "G2", "G3", "G4"]
    res = {s: evaluate_spec(quads, s, SEED + i * 1009) for i, s in enumerate(specs)}
    ok = all(
        res[s]["units"] >= 6
        and res[s]["causal"]["mean"] is not None and res[s]["causal"]["mean"] > 0.0 and res[s]["causal"]["p_val"] < 0.01
        and res[s]["net_causal_minus_future"]["mean"] is not None and res[s]["net_causal_minus_future"]["mean"] > 0.0 and res[s]["net_causal_minus_future"]["p_val"] < 0.01
        for s in specs
    )
    out = {"verdict": "SUPPORTED" if ok else "NOT_SUPPORTED", "manifest": msha, "specs": res}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

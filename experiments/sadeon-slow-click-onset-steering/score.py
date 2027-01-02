#!/usr/bin/env python3
"""Stage 4 Listener Test: Do hunting sperm whales steer toward or away from a
male slow-click bout onset across Atlantic seafloor deployments?

Pure Python 3.11+ standard library only. Deterministic SplitMix64 RNG.
Uses committed T-2986 four-channel seafloor tracks (experiments/whale-minutes/).
"""

from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010204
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


def wrap_deg(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0


def ang_diff(a: float, b: float) -> float:
    return abs(wrap_deg(a - b))


def rec_site(rec_name: str) -> str:
    s = "".join(c for c in rec_name.split("-")[0] if c.isalpha())
    return s if s else "AEON"


def manifest_sha(wm_dir: Path) -> dict[str, object]:
    days_sha = sha256_file(wm_dir / "days.csv")
    h = hashlib.sha256()
    count = 0
    for sub in ("recordings", "whales", "minutes", "slow"):
        for fp in sorted((wm_dir / sub).glob("*.csv.gz")):
            h.update(f"{sub}/{fp.name}:{sha256_file(fp)}\n".encode("utf-8"))
            count += 1
    assert count == 128, f"Expected 128 .csv.gz files in whale-minutes, got {count}"
    return {"days_csv_sha256": days_sha, "tables_manifest_sha256": h.hexdigest(), "gz_files": count}


def load_pairs(wm_dir: Path) -> list[dict]:
    day_kind = {}
    with (wm_dir / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            day_kind[(r["recorder"], r["day"])] = r["kind"]

    pairs = []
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
            paced[(rec, w)] = (day, eff_kind)

        mins = defaultdict(dict)
        by_rec = defaultdict(set)
        with gzip.open(wm_dir / "minutes" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r["recording"], r["whale"])
                if key not in paced:
                    continue
                b = pf(r["bearing"])
                if b is None:
                    continue
                mins[key][int(r["minute"])] = b
                by_rec[r["recording"]].add(r["whale"])

        with gzip.open(wm_dir / "slow" / wf.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec = r["recording"]
                if rec not in by_rec:
                    continue
                sb = pf(r["bearing"])
                beg = pf(r["begin"])
                cl = pf(r["clicks"])
                sc = pf(r["scatter"])
                if sb is None or beg is None:
                    continue
                t = int(beg // 60.0)
                for w in sorted(by_rec[rec]):
                    mw = mins[(rec, w)]
                    if (t - 1) not in mw or t not in mw or (t + 1) not in mw:
                        continue
                    sep_t = ang_diff(mw[t], sb)
                    if not (15.0 <= sep_t <= 165.0):
                        continue
                    sep_pre = ang_diff(mw[t - 1], sb)
                    sep_post = ang_diff(mw[t + 1], sb)
                    v_pre = sep_pre - sep_t
                    v_post = sep_t - sep_post
                    delta_steer = v_post - v_pre
                    abs_pre = abs(wrap_deg(mw[t] - mw[t - 1]))
                    abs_post = abs(wrap_deg(mw[t + 1] - mw[t]))
                    day, eff_kind = paced[(rec, w)]
                    pairs.append({
                        "recorder": rec_name,
                        "site": site,
                        "day": day,
                        "cluster": f"{rec_name}|{day}",
                        "kind": eff_kind,
                        "sep_t": sep_t,
                        "slow_clicks": cl if cl is not None else 0.0,
                        "slow_scatter": sc if sc is not None else 999.0,
                        "v_pre": v_pre,
                        "v_post": v_post,
                        "delta_steer": delta_steer,
                        "delta_abs_turn": abs_post - abs_pre,
                    })
    return pairs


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
        if abs(s / n) >= obs - 1e-12:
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
        return {"n_pairs": len(rows), "n_clusters": len(clusters), "insufficient": True}

    c_steer = [sum(r["delta_steer"] for r in by_c[c]) / len(by_c[c]) for c in clusters]
    c_turn = [sum(r["delta_abs_turn"] for r in by_c[c]) / len(by_c[c]) for c in clusters]

    rng = SplitMix64(SEED + seed_offset)
    mean_s = sum(c_steer) / len(c_steer)
    p_s = sign_flip_p(c_steer, rng, N_PERM)
    ci_s = boot_ci(c_steer, rng, N_BOOT)

    mean_t = sum(c_turn) / len(c_turn)
    p_t = sign_flip_p(c_turn, rng, N_PERM)

    return {
        "n_pairs": len(rows),
        "n_clusters": len(clusters),
        "n_sites": len({r["site"] for r in rows}),
        "pooled_delta_steer": sum(r["delta_steer"] for r in rows) / len(rows),
        "cluster_delta_steer": mean_s,
        "cluster_delta_steer_ci95": ci_s,
        "cluster_delta_steer_p": p_s,
        "clusters_pos": sum(1 for x in c_steer if x > 0),
        "cluster_delta_abs_turn": mean_t,
        "cluster_delta_abs_turn_p": p_t,
    }


def self_test() -> None:
    rng = SplitMix64(777333111)
    def u_norm() -> float:
        return sum(((rng.next_u64() >> 11) * (1.0 / (1 << 53))) - 0.5 for _ in range(12))

    # 1. Synthetic steering toward caller (+1.5 deg/min acceleration)
    pos_rows = []
    for c in range(40):
        for _ in range(5):
            pos_rows.append({
                "site": f"S{c % 4}", "cluster": f"C{c}",
                "delta_steer": 1.5 + u_norm() * 1.2,
                "delta_abs_turn": 0.4 + u_norm() * 1.0,
            })
    res_p = evaluate_spec(pos_rows, "cluster", 900)
    assert res_p["cluster_delta_steer"] > 1.0 and res_p["cluster_delta_steer_p"] < 0.001

    # 2. Synthetic constant-drift null (0 deg/min acceleration)
    null_rows = []
    for c in range(40):
        for _ in range(5):
            null_rows.append({
                "site": f"S{c % 4}", "cluster": f"C{c}",
                "delta_steer": u_norm() * 1.2,
                "delta_abs_turn": u_norm() * 1.0,
            })
    res_n = evaluate_spec(null_rows, "cluster", 901)
    assert abs(res_n["cluster_delta_steer"]) < 0.5 and res_n["cluster_delta_steer_p"] > 0.05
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
    pairs = load_pairs(wm_dir)

    specs = {
        "P1": (pairs, "cluster", 1),
        "G1_sperm_days": ([p for p in pairs if p["kind"] == "sperm"], "cluster", 2),
        "G2_clear_bouts": ([p for p in pairs if p["slow_clicks"] >= 7.0 and p["slow_scatter"] <= 0.15], "cluster", 3),
        "G3_mid_angle": ([p for p in pairs if 45.0 <= p["sep_t"] <= 135.0], "cluster", 4),
        "G4_by_site": (pairs, "site", 5),
    }

    results = {name: evaluate_spec(rows, ckey, off) for name, (rows, ckey, off) in specs.items()}
    p1 = results["P1"]
    p1_pass = (
        not p1.get("insufficient")
        and abs(p1["cluster_delta_steer"]) >= 0.50
        and p1["cluster_delta_steer_p"] < 0.01
    )
    sgn = 1.0 if p1.get("cluster_delta_steer", 0.0) >= 0 else -1.0
    gates_pass = all(
        (not results[g].get("insufficient"))
        and (results[g]["cluster_delta_steer"] * sgn >= 0.25)
        for g in ("G1_sperm_days", "G2_clear_bouts", "G3_mid_angle", "G4_by_site")
    )
    verdict = "SUPPORTED" if (p1_pass and gates_pass) else "NOT_SUPPORTED"

    out = {
        "experiment": "sadeon-slow-click-onset-steering",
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
            print(f"  {name}: INSUFFICIENT (n={r['n_pairs']}, clusters={r['n_clusters']})")
        else:
            print(
                f"  {name}: n={r['n_pairs']} pairs, {r['n_clusters']} clusters, {r['n_sites']} sites | "
                f"delta_steer={r['cluster_delta_steer']:+.4f} deg/min (CI95 [{r['cluster_delta_steer_ci95'][0]:+.4f}, {r['cluster_delta_steer_ci95'][1]:+.4f}], p={r['cluster_delta_steer_p']:.4f}, pos={r['clusters_pos']}/{r['n_clusters']}) | "
                f"delta_abs_turn={r['cluster_delta_abs_turn']:+.4f} (p={r['cluster_delta_abs_turn_p']:.4f})"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

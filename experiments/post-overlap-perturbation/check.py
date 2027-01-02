#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/post-overlap-perturbation/results.json.

ZERO imports from score.py. Independently re-parses S19A, tools/coda-pairs.csv, and all 40
no_answer.py null worlds, recomputes every primary estimand, brute-force date-cluster
bootstrap CI, within-stratum permutation p-value, LODO sensitivity, secondary sensitivity,
null-world calibration counts, and decision verdict.
"""

import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ESTIMANDS = ("P1_Delta_tempo", "P2_Delta_abs_tempo", "P3_Delta_switch")
TOL = 1e-12
SW106A_CUTOFF_S = 30625.0
HEBREW_MONTH_NUM = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}


def canonical_date(val: str) -> str:
    txt = val.strip()
    toks = txt.split("-")
    if len(toks) == 3 and len(toks[2]) == 4 and toks[2].isdigit():
        d, m, y = toks
        m_num = HEBREW_MONTH_NUM.get(m, m)
        if d.isdigit() and m_num.isdigit():
            return f"{int(d):02d}-{int(m_num):02d}-{y}"
    return txt


def read_s06_cutoffs(repo_root: Path) -> dict[str, float]:
    import ast

    src = (repo_root / "tools" / "s06.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    end_dict = None
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "END":
                    end_dict = ast.literal_eval(node.value)
                    break
    if not isinstance(end_dict, dict):
        sys.exit("Could not parse END dict from tools/s06.py")
    out = {}
    for k, v in end_dict.items():
        short = "sw" + k.split("_", 1)[1] if "_" in k else k
        out[short] = float(v)
    if out.get("sw106a") != SW106A_CUTOFF_S:
        sys.exit(f"Unexpected sw106a cutoff in tools/s06.py: {out.get('sw106a')}")
    return out


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def read_second_copy_ids(s19a_path: Path, pairs_csv: Path) -> tuple[int, set[str]]:
    drop_lines = set()
    with pairs_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["table"] != "S19A":
                continue
            ct = int(row["click_twice"]) if row["click_twice"] else 0
            ln = int(row["line"])
            ol = int(row["other_line"])
            drop_lines.add(ct if ct > 0 else (ln if ln >= ol else ol))

    drop_ids = set()
    with s19a_path.open("r", encoding="utf-8", newline="") as fh:
        for lineno, row in enumerate(csv.DictReader(fh), start=2):
            if lineno in drop_lines:
                drop_ids.add(row["codaNUM2018"])
    return len(drop_lines), drop_ids


def load_transitions(
    csv_path: Path,
    drop_ids: set[str],
    type_field: str,
    gap_limit: float,
    normalize_dates: bool = True,
    cutoffs: dict[str, float] | None = None,
) -> tuple[list[tuple], dict]:
    raw = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            ts = float(r["TsTo"])
            du = float(r["Duration"])
            dval = canonical_date(r["Date"]) if normalize_dates else r["Date"]
            raw.append(
                (
                    i,
                    r["Tag"],
                    dval,
                    r["Bout"],
                    r["Whale"],
                    r["Focal"].strip(),
                    ts,
                    du,
                    ts + du,
                    int(float(r["nClicks"])) if r["nClicks"] else 0,
                    r["codaNUM2018"],
                    r[type_field].strip(),
                    r.get("overlap_pair", "").strip(),
                )
            )

    post_detach_excl = 0
    if cutoffs is not None:
        kept_att = []
        for rec in raw:
            c = cutoffs.get(rec[1])
            if c is not None and rec[6] >= c:
                post_detach_excl += 1
                continue
            kept_att.append(rec)
        working = kept_att
    else:
        working = raw

    # Single-tag near-duplicate filter
    by_tag = defaultdict(list)
    for rec in working:
        by_tag[rec[1]].append(rec)
    dup_idx = set()
    for tag, recs in by_tag.items():
        recs.sort(key=lambda x: (x[6], x[0]))
        kept = []
        for rec in recs:
            found = False
            for k in reversed(kept):
                if rec[6] - k[6] >= 0.05:
                    break
                if rec[5] == k[5] and rec[4] == k[4] and rec[9] == k[9] and abs(rec[7] - k[7]) < 0.05:
                    found = True
                    break
            if found:
                dup_idx.add(rec[0])
            else:
                kept.append(rec)

    clean = [rec for rec in working if rec[0] not in dup_idx]

    nf_map = defaultdict(list)
    focal_by_bout = defaultdict(list)
    focal_cnt = 0
    for rec in clean:
        if rec[5] != "1.0":
            nf_map[rec[1]].append((rec[6], rec[8], rec[0]))
        elif rec[7] > 0.0:
            focal_cnt += 1
            focal_by_bout[(rec[2], rec[1], rec[3], rec[4])].append(rec)

    for tag in nf_map:
        nf_map[tag].sort()

    trans = []
    excl_two_tag = 0
    ov_col_cnt = 0
    for bkey in sorted(focal_by_bout):
        seq = sorted(focal_by_bout[bkey], key=lambda x: (x[6], x[0]))
        nf_list = nf_map.get(bkey[1], [])
        for a, b in zip(seq, seq[1:]):
            gap = b[6] - a[8]
            if gap <= 0.0 or gap > gap_limit:
                continue
            if not a[11] or not b[11]:
                continue
            if a[10] in drop_ids:
                excl_two_tag += 1
                continue
            ov = 0
            for ns, ne, ni in nf_list:
                if ns >= a[8]:
                    break
                if ni != a[0] and ne > a[6]:
                    ov = 1
                    break
            if a[12]:
                ov_col_cnt += 1
            dt = math.log(b[7]) - math.log(a[7])
            sw = 1.0 if b[11] != a[11] else 0.0
            trans.append((a[2], a[1], a[11], ov, dt, abs(dt), sw))

    meta = {
        "total_rows": len(raw),
        "post_detachment_rows_excluded": post_detach_excl,
        "single_tag_dups_removed": len(dup_idx),
        "focal_rows": focal_cnt,
        "excluded_two_tag_transitions": excl_two_tag,
        "eligible_transitions": len(trans),
        "overlapped_transitions": sum(t[3] for t in trans),
        "non_overlapped_transitions": sum(1 - t[3] for t in trans),
        "overlap_pair_col_count": ov_col_cnt,
    }
    return trans, meta


def stratified_contrast(trans: list[tuple]) -> tuple[dict[str, float | None], dict]:
    groups = defaultdict(list)
    for t in trans:
        groups[(t[0], t[1], t[2])].append(t)

    w_tot = 0.0
    acc = [0.0, 0.0, 0.0]
    inf_s = 0
    inf_t = 0
    inf_ov = 0
    inf_dates = set()
    for k, items in groups.items():
        o1 = [x for x in items if x[3] == 1]
        o0 = [x for x in items if x[3] == 0]
        n1, n0 = len(o1), len(o0)
        if n1 == 0 or n0 == 0:
            continue
        w = (n1 * n0) / (n1 + n0)
        inf_s += 1
        inf_t += n1 + n0
        inf_ov += n1
        inf_dates.add(k[0])
        w_tot += w
        for j, col in enumerate((4, 5, 6)):
            m1 = sum(x[col] for x in o1) / n1
            m0 = sum(x[col] for x in o0) / n0
            acc[j] += w * (m1 - m0)

    est = {k: (acc[i] / w_tot if w_tot > 0.0 else None) for i, k in enumerate(ESTIMANDS)}
    info = {
        "total_strata": len(groups),
        "informative_strata": inf_s,
        "informative_transitions": inf_t,
        "informative_overlapped": inf_ov,
        "informative_non_overlapped": inf_t - inf_ov,
        "informative_dates": sorted(inf_dates),
        "n_informative_dates": len(inf_dates),
        "total_weight": w_tot,
    }
    return est, info


def quantile(vals: list[float], q: float) -> float:
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return s[lo]
    return s[lo] + (pos - lo) * (s[hi] - s[lo])


def brute_force_date_bootstrap(trans: list[tuple], reps: int, seed: int) -> dict:
    """Brute-force date-cluster bootstrap refitting from raw transitions on each draw."""
    dates = sorted({t[0] for t in trans})
    by_date = defaultdict(list)
    for t in trans:
        by_date[t[0]].append(t)

    rng = random.Random(seed)
    n_d = len(dates)
    samples = [[], [], []]
    valid = 0
    for _ in range(reps):
        drawn_trans = []
        for copy_i in range(n_d):
            d = dates[rng.randrange(n_d)]
            for t in by_date[d]:
                drawn_trans.append((f"{copy_i}|{t[0]}", t[1], t[2], t[3], t[4], t[5], t[6]))
        est, info = stratified_contrast(drawn_trans)
        if info["total_weight"] > 0.0:
            valid += 1
            for j, name in enumerate(ESTIMANDS):
                samples[j].append(est[name])

    return {
        "n_dates_resampled": n_d,
        "valid_boot_draws": valid,
        "ci95": {
            name: [quantile(samples[j], 0.025), quantile(samples[j], 0.975)] if valid > 0 else [None, None]
            for j, name in enumerate(ESTIMANDS)
        },
    }


def fast_date_bootstrap(trans: list[tuple], reps: int, seed: int) -> dict:
    dates = sorted({t[0] for t in trans})
    groups = defaultdict(list)
    for t in trans:
        groups[(t[0], t[1], t[2])].append(t)
    by_date = {d: [0.0, 0.0, 0.0, 0.0] for d in dates}
    for (d, _, _), items in groups.items():
        o1 = [x for x in items if x[3] == 1]
        o0 = [x for x in items if x[3] == 0]
        n1, n0 = len(o1), len(o0)
        if n1 == 0 or n0 == 0:
            continue
        w = (n1 * n0) / (n1 + n0)
        by_date[d][0] += w
        for j, col in enumerate((4, 5, 6), start=1):
            by_date[d][j] += w * (sum(x[col] for x in o1) / n1 - sum(x[col] for x in o0) / n0)
    arr = [tuple(by_date[d]) for d in dates]
    rng = random.Random(seed)
    n_d = len(dates)
    samples = [[], [], []]
    valid = 0
    for _ in range(reps):
        wt = a0 = a1 = a2 = 0.0
        for _ in range(n_d):
            w, b0, b1, b2 = arr[rng.randrange(n_d)]
            wt += w
            a0 += b0
            a1 += b1
            a2 += b2
        if wt > 0.0:
            valid += 1
            samples[0].append(a0 / wt)
            samples[1].append(a1 / wt)
            samples[2].append(a2 / wt)
    return {
        "n_dates_resampled": n_d,
        "valid_boot_draws": valid,
        "ci95": {
            name: [quantile(samples[j], 0.025), quantile(samples[j], 0.975)] if valid > 0 else [None, None]
            for j, name in enumerate(ESTIMANDS)
        },
    }


def perm_test(trans: list[tuple], obs: dict[str, float | None], reps: int, seed: int) -> dict[str, float | None]:
    groups = defaultdict(list)
    for t in trans:
        groups[(t[0], t[1], t[2])].append(t)
    strata = []
    w_tot = 0.0
    for k in sorted(groups):
        items = groups[k]
        n = len(items)
        n1 = sum(x[3] for x in items)
        n0 = n - n1
        if n1 == 0 or n0 == 0:
            continue
        w = (n1 * n0) / n
        w_tot += w
        vals = [(x[4], x[5], x[6]) for x in items]
        tots = (sum(v[0] for v in vals), sum(v[1] for v in vals), sum(v[2] for v in vals))
        strata.append((n, n1, vals, tots))

    if w_tot == 0.0:
        return {k: None for k in ESTIMANDS}

    rng = random.Random(seed)
    obs_abs = [abs(obs[k]) for k in ESTIMANDS]
    ge = [0, 0, 0]
    for _ in range(reps):
        num = [0.0, 0.0, 0.0]
        for n, n1, vals, tots in strata:
            pick = rng.sample(range(n), n1)
            s0 = s1 = s2 = 0.0
            for idx in pick:
                v0, v1, v2 = vals[idx]
                s0 += v0
                s1 += v1
                s2 += v2
            fr = n1 / n
            num[0] += s0 - fr * tots[0]
            num[1] += s1 - fr * tots[1]
            num[2] += s2 - fr * tots[2]
        for j in range(3):
            if abs(num[j] / w_tot) >= obs_abs[j] - 1e-15:
                ge[j] += 1
    return {k: (1 + ge[i]) / (reps + 1) for i, k in enumerate(ESTIMANDS)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Independent verifier for post-overlap-perturbation.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Root directory containing S19A/ and S01/ published CSVs (used when explicit file paths are omitted).",
    )
    parser.add_argument("--s19a", type=Path, default=None)
    parser.add_argument("--dialogues", type=Path, default=None)
    parser.add_argument("--dominica", type=Path, default=None)
    parser.add_argument("--coda-pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    parser.add_argument("--null-dir", type=Path, default=Path("/tmp/post-overlap-nulls"))
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/post-overlap-perturbation/results.json"),
    )
    args = parser.parse_args()

    if args.data_dir is not None:
        if args.s19a is None:
            args.s19a = args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
        if args.dialogues is None:
            args.dialogues = args.data_dir / "S01" / "sperm-whale-dialogues.csv"
        if args.dominica is None:
            args.dominica = args.data_dir / "S01" / "DominicaCodas.csv"
    if args.s19a is None or args.dialogues is None or args.dominica is None:
        sys.exit("Pass --data-dir DIR (containing S19A/ and S01/) or explicit --s19a, --dialogues, --dominica paths.")

    repo_root = Path(__file__).resolve().parents[2]
    coda_pairs_path = args.coda_pairs if args.coda_pairs.is_absolute() else repo_root / args.coda_pairs
    results_path = args.results if args.results.is_absolute() else repo_root / args.results

    data = json.loads(results_path.read_text(encoding="utf-8"))
    max_diff = 0.0

    def check_float(label: str, a: float | None, b: float | None) -> None:
        nonlocal max_diff
        if a is None or b is None:
            if a != b:
                sys.exit(f"MISMATCH {label}: {a} vs {b}")
            return
        diff = abs(a - b)
        if diff > max_diff:
            max_diff = diff
        if diff > TOL:
            sys.exit(f"MISMATCH {label}: {a} vs {b} (diff={diff})")

    def check_eq(label: str, a, b) -> None:
        if a != b:
            sys.exit(f"MISMATCH {label}: {a!r} vs {b!r}")

    # 1. Verify SHA-256 hashes
    check_eq("sha.S19A", file_sha(args.s19a), data["inputs_sha256"]["S19A"])
    check_eq("sha.dialogues", file_sha(args.dialogues), data["inputs_sha256"]["dialogues"])
    check_eq("sha.DominicaCodas", file_sha(args.dominica), data["inputs_sha256"]["DominicaCodas"])

    # 2. Verify coda-pairs exclusion count
    n_lines, drop_ids = read_second_copy_ids(args.s19a, coda_pairs_path)
    check_eq("coda_pairs_excluded_lines", n_lines, data["coda_pairs_excluded_lines"])
    check_eq("coda_pairs_excluded_coda_nums", len(drop_ids), data["coda_pairs_excluded_coda_nums"])

    params = data["parameters"]
    boot_reps = params["boot_reps"]
    perm_reps = params["perm_reps"]
    boot_seed = params["boot_seed"]
    perm_seed = params["perm_seed"]
    alpha = params["alpha_bonferroni"]

    s06_cutoffs = read_s06_cutoffs(repo_root)

    def verify_real_block(
        prefix: str,
        block: dict,
        normalize_dates: bool,
        cutoffs: dict[str, float] | None,
    ) -> tuple[dict, dict, dict, dict, dict]:
        trans, meta = load_transitions(
            args.s19a,
            drop_ids,
            "guy_coda_type",
            params["max_gap_s"],
            normalize_dates=normalize_dates,
            cutoffs=cutoffs,
        )
        check_eq(f"{prefix}.meta", meta, block["meta"])
        est, info = stratified_contrast(trans)
        for k in (
            "total_strata",
            "informative_strata",
            "informative_transitions",
            "informative_overlapped",
            "informative_non_overlapped",
            "informative_dates",
            "n_informative_dates",
        ):
            check_eq(f"{prefix}.strata.{k}", info[k], block["strata"][k])
        check_float(f"{prefix}.strata.total_weight", info["total_weight"], block["strata"]["total_weight"])
        for k in ESTIMANDS:
            check_float(f"{prefix}.est.{k}", est[k], block["estimates"][k])

        boot = brute_force_date_bootstrap(trans, boot_reps, boot_seed)
        check_eq(f"{prefix}.boot.valid", boot["valid_boot_draws"], block["bootstrap"]["valid_boot_draws"])
        for k in ESTIMANDS:
            check_float(f"{prefix}.ci_lo.{k}", boot["ci95"][k][0], block["bootstrap"]["ci95"][k][0])
            check_float(f"{prefix}.ci_hi.{k}", boot["ci95"][k][1], block["bootstrap"]["ci95"][k][1])

        perm = perm_test(trans, est, perm_reps, perm_seed)
        for k in ESTIMANDS:
            check_float(f"{prefix}.p_perm.{k}", perm[k], block["permutation"]["p_perm"][k])

        # Verify LODO sensitivity
        lodo_vals = {k: [] for k in ESTIMANDS}
        for d in info["informative_dates"]:
            sub = [t for t in trans if t[0] != d]
            e_d, i_d = stratified_contrast(sub)
            check_eq(f"{prefix}.lodo.{d}.strata", i_d["informative_strata"], block["lodo"]["per_date"][d]["informative_strata"])
            for k in ESTIMANDS:
                check_float(f"{prefix}.lodo.{d}.{k}", e_d[k], block["lodo"]["per_date"][d]["estimates"][k])
                if e_d[k] is not None:
                    lodo_vals[k].append(e_d[k])
        for k in ESTIMANDS:
            check_float(f"{prefix}.lodo.min.{k}", min(lodo_vals[k]), block["lodo"]["summary"][k]["min"])
            check_float(f"{prefix}.lodo.max.{k}", max(lodo_vals[k]), block["lodo"]["summary"][k]["max"])
            sign_ok = all(v > 0 for v in lodo_vals[k]) if est[k] > 0 else all(v < 0 for v in lodo_vals[k])
            check_eq(f"{prefix}.lodo.sign.{k}", sign_ok, block["lodo"]["summary"][k]["sign_preserved"])
        return meta, info, est, boot, perm

    def verify_suite(
        prefix: str,
        real_block: dict,
        sens_block: dict,
        null_block: dict,
        dec_block: dict,
        normalize_dates: bool,
        cutoffs: dict[str, float] | None,
    ) -> tuple[dict, str]:
        meta, _info, real_est, real_boot, real_perm = verify_real_block(
            f"{prefix}.real", real_block, normalize_dates=normalize_dates, cutoffs=cutoffs
        )

        # Secondary sensitivity checks
        for sname, tcol, glim in (("decision_tree_coda_type", "decision_tree_coda_type", 10.0), ("max_gap_5s", "guy_coda_type", 5.0)):
            st, sm = load_transitions(
                args.s19a, drop_ids, tcol, glim, normalize_dates=normalize_dates, cutoffs=cutoffs
            )
            check_eq(f"{prefix}.sens.{sname}.meta", sm, sens_block[sname]["meta"])
            se, _ = stratified_contrast(st)
            sb = fast_date_bootstrap(st, boot_reps, boot_seed)
            sp = perm_test(st, se, perm_reps, perm_seed)
            for k in ESTIMANDS:
                check_float(f"{prefix}.sens.{sname}.est.{k}", se[k], sens_block[sname]["estimates"][k])
                check_float(f"{prefix}.sens.{sname}.ci_lo.{k}", sb["ci95"][k][0], sens_block[sname]["bootstrap"]["ci95"][k][0])
                check_float(f"{prefix}.sens.{sname}.ci_hi.{k}", sb["ci95"][k][1], sens_block[sname]["bootstrap"]["ci95"][k][1])
                check_float(f"{prefix}.sens.{sname}.p.{k}", sp[k], sens_block[sname]["permutation"]["p_perm"][k])

        # All 40 no_answer.py null worlds (20 turned + 20 family)
        null_fa = {w: {k: 0 for k in ESTIMANDS} for w in ("turned", "family")}
        null_ge_real = {w: {k: 0 for k in ESTIMANDS} for w in ("turned", "family")}
        for world in ("turned", "family"):
            any_fa_cnt = 0
            for idx in range(1, 21):
                wname = f"{world}{idx:02d}"
                rec = null_block[world]["worlds"][idx - 1]
                check_eq(f"{prefix}.{wname}.name", wname, rec["world"])
                wt, wm = load_transitions(
                    args.null_dir / wname / "retag.csv",
                    drop_ids,
                    "guy_coda_type",
                    params["max_gap_s"],
                    normalize_dates=normalize_dates,
                    cutoffs=cutoffs,
                )
                check_eq(f"{prefix}.{wname}.eligible", wm["eligible_transitions"], rec["eligible_transitions"])
                check_eq(f"{prefix}.{wname}.overlapped", wm["overlapped_transitions"], rec["overlapped_transitions"])
                we, wi = stratified_contrast(wt)
                check_eq(f"{prefix}.{wname}.strata", wi["informative_strata"], rec["informative_strata"])
                wb = fast_date_bootstrap(wt, boot_reps, boot_seed)
                wp = perm_test(wt, we, perm_reps, perm_seed)
                world_any = False
                for k in ESTIMANDS:
                    check_float(f"{prefix}.{wname}.est.{k}", we[k], rec["estimates"][k])
                    check_float(f"{prefix}.{wname}.ci_lo.{k}", wb["ci95"][k][0], rec["ci95"][k][0])
                    check_float(f"{prefix}.{wname}.ci_hi.{k}", wb["ci95"][k][1], rec["ci95"][k][1])
                    check_float(f"{prefix}.{wname}.p.{k}", wp[k], rec["p_perm"][k])
                    ci = wb["ci95"][k]
                    alarm = we[k] is not None and wp[k] is not None and wp[k] < alpha and (ci[0] > 0.0 or ci[1] < 0.0)
                    check_eq(f"{prefix}.{wname}.alarm.{k}", alarm, rec["alarms"][k])
                    if alarm:
                        null_fa[world][k] += 1
                        world_any = True
                    if we[k] is not None and abs(we[k]) >= abs(real_est[k]):
                        null_ge_real[world][k] += 1
                if world_any:
                    any_fa_cnt += 1
            check_eq(f"{prefix}.null.{world}.any_fa", any_fa_cnt, null_block[world]["any_estimand_false_alarms"])
            for k in ESTIMANDS:
                check_eq(f"{prefix}.null.{world}.fa.{k}", null_fa[world][k], null_block[world]["summary"][k]["false_alarms"])
                check_eq(f"{prefix}.null.{world}.cal_pass.{k}", null_fa[world][k] <= 2, null_block[world]["summary"][k]["calibration_pass"])

        # Decision logic and verdict
        any_sup = False
        for k in ESTIMANDS:
            cal_ok = (null_fa["turned"][k] <= 2) and (null_fa["family"][k] <= 2)
            perm_ok = real_perm[k] < alpha
            ci = real_boot["ci95"][k]
            ci_ok = (ci[0] > 0.0) or (ci[1] < 0.0)
            exc_ok = (null_ge_real["turned"][k] <= 1) and (null_ge_real["family"][k] <= 1)
            lodo_ok = real_block["lodo"]["summary"][k]["sign_preserved"]
            sup = cal_ok and perm_ok and ci_ok and exc_ok and lodo_ok
            if sup:
                any_sup = True
            dec_k = dec_block["per_estimand"][k]
            check_eq(f"{prefix}.dec.{k}.supported", sup, dec_k["supported"])
            check_eq(f"{prefix}.dec.{k}.turned_ge", null_ge_real["turned"][k], dec_k["turned_abs_ge_real"])
            check_eq(f"{prefix}.dec.{k}.family_ge", null_ge_real["family"][k], dec_k["family_abs_ge_real"])

        expected_verdict = "SUPPORTED_PERTURBATION" if any_sup else "NULL_OR_NO_ANSWER_ARTIFACT"
        expected_dest = (
            "theories/current/post-overlap-perturbation.md"
            if any_sup
            else "theories/failed/post-overlap-perturbation.md"
        )
        check_eq(f"{prefix}.decision.verdict", expected_verdict, dec_block["verdict"])
        check_eq(f"{prefix}.decision.destination", expected_dest, dec_block["destination"])
        return meta, expected_verdict

    # 3. Verify primary suite (normalized calendar dates, 14 days)
    primary_meta, expected_verdict = verify_suite(
        "primary",
        data["real_s19a"],
        data["sensitivity"],
        data["null_calibration"],
        data["decision"],
        normalize_dates=True,
        cutoffs=None,
    )

    # 4. Verify post-hoc attachment-screened suite (sw106a TsTo < 30625.0 s, real + 40 null worlds)
    att = data["attachment_screened"]
    check_eq("att.cutoff_s", SW106A_CUTOFF_S, att["sw106a_cutoff_s"])
    att_meta, att_verdict = verify_suite(
        "attachment_screened",
        att["real_s19a"],
        att["sensitivity"],
        att["null_calibration"],
        att["decision"],
        normalize_dates=True,
        cutoffs=s06_cutoffs,
    )
    check_eq(
        "att.transitions_excluded",
        primary_meta["eligible_transitions"] - att_meta["eligible_transitions"],
        att["transitions_excluded_vs_primary"],
    )

    # 5. Verify retained original 17-raw-date-string comparison
    verify_real_block(
        "raw_date",
        data["raw_date_comparison"]["real_s19a"],
        normalize_dates=False,
        cutoffs=None,
    )

    print(
        f"CHECK_PASS max_diff={max_diff:.3e} verdict={expected_verdict} "
        f"att_verdict={att_verdict} worlds=40+40"
    )


if __name__ == "__main__":
    main()

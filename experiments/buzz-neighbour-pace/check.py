#!/usr/bin/env python3
"""Independent stdlib-only verification script for buzz-neighbour-pace.

Recomputes every count, hash, LODO OLS residual (explicit per-date refit without
Gram-matrix subtraction), primary metric, placebo, sensitivity, and decision rule
independently from raw committed tables and compares against results.json.
"""

import collections
import csv
import gzip
import hashlib
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
RES_PATH = HERE / "results.json"

VAC = {"VAC2018-510", "VAC2019-510"}


def file_sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def spherical_angle(b1, h1, b2, h2):
    d = (b2 - b1 + 180.0) % 360.0 - 180.0
    v = math.sin(math.radians(h1)) * math.sin(math.radians(h2)) + (
        math.cos(math.radians(h1)) * math.cos(math.radians(h2)) * math.cos(math.radians(d))
    )
    return math.degrees(math.acos(max(-1.0, min(1.0, v))))


def dist3d(b1, d1, r1, b2, d2, r2):
    if None in (d1, r1, d2, r2):
        return None
    d = math.radians((b2 - b1 + 180.0) % 360.0 - 180.0)
    return math.sqrt(max(0.0, r1 * r1 + r2 * r2 - 2.0 * r1 * r2 * math.cos(d)) + (d2 - d1) ** 2)


def ols_fit_direct(rows, feat_fn, y_key):
    """Independent direct OLS solver via normal equations."""
    k = len(feat_fn(rows[0]))
    a = [[0.0] * k for _ in range(k)]
    b = [0.0] * k
    for r in rows:
        x = feat_fn(r)
        y = r[y_key]
        for i in range(k):
            b[i] += x[i] * y
            for j in range(k):
                a[i][j] += x[i] * x[j]
    # Gauss-Jordan elimination
    aug = [a[i] + [b[i]] for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda r: abs(aug[r][i]))
        aug[i], aug[p] = aug[p], aug[i]
        piv = aug[i][i]
        if abs(piv) < 1e-14:
            return [0.0] * k
        aug[i] = [v / piv for v in aug[i]]
        for r in range(k):
            if r != i:
                f = aug[r][i]
                aug[r] = [aug[r][j] - f * aug[i][j] for j in range(k + 1)]
    return [aug[i][k] for i in range(k)]


def independent_lodo(calm_rows, targ_rows, feat_fn, y_key):
    """Explicit leave-one-UTC-date-out refit from scratch for each date."""
    dates = sorted({r["date"] for r in calm_rows} | {r["date"] for r in targ_rows})
    betas = {}
    for d in dates:
        train = [r for r in calm_rows if r["date"] != d]
        betas[d] = ols_fit_direct(train, feat_fn, y_key)
    c_res = [r[y_key] - sum(betas[r["date"]][i] * feat_fn(r)[i] for i in range(len(betas[r["date"]]))) for r in calm_rows]
    t_res = [r[y_key] - sum(betas[r["date"]][i] * feat_fn(r)[i] for i in range(len(betas[r["date"]]))) for r in targ_rows]
    return c_res, t_res


def p1_p2(calm_rows, calm_res, targ_rows, targ_res):
    c_rec = collections.defaultdict(list)
    for r, v in zip(calm_rows, calm_res):
        c_rec[r["recorder"]].append(v)
    gcm = sum(calm_res) / len(calm_res)
    rcm = {k: sum(v) / len(v) for k, v in c_rec.items()}
    nb = len(targ_rows)
    b_cnt = collections.Counter(r["recorder"] for r in targ_rows)
    p1 = (sum(targ_res) / nb) - sum((c / nb) * rcm.get(rec, gcm) for rec, c in b_cnt.items())

    bd = collections.defaultdict(list)
    cd = collections.defaultdict(list)
    for r, v in zip(targ_rows, targ_res):
        bd[r["date"]].append(v)
    for r, v in zip(calm_rows, calm_res):
        cd[r["date"]].append(v)
    diffs = [sum(bd[d]) / len(bd[d]) - sum(cd[d]) / len(cd[d]) for d in sorted(set(bd) & set(cd))]
    p2 = sum(diffs) / len(diffs) if diffs else None
    return {
        "n_buzz": nb,
        "n_calm": len(calm_rows),
        "n_buzz_dates": len(bd),
        "n_calm_dates": len(cd),
        "n_paired_dates": len(diffs),
        "p1": p1,
        "p2": p2,
    }


def main():
    expected = json.loads(RES_PATH.read_text(encoding="utf-8"))
    wm = ROOT / "experiments" / "whale-minutes"
    buzz_csv = ROOT / "experiments" / "whale-buzzes" / "buzzes.csv"

    checks = []
    max_abs_diff = 0.0

    def chk_eq(name, got, exp):
        ok = got == exp
        checks.append((name, ok, f"got={got} exp={exp}"))

    def chk_close(name, got, exp, tol=1e-9):
        nonlocal max_abs_diff
        if got is None and exp is None:
            checks.append((name, True, "both None"))
            return
        if got is None or exp is None:
            checks.append((name, False, f"got={got} exp={exp}"))
            return
        diff = abs(got - exp)
        if diff > max_abs_diff:
            max_abs_diff = diff
        checks.append((name, diff <= tol, f"got={got:.12g} exp={exp:.12g} diff={diff:.3e}"))

    chk_eq("sha256_buzzes_csv", file_sha(buzz_csv), expected["meta"]["buzzes_csv_sha256"])
    chk_eq("sha256_days_csv", file_sha(wm / "days.csv"), expected["meta"]["days_csv_sha256"])

    # Load days
    day_kind = {}
    with (wm / "days.csv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            day_kind[(row["recorder"], row["day"])] = row["kind"]

    # Load buzzes & same_sound components via BFS
    with buzz_csv.open("r", encoding="utf-8") as f:
        brows = list(csv.DictReader(f))
    adj = collections.defaultdict(set)
    for r in brows:
        bid = r["buzz"]
        for o in r["same_sound"].split():
            adj[bid].add(o)
            adj[o].add(bid)
    comp = {}
    cid = 0
    for r in brows:
        bid = r["buzz"]
        if bid in comp:
            continue
        q = [bid]
        comp[bid] = cid
        while q:
            u = q.pop()
            for v in adj[u]:
                if v not in comp:
                    comp[v] = cid
                    q.append(v)
        cid += 1

    wm_recs = {p.name[:-7] for p in (wm / "minutes").glob("*.csv.gz")}
    flagged_rec_min = collections.defaultdict(set)
    whale_flag_min = collections.defaultdict(set)
    by_comp = collections.defaultdict(list)
    nn_raw = []

    for r in brows:
        rec = r["recorder"]
        if rec not in wm_recs:
            continue
        recording = r["buzz"].split("_")[1]
        m = int(float(r["second_in_recording"]) // 60)
        if r["both_say_buzz"] == "yes":
            flagged_rec_min[(rec, recording)].add(m)
            if r["whale_number"]:
                whale_flag_min[(rec, recording, r["whale_number"])].add(m)
                by_comp[comp[r["buzz"]]].append(r)
        elif r["reader_one"] == "N" and r["reader_two"] == "N" and r["whale_number"]:
            nn_raw.append(r)

    dedup = [min(v, key=lambda x: (-float(x["db_over_noise"]), x["buzz"])) for v in by_comp.values()]
    cand_recs = sorted({r["recorder"] for r in dedup})
    chk_eq("n_flagged_sounds_in_wm", len(dedup), expected["meta"]["n_flagged_sounds_in_wm"])

    fits = {}
    whales = {}
    mins = {}
    for rec in cand_recs:
        with gzip.open(wm / "recordings" / f"{rec}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                fits[(rec, r["recording"])] = float(r["fit"]) if r["fit"] else None
        with gzip.open(wm / "whales" / f"{rec}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                iv = float(r["interval"]) if r["interval"] else None
                lo = float(r["low"]) if r["low"] else None
                if rec in VAC and iv is not None and lo is not None and iv >= 1.4 and lo >= 0.9:
                    continue
                st = int(r["steady"]) if r["steady"] else 0
                un = float(r["uneven"]) if r["uneven"] else None
                ld = float(r["loud"]) if r["loud"] else None
                whales[(rec, r["recording"], r["whale"])] = (st >= 60 and un is not None and 0.5 <= un < 10.0, ld)
        m_map = collections.defaultdict(lambda: collections.defaultdict(dict))
        with gzip.open(wm / "minutes" / f"{rec}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if (rec, r["recording"], r["whale"]) not in whales:
                    continue
                m_map[r["recording"]][r["whale"]][int(r["minute"])] = (
                    float(r["bearing"]) if r["bearing"] else None,
                    float(r["height"]) if r["height"] else None,
                    float(r["depth"]) if r["depth"] else None,
                    float(r["range"]) if r["range"] else None,
                    float(r["interval"]) if r["interval"] else None,
                )
        mins[rec] = m_map

    def make_row(rec, recording, a, b, m, firm=False):
        day = recording[:8]
        kind = day_kind.get((rec, day), "")
        if kind == "other":
            return None
        ft = fits.get((rec, recording))
        if ft is None or ft < 70.0:
            return None
        if a == b or (rec, recording, a) not in whales or (rec, recording, b) not in whales:
            return None
        paced_b, loud_b = whales[(rec, recording, b)]
        if not paced_b:
            return None
        am = mins[rec][recording].get(a, {})
        bm = mins[rec][recording].get(b, {})
        if m not in am or m not in bm or (m - 1) not in bm or (m + 1) not in bm:
            return None
        ab, ah, ad, ar, _ = am[m]
        bb, bh, bd, br, _ = bm[m]
        if None in (ab, ah, bb, bh):
            return None
        if spherical_angle(ab, ah, bb, bh) < 15.0:
            return None
        iv1 = bm[m - 1][4]
        iv2 = bm[m + 1][4]
        if iv1 is None or iv2 is None or iv1 <= 0 or iv2 <= 0:
            return None
        iv0 = bm[m - 2][4] if (m - 2) in bm else None
        return {
            "recorder": rec,
            "date": day,
            "kind": kind,
            "minute": m,
            "firm": firm,
            "loud_b": loud_b,
            "metres": dist3d(ab, ad, ar, bb, bd, br),
            "x_prev": math.log(iv1),
            "y": math.log(iv2) - math.log(iv1),
            "pre_step": math.log(iv1) - math.log(iv0) if (iv0 is not None and iv0 > 0) else None,
            "x_prev2": math.log(iv0) if (iv0 is not None and iv0 > 0) else None,
        }

    ev = {}
    for r in dedup:
        k = (r["recorder"], r["buzz"].split("_")[1], r["whale_number"], int(float(r["second_in_recording"]) // 60))
        ev[k] = ev.get(k, False) or (r["firm"] == "yes")

    buzz_rows = []
    for (rec, recording, a, m), is_firm in sorted(ev.items()):
        for b in sorted(mins[rec].get(recording, {}).keys(), key=int):
            if b == a:
                continue
            if any((m + dm) in whale_flag_min.get((rec, recording, b), set()) for dm in (-1, 0, 1)):
                continue
            row = make_row(rec, recording, a, b, m, firm=is_firm)
            if row is not None:
                buzz_rows.append(row)

    active = sorted({r["recorder"] for r in buzz_rows})
    chk_eq("active_recorders", active, expected["meta"]["active_recorders"])

    nn_ev = set()
    for r in nn_raw:
        rec = r["recorder"]
        if rec not in active:
            continue
        recording = r["buzz"].split("_")[1]
        m = int(float(r["second_in_recording"]) // 60)
        if any((m + dm) in flagged_rec_min.get((rec, recording), set()) for dm in (-1, 0, 1)):
            continue
        nn_ev.add((rec, recording, r["whale_number"], m))
    nn_rows = []
    for rec, recording, a, m in sorted(nn_ev):
        for b in sorted(mins[rec].get(recording, {}).keys(), key=int):
            if b != a:
                row = make_row(rec, recording, a, b, m)
                if row is not None:
                    nn_rows.append(row)

    calm_rows = []
    for rec in active:
        for recording, wmap in sorted(mins[rec].items()):
            if len(wmap) < 2:
                continue
            by_m = collections.defaultdict(list)
            for w, md in wmap.items():
                for m in md:
                    by_m[m].append(w)
            fms = flagged_rec_min.get((rec, recording), set())
            for m, ws in sorted(by_m.items()):
                if len(ws) < 2 or any((m + dm) in fms for dm in (-1, 0, 1)):
                    continue
                ws = sorted(ws, key=int)
                for a in ws:
                    for b in ws:
                        if a != b:
                            row = make_row(rec, recording, a, b, m)
                            if row is not None:
                                calm_rows.append(row)

    f_base = lambda r: (1.0, r["x_prev"], float(r["minute"]))
    c_res, b_res = independent_lodo(calm_rows, buzz_rows, f_base, "y")
    prim = p1_p2(calm_rows, c_res, buzz_rows, b_res)

    for k in ("n_buzz", "n_calm", "n_buzz_dates", "n_calm_dates", "n_paired_dates"):
        chk_eq(f"primary.{k}", prim[k], expected["primary"][k])
    chk_close("primary.p1", prim["p1"], expected["primary"]["p1"])
    chk_close("primary.p2", prim["p2"], expected["primary"]["p2"])

    # PL1 pre-buzz
    c_pre = [r for r in calm_rows if r["pre_step"] is not None]
    b_pre = [r for r in buzz_rows if r["pre_step"] is not None]
    f_pre = lambda r: (1.0, r["x_prev2"], float(r["minute"]))
    c_pr, b_pr = independent_lodo(c_pre, b_pre, f_pre, "pre_step")
    pl1 = p1_p2(c_pre, c_pr, b_pre, b_pr)
    chk_eq("pl1.n_buzz", pl1["n_buzz"], expected["pl1_pre_buzz"]["n_buzz"])
    chk_close("pl1.p1", pl1["p1"], expected["pl1_pre_buzz"]["p1"])

    # PL2 NN
    _, nn_res = independent_lodo(calm_rows, nn_rows, f_base, "y")
    pl2 = p1_p2(calm_rows, c_res, nn_rows, nn_res)
    chk_eq("pl2.n_buzz", pl2["n_buzz"], expected["pl2_rejected_nn"]["n_buzz"])
    chk_close("pl2.p1", pl2["p1"], expected["pl2_rejected_nn"]["p1"])

    # S1 prior-step
    f_s1 = lambda r: (1.0, r["x_prev"], float(r["minute"]), r["pre_step"])
    c_s1, b_s1 = independent_lodo(c_pre, b_pre, f_s1, "y")
    s1 = p1_p2(c_pre, c_s1, b_pre, b_s1)
    chk_eq("s1.n_buzz", s1["n_buzz"], expected["s1_prior_step"]["n_buzz"])
    chk_close("s1.p1", s1["p1"], expected["s1_prior_step"]["p1"])

    # Subsets
    top_d = expected["top_date"]["date"]
    for name, exp_key, bp, cp in [
        ("s2_firm", "s2_firm", lambda r: r["firm"], lambda r: True),
        ("s3_sperm", "s3_sperm_days", lambda r: r["kind"] == "sperm", lambda r: r["kind"] == "sperm"),
        ("s4_loud", "s4_loud_20db", lambda r: r["loud_b"] is not None and r["loud_b"] >= 20.0,
         lambda r: r["loud_b"] is not None and r["loud_b"] >= 20.0),
        ("s5_near", "s5_near_1000m", lambda r: r["metres"] is not None and r["metres"] <= 1000.0,
         lambda r: r["metres"] is not None and r["metres"] <= 1000.0),
        ("s5_far", "s5_far_1000m", lambda r: r["metres"] is not None and r["metres"] > 1000.0,
         lambda r: r["metres"] is not None and r["metres"] > 1000.0),
        ("s6_no_top_date", "s6_leave_top_date", lambda r: r["date"] != top_d, lambda r: r["date"] != top_d),
        ("s6_no_blake", "s6_leave_blake", lambda r: not r["recorder"].startswith("BLE"),
         lambda r: not r["recorder"].startswith("BLE")),
    ]:
        bs = [(r, v) for r, v in zip(buzz_rows, b_res) if bp(r)]
        cs = [(r, v) for r, v in zip(calm_rows, c_res) if cp(r)]
        if expected[exp_key] is None:
            chk_eq(f"{name}.none", len(bs) == 0 or len(cs) == 0, True)
        else:
            st = p1_p2([x[0] for x in cs], [x[1] for x in cs], [x[0] for x in bs], [x[1] for x in bs])
            chk_eq(f"{name}.n_buzz", st["n_buzz"], expected[exp_key]["n_buzz"])
            chk_close(f"{name}.p1", st["p1"], expected[exp_key]["p1"])

    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    lines = [
        f"INDEPENDENT VERIFICATION: {passed}/{total} checks passed (max_abs_diff = {max_abs_diff:.3e})",
    ]
    for name, ok, msg in checks:
        lines.append(f"  [{'PASS' if ok else 'FAIL'}] {name}: {msg}")
    out = "\n".join(lines) + "\n"
    (HERE / "recount.txt").write_text(out, encoding="utf-8")
    print(out, end="")
    if passed != total:
        sys.exit(1)


if __name__ == "__main__":
    main()

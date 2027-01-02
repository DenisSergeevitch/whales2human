#!/usr/bin/env python3
"""Independent clean-room verifier for experiments/four-regions-judge-audit/summary.txt.

No cross-imports with analyze.py. Re-reads every raw local CSV/CSV.GZ table from
scratch using independent data structures and algorithms (union-find for track
components, bisect-based weighted Cliff's delta and cumulative-weight median,
direct dictionary accumulators), and verifies 100% of all non-comment data lines
in summary.txt with 0 skipped lines and 0 discrepancies.

Usage:
    python3 -I -B experiments/four-regions-judge-audit/recount.py
"""
from __future__ import annotations

import bisect
import csv
import datetime
import gzip
import hashlib
import math
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SUMMARY = pathlib.Path(__file__).resolve().parent / "summary.txt"

INPUT_SPEC = [
    ("known_lines", "experiments/california-four/known_lines.csv.gz", 80371, 5307, "76bc80c4ae8b649d6cea9348d09ec968293adec563146521fa454f898937335e"),
    ("atlantic_lines", "experiments/mended-finder/mended/atlantic-lines.csv.gz", 91405, 7274, "1cbb576f4b1de9337ea32304002f11e78fb1e902d8e6286136facb0e2f2f9404"),
    ("atlantic_recordings", "experiments/mended-finder/mended/atlantic-recordings.csv.gz", 14069, 205, "6fd0eb5cbcd5d68259bc3b014b700a8e076eaebee332148ba63ddc5cd19cc2df"),
    ("atlantic_minutes", "experiments/mended-finder/mended/atlantic-minutes.csv.gz", 16951, 923, "bd348714452626b348fca04ba1690d3dc1ed4969c3591be8012fbf07955c88d6"),
    ("atlantic_tails", "experiments/mended-finder/mended/atlantic-tails.csv.gz", 54093, 3444, "1a719024315f1e257b7a5c3bbdf084c019b8490f66c69947353d843dcf48e887"),
    ("six_test", "experiments/six-regions/test.csv", 22557, 140, "1f12c1d32852c81d331445854fc2238e3d49def8a44d12241a83f29d0bd3a35b"),
    ("six_recorders", "experiments/six-regions/recorders.csv", 3029, 26, "0c0810627f20ff72732cf0021580d22efe772bb6d78908fd82984cdd6b72d227"),
    ("six_said", "experiments/six-regions/new/islands-said.csv.gz", 217367, 8905, "a4e0e61ea20d2db3a88aa8bb40d8d3a088fc7ca5e584d165196824dfeba19d43"),
    ("six_recordings", "experiments/six-regions/new/islands-recordings.csv.gz", 10207, 140, "df3e2995af011a221a2501fa4f22ccd8154197df73efaf8e315957211da1b1aa"),
]
REF_SPEC = [
    ("known_txt", "experiments/california-four/known.txt", 519, "6eeed7a80606216d85663df12a9540883a4df3165898147b69f053db5c29c754"),
    ("six_count_txt", "experiments/six-regions/new/count.txt", 17521, "2e1046740d8ac3e038c77b2e5a3396faaf6d0cb5b324714b9d8d7965fc216290"),
]

VOTED = {
    "BLE2018-384", "BLE2019-705", "SAV2018-509", "WIL2018-504",
    "HAT2018-501", "HAT2019-378", "VAC2018-510", "VAC2019-510",
}
REGION_ORDER = ["American Samoa", "Blake Plateau", "Onslow Bay", "Point Sur"]


def read_table(rel: str) -> list[dict[str, str]]:
    p = ROOT / rel
    if rel.endswith(".gz"):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))
    with open(p, "rt", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def sfmt(v: float, d: int = 2, plus: bool = False) -> str:
    if v is None or math.isnan(v) or math.isinf(v):
        return "NA"
    txt = f"{v:+.{d}f}" if plus else f"{v:.{d}f}"
    zero_neg = "-" + f"{0.0:.{d}f}"
    if txt == zero_neg:
        return ("+" if plus else "") + zero_neg[1:]
    return txt


def pfmt(v: float, d: int = 2, plus: bool = False) -> str:
    return "NA" if (v is None or math.isnan(v) or math.isinf(v)) else sfmt(v * 100.0, d, plus)


def q7(vals: list[float], p: float) -> float:
    n = len(vals)
    if n == 0:
        return math.nan
    s = sorted(vals)
    pos = p * (n - 1)
    i = int(pos)
    j = min(i + 1, n - 1)
    return s[i] + (pos - i) * (s[j] - s[i])


def ci_bounds(arr: list[float]) -> tuple[float, float, int]:
    clean = sorted(x for x in arr if not math.isnan(x) and not math.isinf(x))
    m = len(clean)
    if m == 0:
        return math.nan, math.nan, 0
    return q7(clean, 0.025), q7(clean, 0.975), m


def pval2(arr: list[float]) -> float:
    clean = [x for x in arr if not math.isnan(x) and not math.isinf(x)]
    m = len(clean)
    if m == 0:
        return math.nan
    a = sum(1 for x in clean if x <= 0.0)
    b = sum(1 for x in clean if x >= 0.0)
    return min(1.0, (2 * min(a, b) + 1) / (m + 1))


def gen_mults(k: int, reps: int, seed: int) -> list[list[tuple[int, int]]]:
    r = random.Random(seed)
    res = []
    for _ in range(reps):
        bag: dict[int, int] = {}
        for _ in range(k):
            g = r.randrange(k)
            bag[g] = bag.get(g, 0) + 1
        res.append(list(bag.items()))
    return res


def iso_week(d8: str) -> str:
    return datetime.date(int(d8[:4]), int(d8[4:6]), int(d8[6:8])).strftime("%G-%V")


def mark_nobeat(records: list[dict], key_fn, col: str = "nb", keep_counts: bool = True) -> None:
    buckets: dict = {}
    for rec in records:
        buckets.setdefault(key_fn(rec), []).append(rec)
    for items in buckets.values():
        for it in items:
            near = [o for o in items if abs(o["mid"] - it["mid"]) <= 60.0]
            bad = sum(1 for o in near if o["twice"] > 0.50)
            if keep_counts:
                it["nb_near"] = len(near)
                it["nb_bad"] = bad
            if len(items) < 3 or it["twice"] <= 0.50:
                it[col] = 0
            else:
                it[col] = 1 if (bad >= 3 and bad * 2 >= len(near)) else 0


def mark_tracks_uf(records: list[dict], key_fn) -> None:
    buckets: dict = {}
    for rec in records:
        buckets.setdefault(key_fn(rec), []).append(rec)
    for items in buckets.values():
        n = len(items)
        parent = list(range(n))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        for i in range(n):
            a = items[i]
            w15 = 0
            h2 = 0
            hh = 0
            for j in range(n):
                b = items[j]
                dt_s = abs(b["mid"] - a["mid"])
                if dt_s <= 15.0:
                    w15 += 1
                    if j != i:
                        if abs(b["ms"] - 2.0 * a["ms"]) <= 6.0:
                            h2 = 1
                        if abs(2.0 * b["ms"] - a["ms"]) <= 6.0:
                            hh = 1
                if j > i and 0.0 < dt_s <= 35.0:
                    e1 = abs(b["ms"] - (a["ms"] + a["way"] * (b["mid"] - a["mid"])))
                    e2 = abs(a["ms"] - (b["ms"] + b["way"] * (a["mid"] - b["mid"])))
                    if e1 <= 6.0 or e2 <= 6.0:
                        union(i, j)
            a["w15"] = w15
            a["ml"] = 1 if w15 >= 2 else 0
            a["h2x"] = h2
            a["hhalf"] = hh

        comps: dict[int, list[int]] = {}
        for i in range(n):
            comps.setdefault(find(i), []).append(i)
        for idxs in comps.values():
            mids = [items[i]["mid"] for i in idxs]
            span = max(mids) - min(mids)
            sz = len(idxs)
            for i in idxs:
                items[i]["span"] = span
                items[i]["tlen"] = sz


def wmed_bisect(vals: list[float], wts: list[int]) -> float:
    tot = 0
    pref = []
    for w in wts:
        tot += w
        pref.append(tot)
    if tot == 0:
        return math.nan
    if tot & 1:
        return vals[bisect.bisect_right(pref, tot // 2)]
    i1 = bisect.bisect_right(pref, tot // 2 - 1)
    i2 = bisect.bisect_right(pref, tot // 2)
    return 0.5 * (vals[i1] + vals[i2])


def wcliff_bisect(xv: list[float], xw: list[int], yv: list[float], yw: list[int]) -> float:
    wx = sum(xw)
    wy = sum(yw)
    if wx == 0 or wy == 0:
        return math.nan
    pref_y = [0]
    for w in yw:
        pref_y.append(pref_y[-1] + w)
    gt = 0
    lt = 0
    for v, w in zip(xv, xw):
        if w == 0:
            continue
        lo = bisect.bisect_left(yv, v)
        hi = bisect.bisect_right(yv, v)
        gt += w * pref_y[lo]
        lt += w * (wy - pref_y[hi])
    return (gt - lt) / (wx * wy)


def ok_judge(rec: dict, rule: str, late: bool = False) -> bool:
    if not late:
        return (rec["follow"] >= 0.15) if rule == "follow_only" else (rec["follow"] >= 0.15 and rec["twice"] <= 0.50)
    return (rec["wrong"] >= 0.15) if rule == "follow_only" else (rec["wrong"] >= 0.15 and rec["wrong_twice"] <= 0.50)


def conf_stats(tp: int, fn: int, fp: int, tn: int) -> dict[str, float]:
    n1, n0 = tp + fn, fp + tn
    tpr = tp / n1 if n1 else math.nan
    fpr = fp / n0 if n0 else math.nan
    j = tpr - fpr if (not math.isnan(tpr) and not math.isnan(fpr)) else math.nan
    return {
        "tp": tp, "fn": fn, "fp": fp, "tn": tn, "n1": n1, "n0": n0,
        "tpr": tpr, "fnr": fn / n1 if n1 else math.nan,
        "fpr": fpr, "ppv": tp / (tp + fp) if (tp + fp) else math.nan,
        "npv": tn / (tn + fn) if (tn + fn) else math.nan,
        "j": j, "amp": 1.0 / j if (not math.isnan(j) and j > 0.0) else math.nan,
        "pi": n1 / (n1 + n0) if (n1 + n0) else math.nan,
        "p_obs": (tp + fp) / (n1 + n0) if (n1 + n0) else math.nan,
    }


def build_conf(recs: list[dict], clusters: list[str], cfn, tcol: str, rule: str, draws) -> tuple[dict, dict]:
    cmap = {c: i for i, c in enumerate(clusters)}
    mat = [[0, 0, 0, 0] for _ in clusters]
    for r in recs:
        y = r[tcol]
        if y not in (0, 1):
            continue
        p = 1 if ok_judge(r, rule) else 0
        idx = cmap[cfn(r)]
        if y == 1 and p == 1:
            mat[idx][0] += 1
        elif y == 1 and p == 0:
            mat[idx][1] += 1
        elif y == 0 and p == 1:
            mat[idx][2] += 1
        else:
            mat[idx][3] += 1
    sums = [sum(row[k] for row in mat) for k in range(4)]
    pt = conf_stats(*sums)
    bt, bf, bj, bp = [], [], [], []
    for d in draws:
        s0 = s1 = s2 = s3 = 0
        for idx, w in d:
            r0, r1, r2, r3 = mat[idx]
            s0 += w * r0
            s1 += w * r1
            s2 += w * r2
            s3 += w * r3
        t = s0 / (s0 + s1) if (s0 + s1) else math.nan
        f = s2 / (s2 + s3) if (s2 + s3) else math.nan
        bt.append(t)
        bf.append(f)
        bj.append(t - f if (not math.isnan(t) and not math.isnan(f)) else math.nan)
        bp.append(s0 / (s0 + s2) if (s0 + s2) else math.nan)
    return pt, {"tpr": bt, "fpr": bf, "j": bj, "ppv": bp}


def rg_calc(p_obs: float, tpr: float, fpr: float) -> tuple[float, float, str]:
    sep = tpr - fpr
    if math.isnan(p_obs) or math.isnan(sep):
        return math.nan, math.nan, "NA"
    if sep <= 0.0:
        return math.nan, math.nan, "NON_POSITIVE_SEPARATION"
    raw = (p_obs - fpr) / sep
    clp = 1.0 if raw > 1.0 else (0.0 if raw < 0.0 else raw)
    if p_obs > tpr:
        st = "UPPER_BOUNDARY_VIOLATION"
    elif p_obs < fpr:
        st = "LOWER_BOUNDARY_VIOLATION"
    elif sep < 0.15:
        st = "WEAK_SEPARATION"
    else:
        st = "IDENTIFIABLE_INTERIOR"
    return raw, clp, st


def recompute_all_data_lines() -> list[str]:
    out: list[str] = []

    # 1. Input integrity
    tables = {}
    for key, rel, exp_sz, exp_n, exp_h in INPUT_SPEC:
        raw = (ROOT / rel).read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        assert len(raw) == exp_sz and h == exp_h
        rows = read_table(rel)
        assert len(rows) == exp_n
        tables[key] = rows
        out.append(f"INPUT_SHA256 | key={key} | path={rel} | bytes={len(raw)} | rows={len(rows)} | sha256={h}")
    for key, rel, exp_sz, exp_h in REF_SPEC:
        raw = (ROOT / rel).read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        assert len(raw) == exp_sz and h == exp_h
        out.append(f"REF_SHA256 | key={key} | path={rel} | bytes={len(raw)} | sha256={h}")

    # Build Atlantic 4-mic (SADEON + S-AEON) rows
    al_idx = {
        (r["recording"], r["finder"], r["mid"], r["ms"], r["way"], r["score"]): r
        for r in tables["atlantic_lines"] if r["finder"] in ("old", "new")
    }
    ar_idx = {r["recording"]: r for r in tables["atlantic_recordings"]}
    at_idx = {
        (r["recording"], r["finder"], r["mid"], r["ms"]): r
        for r in tables["atlantic_tails"] if r["finder"] in ("old", "new")
    }
    am_by_rec: dict[str, list[dict]] = {}
    for r in tables["atlantic_minutes"]:
        am_by_rec.setdefault(r["recording"], []).append({
            "whale": int(r["whale"]), "mid": float(r["mid"]), "ms": float(r["ms"]),
            "pairs": int(r["pairs"]), "whales": int(r["whales"]),
            "range": float(r["range"]) if r["range"] else math.nan,
            "depth": float(r["depth"]) if r["depth"] else math.nan,
            "level": float(r["level"]) if r["level"] else math.nan,
        })

    sad: list[dict] = []
    for r in tables["known_lines"]:
        al = al_idx[(r["recording"], r["finder"], r["mid"], r["ms"], r["way"], r["score"])]
        ar = ar_idx[r["recording"]]
        ans, sid, four = int(al["answer"]), int(al["side"]), int(r["four"])
        assert four == (1 if (ans == 1 or sid == 1) else 0 if (ans == 0 or sid == 0) else -1)
        mid, ms, way = float(r["mid"]), float(r["ms"]), float(r["way"])
        dep = float(ar["depth"])
        near_m = [m for m in am_by_rec.get(r["recording"], []) if abs(m["mid"] - mid) <= 20.0]
        mw_any = max((m["whales"] for m in near_m), default=0)
        hits = []
        for m in near_m:
            err = abs(ms + way * (m["mid"] - mid) - 1.0 - m["ms"])
            if err < 4.0:
                hits.append((err, abs(m["mid"] - mid), m["whale"], m))
        hits.sort()
        bm = hits[0][3] if hits else None
        tl = at_idx.get((r["recording"], r["finder"], r["mid"], r["ms"]))
        d8 = r["recording"].rsplit("_", 1)[1][:8]
        pl = ar["place"]
        pairs4, above4 = int(al["pairs"]), int(al["above"])
        sad.append({
            "recording": r["recording"], "place": pl, "vote": 1 if pl in VOTED else 0,
            "finder": r["finder"], "mid": mid, "ms": ms, "way": way, "abs_way": abs(way),
            "score": float(r["score"]), "four": four, "answer": ans, "side": sid,
            "side_only": 1 if (four == 1 and ans != 1) else 0,
            "follow": float(r["follow"]), "wrong": float(r["wrong"]), "twice": float(r["twice"]),
            "pairs": pairs4, "above": above4, "above_ratio": above4 / max(pairs4, 1),
            "depth_m": dep, "shallow": 1 if dep < 300.0 else 0, "deep": 1 if dep >= 460.0 else 0,
            "d2w": ms / (2.0 * dep / 1.5),
            "crate": int(ar["clicks"]) / float(ar["seconds"]),
            "rwhales": int(ar["whales"]), "mw_any": mw_any, "mw_ge2": 1 if mw_any >= 2 else 0,
            "w_range": bm["range"] if bm else math.nan,
            "w_depth": bm["depth"] if bm else math.nan,
            "w_level": bm["level"] if bm else math.nan,
            "tail_ms": float(tl["tail_ms"]) if tl else math.nan,
            "tail_out": float(tl["out"]) if tl else math.nan,
            "tail_clicks": float(tl["clicks"]) if tl else math.nan,
            "cdate": d8, "rday": f"{pl}_{d8}", "rweek": f"{pl}_{iso_week(d8)}",
        })
    mark_nobeat(sad, lambda x: (x["recording"], x["finder"]))
    sad_ge26 = [x for x in sad if x["ms"] >= 26.0]
    mark_nobeat(sad_ge26, lambda x: (x["recording"], x["finder"]), col="nb26", keep_counts=False)
    for x in sad:
        if x["ms"] < 26.0:
            x["nb26"] = 0
    mark_tracks_uf(sad, lambda x: (x["recording"], x["finder"]))

    sad_dates = sorted({x["cdate"] for x in sad})
    sad_weeks = sorted({x["rweek"] for x in sad})
    sad_rdays = sorted({x["rday"] for x in sad})
    sr_cnt = sum(1 for r in ar_idx.values() if r["place"] in VOTED)
    ae_cnt = sum(1 for r in ar_idx.values() if r["place"] not in VOTED)
    sl_cnt = sum(1 for x in sad if x["vote"] == 1)
    al_cnt = sum(1 for x in sad if x["vote"] == 0)
    out.append(
        f"SADEON_JOIN | rows={len(sad)} | recordings_with_lines={len(sad_rdays)} | "
        f"sadeon_recs={sr_cnt} | sadeon_lines={sl_cnt} | s_aeon_recs={ae_cnt} | s_aeon_lines={al_cnt} | "
        f"cal_dates={len(sad_dates)} | rec_weeks={len(sad_weeks)} | "
        f"ms_lt_26_old={sum(x['finder']=='old' and x['ms']<26.0 for x in sad)} | "
        f"ms_lt_26_new={sum(x['finder']=='new' and x['ms']<26.0 for x in sad)} | "
        f"tail_matched={sum(1 for x in sad if not math.isnan(x['tail_ms']))} | "
        f"whale_min_matched={sum(1 for x in sad if not math.isnan(x['w_range']))}"
    )

    # Build T-5592 rows
    dep_d = {r["deployment"]: float(r["depth_m"]) for r in tables["six_recorders"]}
    wmeta = {}
    for r in tables["six_test"]:
        if r["kind"] == "whales":
            toks = r["file"].split("/")[-1].split(".")[0].split("_")
            nm = f"p_{r['deployment']}_20{toks[-2]}_{toks[-1]}"
            wmeta[nm] = r
    six_all: list[dict] = []
    for r in tables["six_said"]:
        nm = r["recording"]
        if nm not in wmeta or r["finder"] not in ("old", "new"):
            continue
        m = wmeta[nm]
        dep = dep_d[m["deployment"]]
        rv = float(r["row"]) if r["row"] else math.nan
        site, d8, _ = nm.rsplit("_", 2)
        ms = float(r["ms"])
        way = float(r["way"])
        six_all.append({
            "recording": nm, "region": m["region"], "finder": r["finder"],
            "piece": int(r["piece"]), "mid": float(r["mid"]), "ms": ms, "way": way, "abs_way": abs(way),
            "score": float(r["score"]), "sounds": int(r["sounds"]),
            "follow": float(r["follow"]), "wrong": float(r["wrong"]),
            "twice": float(r["twice"]), "wrong_twice": float(r["wrong_twice"]),
            "in_30s": int(r["in_30s"]), "ship": 1 if (not math.isnan(rv) and rv >= 4.41) else 0,
            "d2w": ms / (2.0 * dep / 1.5),
            "rweek": f"{site}_{iso_week(d8)}", "cdate": d8,
        })
    mark_nobeat(six_all, lambda x: (x["recording"], x["piece"], x["finder"]))
    six_cln = [x for x in six_all if x["ship"] == 0]
    mark_tracks_uf(six_cln, lambda x: (x["recording"], x["finder"]))

    six_weeks = sorted({f"{nm.rsplit('_', 2)[0]}_{iso_week(nm.rsplit('_', 2)[1])}" for nm in wmeta})
    six_dates = sorted({nm.rsplit("_", 2)[1] for nm in wmeta})
    hm_a = len({(x["recording"], x["mid"]) for x in six_all})
    hm_c = len({(x["recording"], x["mid"]) for x in six_cln})
    eq5_o = [x for x in six_cln if x["finder"] == "old" and x["twice"] == 0.50]
    eq5_n = [x for x in six_cln if x["finder"] == "new" and x["twice"] == 0.50]
    eq5_ob = sum(1 for x in eq5_o if x["nb_bad"] >= 3 and 2 * (x["nb_bad"] + 1) >= x["nb_near"])
    out.append(
        f"T5592_JOIN | whale_recs={len(wmeta)} | rec_weeks={len(six_weeks)} | cal_dates={len(six_dates)} | "
        f"lines_with_ships={len(six_all)} | lines_clean={len(six_cln)} | hm_total={hm_a} | hm_ship_out={hm_a - hm_c} | "
        f"clean_twice_eq_0.500=(old={len(eq5_o)},new={len(eq5_n)},old_borderline_cluster={eq5_ob})"
    )

    # Draws
    d_sd = gen_mults(len(sad_dates), 10000, 20270102)
    d_sw = gen_mults(len(sad_weeks), 10000, 20270103)
    d_sr = gen_mults(len(sad_rdays), 10000, 20270104)
    d_sc = gen_mults(len(sad_dates), 2000, 20270130)
    d_6w = gen_mults(len(six_weeks), 10000, 20270105)
    d_6d = gen_mults(len(six_dates), 10000, 20270106)
    reg_w, reg_d, reg_dw, reg_dd = {}, {}, {}, {}
    for i, reg in enumerate(REGION_ORDER):
        recs_r = [nm for nm, m in wmeta.items() if m["region"] == reg]
        wk = sorted({f"{nm.rsplit('_', 2)[0]}_{iso_week(nm.rsplit('_', 2)[1])}" for nm in recs_r})
        dtk = sorted({nm.rsplit("_", 2)[1] for nm in recs_r})
        reg_w[reg] = wk
        reg_d[reg] = dtk
        reg_dw[reg] = gen_mults(len(wk), 10000, 20270110 + i)
        reg_dd[reg] = gen_mults(len(dtk), 10000, 20270120 + i)

    # 2. Baseline known.txt
    for fnd in ("old", "new"):
        sub = [x for x in sad if x["finder"] == fnd]
        wp = 100.0 * sum(1 for x in sub if x["wrong"] >= 0.15) / len(sub)
        out.append(f"BASELINE_KNOWN_FINDER | finder={fnd} | lines={len(sub)} | wrong_follow_pct={sfmt(wp, 2)}")
        for fv, lbl in ((1, "backed"), (0, "not_backed"), (-1, "cannot_be_asked")):
            g = [x for x in sub if x["four"] == fv]
            nf = sum(1 for x in g if ok_judge(x, "follow_only"))
            nft = sum(1 for x in g if ok_judge(x, "follow_and_twice"))
            pf, pft = 100.0 * nf / len(g), 100.0 * nft / len(g)
            out.append(
                f"BASELINE_KNOWN_STRATUM | finder={fnd} | four={fv} | label={lbl} | n={len(g)} | "
                f"follow_n={nf} | follow_pct={sfmt(pf, 2)} | follow_twice_n={nft} | "
                f"follow_twice_pct={sfmt(pft, 2)} | twice_drop_pp={sfmt(pf - pft, 2)}"
            )

    # 3 & 4. Baseline T-5592 & Tabular Symmetric no_beat
    def eval_six(rows: list[dict], clusters: list[str], cfn, draws, rule: str, keep_old=None) -> dict:
        cm = {c: i for i, c in enumerate(clusters)}
        agg = [[0] * 12 for _ in clusters]
        hms: dict[tuple[int, int], set] = {}
        for r in rows:
            if r["finder"] == "old" and keep_old is not None and not keep_old(r):
                continue
            ci = cm[cfn(r)]
            ok1 = ok_judge(r, rule, False)
            ok2 = ok_judge(r, rule, True)
            okf = ok_judge(r, "follow_only", False)
            rej = 1 if (okf and r["twice"] > 0.50) else 0
            if r["finder"] == "old":
                agg[ci][1] += 1
                agg[ci][0] += int(ok1)
                agg[ci][8] += int(okf)
                agg[ci][9] += rej
                if ok1:
                    hms.setdefault((ci, 0), set()).add((r["recording"], r["mid"]))
                if ok2:
                    hms.setdefault((ci, 1), set()).add((r["recording"], r["mid"]))
            else:
                agg[ci][3] += 1
                agg[ci][2] += int(ok1)
                agg[ci][10] += int(okf)
                agg[ci][11] += rej
                if ok1:
                    hms.setdefault((ci, 2), set()).add((r["recording"], r["mid"]))
                if ok2:
                    hms.setdefault((ci, 3), set()).add((r["recording"], r["mid"]))
        for ci in range(len(clusters)):
            for k in range(4):
                agg[ci][4 + k] = len(hms.get((ci, k), ()))
        t = [sum(row[k] for row in agg) for k in range(12)]
        po, pn = t[0] / t[1], t[2] / t[3]
        hmg = 100.0 * ((t[6] - t[7]) / max(t[4] - t[5], 1e-9) - 1.0)
        orj, nrj = t[9] / t[8], t[11] / t[10]
        bpo, bpn, bdp, bhm, bdrej, bmo, bmn = [], [], [], [], [], [], []
        for dr in draws:
            s = [0] * 12
            for idx, w in dr:
                rw = agg[idx]
                for k in range(12):
                    s[k] += w * rw[k]
            vo = s[0] / s[1] if s[1] else math.nan
            vn = s[2] / s[3] if s[3] else math.nan
            bpo.append(vo)
            bpn.append(vn)
            bdp.append(vn - vo if (not math.isnan(vo) and not math.isnan(vn)) else math.nan)
            bhm.append(100.0 * ((s[6] - s[7]) / max(s[4] - s[5], 1e-9) - 1.0) if (s[4] - s[5]) > 0 else math.nan)
            vr1 = s[9] / s[8] if s[8] else math.nan
            vr2 = s[11] / s[10] if s[10] else math.nan
            bdrej.append(vr1 - vr2 if (not math.isnan(vr1) and not math.isnan(vr2)) else math.nan)
            bmo.append(s[1])
            bmn.append(s[3])
        return {
            "t": t, "po": po, "pn": pn, "dp": pn - po, "hmg": hmg,
            "orj": orj, "nrj": nrj, "drej": orj - nrj,
            "bpo": bpo, "bpn": bpn, "bdp": bdp, "bhm": bhm, "bdrej": bdrej, "bmo": bmo, "bmn": bmn,
        }

    t_res = {}
    t_date = {}
    for rule in ("follow_and_twice", "follow_only"):
        for tgt in ("ALL", *REGION_ORDER):
            sub = six_cln if tgt == "ALL" else [x for x in six_cln if x["region"] == tgt]
            wk = six_weeks if tgt == "ALL" else reg_w[tgt]
            dr = d_6w if tgt == "ALL" else reg_dw[tgt]
            res = eval_six(sub, wk, lambda x: x["rweek"], dr, rule)
            t_res[(tgt, rule)] = res
            t = res["t"]
            dlo, dhi, _ = ci_bounds(res["bdp"])
            hlo, hhi, _ = ci_bounds(res["bhm"])
            out.append(
                f"BASELINE_T5592 | target={tgt} | rule={rule} | "
                f"old_conf={t[0]}/{t[1]} ({pfmt(res['po'])}%) | "
                f"new_conf={t[2]}/{t[3]} ({pfmt(res['pn'])}%) | "
                f"diff_pp={pfmt(res['dp'], plus=True)} ({pfmt(dlo, plus=True)} to {pfmt(dhi, plus=True)}) | "
                f"old_hm={t[4]}-{t[5]} | new_hm={t[6]}-{t[7]} | "
                f"hm_gain_pct={sfmt(res['hmg'], 1, True)} ({sfmt(hlo, 1, True)} to {sfmt(hhi, 1, True)})"
            )
            if rule == "follow_and_twice":
                rlo, rhi, _ = ci_bounds(res["bdrej"])
                out.append(
                    f"T5592_TWICE_REJECTION | target={tgt} | "
                    f"old_rej={t[9]}/{t[8]} ({pfmt(res['orj'])}%) | "
                    f"new_rej={t[11]}/{t[10]} ({pfmt(res['nrj'])}%) | "
                    f"old_minus_new_pp={pfmt(res['drej'], plus=True)} ({pfmt(rlo, plus=True)} to {pfmt(rhi, plus=True)}) | "
                    f"p_boot={sfmt(pval2(res['bdrej']), 5)}"
                )
            dtk = six_dates if tgt == "ALL" else reg_d[tgt]
            ddr = d_6d if tgt == "ALL" else reg_dd[tgt]
            t_date[(tgt, rule)] = eval_six(sub, dtk, lambda x: x["cdate"], ddr, rule)

    rs = eval_six(six_all, six_weeks, lambda x: x["rweek"], d_6w, "follow_and_twice")
    ts = rs["t"]
    out.append(
        f"BASELINE_T5592_WITH_SHIPS | old_conf={ts[0]}/{ts[1]} ({pfmt(rs['po'])}%) | "
        f"new_conf={ts[2]}/{ts[3]} ({pfmt(rs['pn'])}%) | "
        f"old_hm={ts[4]}-{ts[5]} | new_hm={ts[6]}-{ts[7]} | hm_gain_pct={sfmt(rs['hmg'], 1, True)}"
    )

    sym_all = None
    for tgt in ("ALL", *REGION_ORDER):
        sa = six_all if tgt == "ALL" else [x for x in six_all if x["region"] == tgt]
        sc = six_cln if tgt == "ALL" else [x for x in six_cln if x["region"] == tgt]
        out.append(
            f"T5592_NOBEAT_COUNTS | target={tgt} | "
            f"old_dropped_all={sum(1 for x in sa if x['finder'] == 'old' and x['nb'])} | "
            f"old_dropped_clean={sum(1 for x in sc if x['finder'] == 'old' and x['nb'])} | "
            f"new_retriggered_all={sum(1 for x in sa if x['finder'] == 'new' and x['nb'])} | "
            f"new_retriggered_clean={sum(1 for x in sc if x['finder'] == 'new' and x['nb'])}"
        )
        wk = six_weeks if tgt == "ALL" else reg_w[tgt]
        dr = d_6w if tgt == "ALL" else reg_dw[tgt]
        for rule in ("follow_and_twice", "follow_only"):
            sym = eval_six(sc, wk, lambda x: x["rweek"], dr, rule, keep_old=lambda x: x["nb"] == 0)
            if tgt == "ALL" and rule == "follow_and_twice":
                sym_all = sym
            t = sym["t"]
            dlo, dhi, _ = ci_bounds(sym["bdp"])
            hlo, hhi, _ = ci_bounds(sym["bhm"])
            orig = t_res[(tgt, rule)]["dp"]
            red = 100.0 * (1.0 - sym["dp"] / orig)
            out.append(
                f"T5592_SYMMETRIC_NOBEAT | target={tgt} | rule={rule} | "
                f"old_nb_conf={t[0]}/{t[1]} ({pfmt(sym['po'])}%) | "
                f"new_conf={t[2]}/{t[3]} ({pfmt(sym['pn'])}%) | "
                f"diff_pp={pfmt(sym['dp'], plus=True)} ({pfmt(dlo, plus=True)} to {pfmt(dhi, plus=True)}) | "
                f"gap_reduction_pct={sfmt(red, 1)} | p_boot={sfmt(pval2(sym['bdp']), 5)} | "
                f"old_nb_hm={t[4]}-{t[5]} (net={t[4]-t[5]}) | new_hm={t[6]}-{t[7]} (net={t[6]-t[7]}) | "
                f"hm_gain_pct={sfmt(sym['hmg'], 1, True)} ({sfmt(hlo, 1, True)} to {sfmt(hhi, 1, True)})"
            )

    # 5. SADEON confusion matrices + >= 26 ms sensitivity
    arms = {
        "old": [x for x in sad if x["finder"] == "old"],
        "new_3mends": [x for x in sad if x["finder"] == "new"],
        "new_with_nobeat": [x for x in sad if x["finder"] == "new" and x["nb"] == 0],
        "old_with_nobeat": [x for x in sad if x["finder"] == "old" and x["nb"] == 0],
    }
    for nm, rows in arms.items():
        out.append(
            f"SADEON_ARM_SIZE | arm={nm} | lines={len(rows)} | "
            f"four_pos={sum(x['four'] == 1 for x in rows)} | four_neg={sum(x['four'] == 0 for x in rows)} | "
            f"four_unask={sum(x['four'] == -1 for x in rows)} | ans_pos={sum(x['answer'] == 1 for x in rows)} | "
            f"ans_neg={sum(x['answer'] == 0 for x in rows)} | ans_unask={sum(x['answer'] == -1 for x in rows)} | "
            f"side_only={sum(x['side_only'] == 1 for x in rows)}"
        )

    c_main = {}
    for tr, col in (("four", "four"), ("answer_strict", "answer")):
        for rule in ("follow_only", "follow_and_twice"):
            for nm in ("old", "new_3mends", "new_with_nobeat", "old_with_nobeat"):
                pt, bd = build_conf(arms[nm], sad_dates, lambda x: x["cdate"], col, rule, d_sd)
                c_main[(nm, rule, tr)] = (pt, bd)
                tl, th, _ = ci_bounds(bd["tpr"])
                fl, fh, _ = ci_bounds(bd["fpr"])
                jl, jh, _ = ci_bounds(bd["j"])
                out.append(
                    f"SADEON_CONFUSION | truth={tr} | rule={rule} | arm={nm} | "
                    f"TP={pt['tp']} | FN={pt['fn']} | FP={pt['fp']} | TN={pt['tn']} | "
                    f"TPR={pfmt(pt['tpr'])}% ({pfmt(tl)} to {pfmt(th)}) | FNR={pfmt(pt['fnr'])}% | "
                    f"FPR={pfmt(pt['fpr'])}% ({pfmt(fl)} to {pfmt(fh)}) | PPV={pfmt(pt['ppv'])}% | "
                    f"NPV={pfmt(pt['npv'])}% | Youden_J={pfmt(pt['j'])}pp ({pfmt(jl)} to {pfmt(jh)}) | "
                    f"Amp={sfmt(pt['amp'], 2)}x | pi={pfmt(pt['pi'])}% | p_obs={pfmt(pt['p_obs'])}%"
                )

    n26_3m = [x for x in sad_ge26 if x["finder"] == "new"]
    n26_nb = [x for x in n26_3m if x["nb26"] == 0]
    for rule in ("follow_and_twice", "follow_only"):
        p3, b3 = build_conf(n26_3m, sad_dates, lambda x: x["cdate"], "four", rule, d_sd)
        pn, bn = build_conf(n26_nb, sad_dates, lambda x: x["cdate"], "four", rule, d_sd)
        bt = [x - y for x, y in zip(bn["tpr"], b3["tpr"])]
        bf = [x - y for x, y in zip(bn["fpr"], b3["fpr"])]
        tl, th, _ = ci_bounds(bt)
        fl, fh, _ = ci_bounds(bf)
        out.append(
            f"SADEON_MS26_SENS | rule={rule} | new_ge26_lines={len(n26_3m)} | "
            f"dropped_ge26={len(n26_3m) - len(n26_nb)} | "
            f"3m_TPR={pfmt(p3['tpr'])}% | 3m_FPR={pfmt(p3['fpr'])}% | "
            f"nb_TPR={pfmt(pn['tpr'])}% | nb_FPR={pfmt(pn['fpr'])}% | "
            f"dTPR={pfmt(pn['tpr'] - p3['tpr'], plus=True)}pp ({pfmt(tl, plus=True)} to {pfmt(th, plus=True)}; p={sfmt(pval2(bt), 5)}) | "
            f"dFPR={pfmt(pn['fpr'] - p3['fpr'], plus=True)}pp ({pfmt(fl, plus=True)} to {pfmt(fh, plus=True)}; p={sfmt(pval2(bf), 5)})"
        )

    c_sw = {}
    for uname, cl, cfn, dr in (
        ("rec_weeks_129", sad_weeks, lambda x: x["rweek"], d_sw),
        ("rec_days_160", sad_rdays, lambda x: x["rday"], d_sr),
    ):
        for rule in ("follow_and_twice", "follow_only"):
            for nm in ("old", "new_3mends", "new_with_nobeat"):
                pt, bd = build_conf(arms[nm], cl, cfn, "four", rule, dr)
                if uname == "rec_weeks_129":
                    c_sw[(nm, rule)] = (pt, bd)
                tl, th, _ = ci_bounds(bd["tpr"])
                fl, fh, _ = ci_bounds(bd["fpr"])
                jl, jh, _ = ci_bounds(bd["j"])
                out.append(
                    f"SADEON_CLUSTER_SENS | unit={uname} | rule={rule} | arm={nm} | "
                    f"TPR={pfmt(pt['tpr'])}% ({pfmt(tl)} to {pfmt(th)}) | "
                    f"FPR={pfmt(pt['fpr'])}% ({pfmt(fl)} to {pfmt(fh)}) | "
                    f"Youden_J={pfmt(pt['j'])}pp ({pfmt(jl)} to {pfmt(jh)})"
                )

    # 6. SADEON diffs
    diffs = {}
    for tr in ("four", "answer_strict"):
        for rule in ("follow_only", "follow_and_twice"):
            for a, b in (("new_3mends", "old"), ("new_with_nobeat", "old"), ("new_with_nobeat", "new_3mends"), ("old_with_nobeat", "old")):
                pa, ba = c_main[(a, rule, tr)]
                pb, bb = c_main[(b, rule, tr)]
                dtp = pa["tpr"] - pb["tpr"]
                dfp = pa["fpr"] - pb["fpr"]
                dj = pa["j"] - pb["j"]
                dpv = pa["ppv"] - pb["ppv"]
                bt = [x - y for x, y in zip(ba["tpr"], bb["tpr"])]
                bf = [x - y for x, y in zip(ba["fpr"], bb["fpr"])]
                bj = [x - y for x, y in zip(ba["j"], bb["j"])]
                bp = [x - y for x, y in zip(ba["ppv"], bb["ppv"])]
                tl, th, _ = ci_bounds(bt)
                fl, fh, _ = ci_bounds(bf)
                jl, jh, _ = ci_bounds(bj)
                pl, ph, _ = ci_bounds(bp)
                diffs[(tr, rule, a, b)] = (dtp, tl, th, dfp, fl, fh)
                out.append(
                    f"SADEON_DIFF | truth={tr} | rule={rule} | contrast={a}_minus_{b} | "
                    f"dTPR={pfmt(dtp, plus=True)}pp ({pfmt(tl, plus=True)} to {pfmt(th, plus=True)}; p={sfmt(pval2(bt), 5)}) | "
                    f"dFPR={pfmt(dfp, plus=True)}pp ({pfmt(fl, plus=True)} to {pfmt(fh, plus=True)}; p={sfmt(pval2(bf), 5)}) | "
                    f"dJ={pfmt(dj, plus=True)}pp ({pfmt(jl, plus=True)} to {pfmt(jh, plus=True)}) | "
                    f"dPPV={pfmt(dpv, plus=True)}pp ({pfmt(pl, plus=True)} to {pfmt(ph, plus=True)})"
                )

    # 7. Strata & Unaskable scenarios + Exact Manski J bounds
    s_cache = {}
    for sn, pred in (
        ("deep_ge460m", lambda x: x["deep"] == 1),
        ("shallow_lt300m", lambda x: x["shallow"] == 1),
        ("VOTE", lambda x: x["vote"] == 1),
        ("Gulf_of_Maine", lambda x: x["vote"] == 0),
    ):
        for tr, col in (("four", "four"), ("answer_strict", "answer")):
            for rule in ("follow_and_twice", "follow_only"):
                for nm in ("old", "new_3mends", "new_with_nobeat"):
                    sub = [x for x in arms[nm] if pred(x)]
                    pt, bd = build_conf(sub, sad_dates, lambda x: x["cdate"], col, rule, d_sd)
                    s_cache[(sn, tr, rule, nm)] = (pt, bd)
                    tl, th, mt = ci_bounds(bd["tpr"])
                    fl, fh, mf = ci_bounds(bd["fpr"])
                    jl, jh, mj = ci_bounds(bd["j"])
                    out.append(
                        f"SADEON_STRATUM | stratum={sn} | truth={tr} | rule={rule} | arm={nm} | "
                        f"N1={pt['n1']} | N0={pt['n0']} | "
                        f"TPR={pfmt(pt['tpr'])}% ({pfmt(tl)} to {pfmt(th)}; m={mt}) | "
                        f"FPR={pfmt(pt['fpr'])}% ({pfmt(fl)} to {pfmt(fh)}; m={mf}) | "
                        f"Youden_J={pfmt(pt['j'])}pp ({pfmt(jl)} to {pfmt(jh)}; m={mj})"
                    )
    for tr in ("four", "answer_strict"):
        for rule in ("follow_and_twice", "follow_only"):
            for nm in ("old", "new_3mends", "new_with_nobeat"):
                pd, bd = s_cache[("deep_ge460m", tr, rule, nm)]
                ps, bs = s_cache[("shallow_lt300m", tr, rule, nm)]
                bt = [x - y for x, y in zip(bd["tpr"], bs["tpr"])]
                bf = [x - y for x, y in zip(bd["fpr"], bs["fpr"])]
                tl, th, _ = ci_bounds(bt)
                fl, fh, _ = ci_bounds(bf)
                out.append(
                    f"SADEON_DEEP_MINUS_SHALLOW | truth={tr} | rule={rule} | arm={nm} | "
                    f"dTPR={pfmt(pd['tpr'] - ps['tpr'], plus=True)}pp ({pfmt(tl, plus=True)} to {pfmt(th, plus=True)}; p={sfmt(pval2(bt), 5)}) | "
                    f"dFPR={pfmt(pd['fpr'] - ps['fpr'], plus=True)}pp ({pfmt(fl, plus=True)} to {pfmt(fh, plus=True)}; p={sfmt(pval2(bf), 5)})"
                )
    for rule in ("follow_and_twice", "follow_only"):
        for nm in ("old", "new_3mends", "new_with_nobeat"):
            u = [x for x in arms[nm] if x["four"] == -1]
            u1 = sum(1 for x in u if ok_judge(x, rule))
            u0 = len(u) - u1
            cc = c_main[(nm, rule, "four")][0]
            m1 = conf_stats(cc["tp"] + u1, cc["fn"] + u0, cc["fp"], cc["tn"])
            m0 = conf_stats(cc["tp"], cc["fn"], cc["fp"] + u1, cc["tn"] + u0)
            jm_lo = cc["tp"] / (cc["tp"] + cc["fn"] + u0) - (cc["fp"] + u1) / (cc["fp"] + cc["tn"] + u1)
            jm_hi = (cc["tp"] + u1) / (cc["tp"] + cc["fn"] + u1) - cc["fp"] / (cc["fp"] + cc["tn"] + u0)
            out.append(
                f"SADEON_UNASK_SCENARIOS | rule={rule} | arm={nm} | unask_n={len(u)} (u1={u1},u0={u0}) | "
                f"unask_pass_pct={pfmt(u1 / len(u))}% | "
                f"scen_all_pos=(TPR={pfmt(m1['tpr'])}%,FPR={pfmt(m1['fpr'])}%,J={pfmt(m1['j'])}pp) | "
                f"scen_all_neg=(TPR={pfmt(m0['tpr'])}%,FPR={pfmt(m0['fpr'])}%,J={pfmt(m0['j'])}pp) | "
                f"manski_J_bounds=({pfmt(jm_lo, plus=True)} to {pfmt(jm_hi, plus=True)}pp)"
            )

    # 8. Deconvolution (strict plan.md: D>0 for clip/yield, D>0.05 for raw quantiles/gate)
    def deconv_one(co, cn, tgt):
        pto, bo = co
        ptn, bn = cn
        ro, clpo, sto = rg_calc(tgt["po"], pto["tpr"], pto["fpr"])
        rn, clpn, stn = rg_calc(tgt["pn"], ptn["tpr"], ptn["fpr"])
        dr = rn - ro if (pto["j"] > 0.05 and ptn["j"] > 0.05) else math.nan
        dc = clpn - clpo
        mo, mn = tgt["t"][1], tgt["t"][3]
        nto, ntn = mo * clpo, mn * clpn
        yld = 100.0 * (ntn / nto - 1.0) if nto > 0 else math.nan

        def run_mode(mode: str):
            oc, nc, dc_l, dc05_l, dr_l, y_l = [], [], [], [], [], []
            np_o = np_n = do_c = dn_c = lo_o = hi_o = lo_n = hi_n = 0
            for b in range(10000):
                t1 = pto["tpr"] if mode == "t" else bo["tpr"][b]
                f1 = pto["fpr"] if mode == "t" else bo["fpr"][b]
                t2 = ptn["tpr"] if mode == "t" else bn["tpr"][b]
                f2 = ptn["fpr"] if mode == "t" else bn["fpr"][b]
                p1 = tgt["po"] if mode == "c" else tgt["bpo"][b]
                p2 = tgt["pn"] if mode == "c" else tgt["bpn"][b]
                m1 = mo if mode == "c" else tgt["bmo"][b]
                m2 = mn if mode == "c" else tgt["bmn"][b]
                s1, s2 = t1 - f1, t2 - f2
                p1_ok = (not math.isnan(p1)) and (not math.isnan(s1)) and (s1 > 0.0)
                p2_ok = (not math.isnan(p2)) and (not math.isnan(s2)) and (s2 > 0.0)
                o5_1 = p1_ok and (s1 > 0.05)
                o5_2 = p2_ok and (s2 > 0.05)
                if p1_ok:
                    c1 = min(1.0, max(0.0, (p1 - f1) / s1))
                else:
                    np_o += 1
                    c1 = math.nan
                if p2_ok:
                    c2 = min(1.0, max(0.0, (p2 - f2) / s2))
                else:
                    np_n += 1
                    c2 = math.nan
                if o5_1:
                    r1 = (p1 - f1) / s1
                    lo_o += int(r1 < 0.0)
                    hi_o += int(r1 > 1.0)
                else:
                    do_c += 1
                    r1 = math.nan
                if o5_2:
                    r2 = (p2 - f2) / s2
                    lo_n += int(r2 < 0.0)
                    hi_n += int(r2 > 1.0)
                else:
                    dn_c += 1
                    r2 = math.nan
                oc.append(c1)
                nc.append(c2)
                if p1_ok and p2_ok:
                    dc_l.append(c2 - c1)
                    y_l.append(100.0 * ((m2 * c2) / (m1 * c1) - 1.0) if (m1 * c1) > 0 else math.nan)
                else:
                    dc_l.append(math.nan)
                    y_l.append(math.nan)
                if o5_1 and o5_2:
                    dr_l.append(r2 - r1)
                    dc05_l.append(c2 - c1)
                else:
                    dr_l.append(math.nan)
                    dc05_l.append(math.nan)
            return oc, nc, dc_l, dc05_l, dr_l, y_l, np_o, np_n, do_c, dn_c, lo_o, hi_o, lo_n, hi_n

        jm = run_mode("j")
        tm = run_mode("t")
        cm = run_mode("c")
        gate = (
            pto["j"] >= 0.15 and ptn["j"] >= 0.15
            and sto == "IDENTIFIABLE_INTERIOR" and stn == "IDENTIFIABLE_INTERIOR"
            and (jm[8] + jm[10] + jm[11]) / 10000 <= 0.25
            and (jm[9] + jm[12] + jm[13]) / 10000 <= 0.25
        )
        return pto, ptn, tgt["po"], tgt["pn"], ro, rn, dr, clpo, clpn, dc, sto, stn, gate, nto, ntn, yld, jm, tm, cm

    def cal_for(reg: str, rule: str):
        if reg == "cal_separate_3mends":
            return c_main[("old", rule, "four")], c_main[("new_3mends", rule, "four")]
        if reg == "cal_separate_nobeat":
            return c_main[("old", rule, "four")], c_main[("new_with_nobeat", rule, "four")]
        if reg == "cal_equal_old":
            return c_main[("old", rule, "four")], c_main[("old", rule, "four")]
        if reg == "cal_deep_strict_3mends":
            return s_cache[("deep_ge460m", "answer_strict", rule, "old")], s_cache[("deep_ge460m", "answer_strict", rule, "new_3mends")]
        return s_cache[("deep_ge460m", "answer_strict", rule, "old")], s_cache[("deep_ge460m", "answer_strict", rule, "new_with_nobeat")]

    d_store = {}
    d05_lines = []
    for reg in ("cal_separate_3mends", "cal_separate_nobeat", "cal_equal_old", "cal_deep_strict_3mends", "cal_deep_strict_nobeat"):
        for rule in ("follow_and_twice", "follow_only"):
            co, cn = cal_for(reg, rule)
            for tgt in ("ALL", *REGION_ORDER):
                res = deconv_one(co, cn, t_res[(tgt, rule)])
                d_store[(reg, rule, tgt)] = res
                pto, ptn, po, pn, ro, rn, dr, clpo, clpn, dc, sto, stn, gate, nto, ntn, yld, jm, tm, cm = res
                ol, oh, mco = ci_bounds(jm[0])
                nl, nh, mcn = ci_bounds(jm[1])
                dl, dh, mdc = ci_bounds(jm[2])
                d5l, d5h, md5 = ci_bounds(jm[3])
                tl, th, _ = ci_bounds(tm[2])
                cl, ch, _ = ci_bounds(cm[2])
                rl, rh, mr = ci_bounds(jm[4])
                yl, yh, _ = ci_bounds(jm[5])
                out.append(
                    f"DECONV | regime={reg} | rule={rule} | target={tgt} | "
                    f"cal_old=({pfmt(pto['tpr'])},{pfmt(pto['fpr'])},J={pfmt(pto['j'])}) | "
                    f"cal_new=({pfmt(ptn['tpr'])},{pfmt(ptn['fpr'])},J={pfmt(ptn['j'])}) | "
                    f"obs=({pfmt(po)},{pfmt(pn)}) | "
                    f"raw=({pfmt(ro)},{pfmt(rn)},d={pfmt(dr, plus=True)}[{pfmt(rl, plus=True)}..{pfmt(rh, plus=True)};m={mr}]) | "
                    f"clip_old={pfmt(clpo)}% ({pfmt(ol)} to {pfmt(oh)};m={mco}) | "
                    f"clip_new={pfmt(clpn)}% ({pfmt(nl)} to {pfmt(nh)};m={mcn}) | "
                    f"d_clip_joint={pfmt(dc, plus=True)}pp ({pfmt(dl, plus=True)} to {pfmt(dh, plus=True)};m={mdc}; p={sfmt(pval2(jm[2]), 5)}) | "
                    f"d_clip_tgtCI=({pfmt(tl, plus=True)} to {pfmt(th, plus=True)}) | "
                    f"d_clip_calCI=({pfmt(cl, plus=True)} to {pfmt(ch, plus=True)}) | "
                    f"status=({sto},{stn}) | gate={'PASS' if gate else 'FAIL'} | "
                    f"excl_nonpos=(old={jm[6]},new={jm[7]}) | "
                    f"oob_pct_old=(deg05={sfmt(100*jm[8]/10000,1)},lo={sfmt(100*jm[10]/10000,1)},hi={sfmt(100*jm[11]/10000,1)}) | "
                    f"oob_pct_new=(deg05={sfmt(100*jm[9]/10000,1)},lo={sfmt(100*jm[12]/10000,1)},hi={sfmt(100*jm[13]/10000,1)}) | "
                    f"Ntrue=({sfmt(nto,1)},{sfmt(ntn,1)}) | "
                    f"yield_pct={sfmt(yld, 1, True)} ({sfmt(yl, 1, True)} to {sfmt(yh, 1, True)})"
                )
                d05_lines.append(
                    f"DECONV_D005_SENS | regime={reg} | rule={rule} | target={tgt} | "
                    f"d_clip_Dgt0=({pfmt(dl, plus=True)} to {pfmt(dh, plus=True)};m={mdc}) | "
                    f"d_clip_Dgt005=({pfmt(d5l, plus=True)} to {pfmt(d5h, plus=True)};m={md5})"
                )
    out.extend(d05_lines)

    for reg, narm in (("cal_separate_3mends", "new_3mends"), ("cal_separate_nobeat", "new_with_nobeat")):
        for rule in ("follow_and_twice", "follow_only"):
            for tgt in ("ALL", *REGION_ORDER):
                for slbl, co, cn, tv in (
                    ("tgt_cal_dates", c_main[("old", rule, "four")], c_main[(narm, rule, "four")], t_date[(tgt, rule)]),
                    ("cal_rec_weeks_129", c_sw[("old", rule)], c_sw[(narm, rule)], t_res[(tgt, rule)]),
                ):
                    res = deconv_one(co, cn, tv)
                    dl, dh, mdc = ci_bounds(res[16][2])
                    out.append(
                        f"DECONV_CLUSTER_SENS | sens={slbl} | regime={reg} | rule={rule} | target={tgt} | "
                        f"d_clip_joint={pfmt(res[9], plus=True)}pp ({pfmt(dl, plus=True)} to {pfmt(dh, plus=True)};m={mdc}) | "
                        f"oob_new_hi={sfmt(100*res[16][13]/10000, 1)}% | gate={'PASS' if res[12] else 'FAIL'}"
                    )

    # 9 & 10. Mechanism helpers
    def bin_stat(rows: list[dict], fn, clusters: list[str], cfn, draws):
        cm = {c: i for i, c in enumerate(clusters)}
        agg = [[0, 0, 0, 0] for _ in clusters]
        for r in rows:
            fv = fn(r)
            if fv is None:
                continue
            dr = 1 if r["twice"] > 0.50 else 0
            ci = cm[cfn(r)]
            if fv:
                agg[ci][0] += dr
                agg[ci][1] += 1
            else:
                agg[ci][2] += dr
                agg[ci][3] += 1
        d1, n1, d0, n0 = (sum(x[k] for x in agg) for k in range(4))
        r1 = d1 / n1 if n1 else math.nan
        r0 = d0 / n0 if n0 else math.nan
        df = r1 - r0 if (not math.isnan(r1) and not math.isnan(r0)) else math.nan
        k1, k0 = n1 - d1, n0 - d0
        hal = 0
        if n1 == 0 or n0 == 0:
            orv = math.nan
        elif min(d1, k1, d0, k0) == 0:
            hal = 1
            orv = ((d1 + 0.5) * (k0 + 0.5)) / ((k1 + 0.5) * (d0 + 0.5))
        else:
            orv = (d1 * k0) / (k1 * d0)
        ds = []
        for d in draws:
            s0 = s1 = s2 = s3 = 0
            for idx, w in d:
                a0, a1, a2, a3 = agg[idx]
                s0 += w * a0
                s1 += w * a1
                s2 += w * a2
                s3 += w * a3
            if s1 and s3:
                ds.append(s0 / s1 - s2 / s3)
        lo, hi, _ = ci_bounds(ds)
        return d1, n1, d0, n0, r1, r0, df, lo, hi, pval2(ds), orv, hal

    def cont_stat(rows: list[dict], fn, clusters: list[str], cfn, draws):
        cm = {c: i for i, c in enumerate(clusters)}
        d_map: dict[float, dict[int, int]] = {}
        k_map: dict[float, dict[int, int]] = {}
        dv, kv = [], []
        for r in rows:
            v = fn(r)
            if v is None or math.isnan(v):
                continue
            v = float(v)
            ci = cm[cfn(r)]
            if r["twice"] > 0.50:
                dv.append(v)
                d_map.setdefault(v, {})[ci] = d_map.get(v, {}).get(ci, 0) + 1
            else:
                kv.append(v)
                k_map.setdefault(v, {})[ci] = k_map.get(v, {}).get(ci, 0) + 1
        dv.sort()
        kv.sort()
        nd, nk = len(dv), len(kv)
        md, q25d, q75d = q7(dv, 0.5), q7(dv, 0.25), q7(dv, 0.75)
        mk, q25k, q75k = q7(kv, 0.5), q7(kv, 0.25), q7(kv, 0.75)
        d_keys = sorted(d_map)
        k_keys = sorted(k_map)
        d_items = [(v, list(d_map[v].items())) for v in d_keys]
        k_items = [(v, list(k_map[v].items())) for v in k_keys]
        cd = wcliff_bisect(d_keys, [sum(c for _, c in it) for _, it in d_items], k_keys, [sum(c for _, c in it) for _, it in k_items])
        dm_l, cd_l = [], []
        mult = [0] * len(clusters)
        for dr in draws:
            for idx, w in dr:
                mult[idx] = w
            xv, xw = [], []
            for v, clist in d_items:
                w = sum(mult[ci] * cnt for ci, cnt in clist)
                if w:
                    xv.append(v)
                    xw.append(w)
            yv, yw = [], []
            for v, clist in k_items:
                w = sum(mult[ci] * cnt for ci, cnt in clist)
                if w:
                    yv.append(v)
                    yw.append(w)
            for idx, _ in dr:
                mult[idx] = 0
            if xv and yv:
                dm_l.append(wmed_bisect(xv, xw) - wmed_bisect(yv, yw))
                cd_l.append(wcliff_bisect(xv, xw, yv, yw))
        dml, dmh, _ = ci_bounds(dm_l)
        cdl, cdh, _ = ci_bounds(cd_l)
        return nd, nk, md, q25d, q75d, mk, q25k, q75k, md - mk, dml, dmh, cd, cdl, cdh, pval2(cd_l)

    h1_rec = {}
    for nm in ("old", "new_3mends"):
        ar = arms[nm]
        for cn, sub in (("follow_ge_0.15", [x for x in ar if x["follow"] >= 0.15]), ("all_lines", ar)):
            for gn, pr in (
                ("four_1_all", lambda x: x["four"] == 1),
                ("answer_1_strict", lambda x: x["answer"] == 1),
                ("side_only_four1_ans_ne1", lambda x: x["side_only"] == 1),
                ("side_only_ans_0", lambda x: x["four"] == 1 and x["answer"] == 0),
                ("side_only_ans_unask", lambda x: x["four"] == 1 and x["answer"] == -1),
                ("four_0_not_backed", lambda x: x["four"] == 0),
                ("four_unask", lambda x: x["four"] == -1),
            ):
                g = [x for x in sub if pr(x)]
                nd = sum(x["twice"] > 0.50 for x in g)
                nc = sum(x["nb"] == 1 for x in g)
                out.append(
                    f"MECH_COMPOSITION | arm={nm} | cond={cn} | group={gn} | n={len(g)} | "
                    f"twice_gt_0.5_n={nd} | twice_gt_0.5_pct={pfmt(nd / len(g))}% | "
                    f"in_beat_cluster_n={nc} | in_beat_cluster_pct={pfmt(nc / len(g))}%"
                )
        st = bin_stat([x for x in ar if x["four"] == 1 and x["follow"] >= 0.15], lambda x: x["side_only"], sad_dates, lambda x: x["cdate"], d_sd)
        h1_rec[nm] = st
        out.append(
            f"MECH_H1_CONTRAST | arm={nm} | side_only_drop={st[0]}/{st[1]} ({pfmt(st[4])}%) | "
            f"strict_ans1_drop={st[2]}/{st[3]} ({pfmt(st[5])}%) | "
            f"diff_pp={pfmt(st[6], plus=True)} ({pfmt(st[7], plus=True)} to {pfmt(st[8], plus=True)}; p={sfmt(st[9], 5)}) | "
            f"OR={sfmt(st[10], 2)} | haldane={st[11]}"
        )

    b_feats = [
        ("is_shallow_lt300m", lambda x: x["shallow"]),
        ("has_2x_line", lambda x: x["h2x"]),
        ("has_half_line", lambda x: x["hhalf"]),
        ("multi_line_within_15s", lambda x: x["ml"]),
        ("multi_whale_min_ge2", lambda x: x["mw_ge2"]),
        ("multi_whale_ge2_vs_eq1", lambda x: None if x["mw_any"] == 0 else (1 if x["mw_any"] >= 2 else 0)),
        ("min_whales_eq0", lambda x: 1 if x["mw_any"] == 0 else 0),
        ("in_beat_cluster", lambda x: x["nb"]),
        ("delay_lt_60ms", lambda x: 1 if x["ms"] < 60.0 else 0),
        ("delay_60_120ms", lambda x: 1 if 60.0 <= x["ms"] < 120.0 else 0),
        ("delay_120_250ms", lambda x: 1 if 120.0 <= x["ms"] < 250.0 else 0),
        ("delay_ge_250ms", lambda x: 1 if x["ms"] >= 250.0 else 0),
    ]
    c_feats = [
        ("ms", lambda x: x["ms"], 2),
        ("depth_m", lambda x: x["depth_m"], 1),
        ("delay_to_2way", lambda x: x["d2w"], 3),
        ("lines_within_15s", lambda x: float(x["w15"]), 2),
        ("click_rate_s", lambda x: x["crate"], 2),
        ("rec_whales", lambda x: float(x["rwhales"]), 2),
        ("min_whales_any", lambda x: float(x["mw_any"]), 2),
        ("whale_range_m", lambda x: x["w_range"], 1),
        ("whale_depth_m", lambda x: x["w_depth"], 1),
        ("whale_level_db", lambda x: x["w_level"], 2),
        ("track_span_s", lambda x: x["span"], 1),
        ("track_lines", lambda x: float(x["tlen"]), 2),
        ("abs_way", lambda x: x["abs_way"], 3),
        ("score", lambda x: x["score"], 2),
        ("follow", lambda x: x["follow"], 3),
        ("twice", lambda x: x["twice"], 3),
        ("pairs", lambda x: float(x["pairs"]), 1),
        ("above", lambda x: float(x["above"]), 1),
        ("above_ratio", lambda x: x["above_ratio"], 3),
        ("tail_ms", lambda x: x["tail_ms"], 2),
        ("tail_out", lambda x: x["tail_out"], 2),
        ("tail_clicks", lambda x: x["tail_clicks"], 1),
    ]
    mb, mc = {}, {}
    for tl, pr in (("four_1", lambda x: x["four"] == 1), ("answer_1_strict", lambda x: x["answer"] == 1)):
        for nm in ("old", "new_3mends"):
            sub = [x for x in arms[nm] if pr(x) and x["follow"] >= 0.15]
            for fn_n, fn in b_feats:
                st = bin_stat(sub, fn, sad_dates, lambda x: x["cdate"], d_sd)
                mb[(tl, nm, fn_n)] = st
                out.append(
                    f"MECH_BIN | truth={tl} | arm={nm} | feat={fn_n} | "
                    f"f1_drop={st[0]}/{st[1]} ({pfmt(st[4])}%) | f0_drop={st[2]}/{st[3]} ({pfmt(st[5])}%) | "
                    f"diff_pp={pfmt(st[6], plus=True)} ({pfmt(st[7], plus=True)} to {pfmt(st[8], plus=True)}; p={sfmt(st[9], 5)}) | "
                    f"OR={sfmt(st[10], 2)} | haldane={st[11]}"
                )
            for fn_n, fn, dg in c_feats:
                st = cont_stat(sub, fn, sad_dates, lambda x: x["cdate"], d_sc)
                mc[(tl, nm, fn_n)] = st
                out.append(
                    f"MECH_CONT | truth={tl} | arm={nm} | feat={fn_n} | n_drop={st[0]} | n_keep={st[1]} | "
                    f"med_drop={sfmt(st[2], dg)} ({sfmt(st[3], dg)}-{sfmt(st[4], dg)}) | "
                    f"med_keep={sfmt(st[5], dg)} ({sfmt(st[6], dg)}-{sfmt(st[7], dg)}) | "
                    f"diff_med={sfmt(st[8], dg, True)} ({sfmt(st[9], dg, True)} to {sfmt(st[10], dg, True)}) | "
                    f"cliffs_delta={sfmt(st[11], 4, True)} ({sfmt(st[12], 4, True)} to {sfmt(st[13], 4, True)}; p={sfmt(st[14], 5)})"
                )

    ub_feats = [
        ("is_shallow_lt300m", lambda x: x["shallow"]),
        ("has_2x_line", lambda x: x["h2x"]),
        ("multi_line_within_15s", lambda x: x["ml"]),
        ("multi_whale_ge2_vs_eq1", lambda x: None if x["mw_any"] == 0 else (1 if x["mw_any"] >= 2 else 0)),
        ("delay_ge_250ms", lambda x: 1 if x["ms"] >= 250.0 else 0),
    ]
    uc_feats = [
        ("ms", lambda x: x["ms"], 2),
        ("delay_to_2way", lambda x: x["d2w"], 3),
        ("lines_within_15s", lambda x: float(x["w15"]), 2),
        ("click_rate_s", lambda x: x["crate"], 2),
        ("abs_way", lambda x: x["abs_way"], 3),
        ("follow", lambda x: x["follow"], 3),
        ("above_ratio", lambda x: x["above_ratio"], 3),
    ]
    for tl, pr in (("four_1", lambda x: x["four"] == 1), ("answer_1_strict", lambda x: x["answer"] == 1)):
        for nm in ("old", "new_3mends"):
            sub = [x for x in arms[nm] if pr(x)]
            for fn_n, fn in ub_feats:
                st = bin_stat(sub, fn, sad_dates, lambda x: x["cdate"], d_sd)
                out.append(
                    f"MECH_UNCOND_BIN | truth={tl} | arm={nm} | feat={fn_n} | "
                    f"f1_drop={st[0]}/{st[1]} ({pfmt(st[4])}%) | f0_drop={st[2]}/{st[3]} ({pfmt(st[5])}%) | "
                    f"diff_pp={pfmt(st[6], plus=True)} ({pfmt(st[7], plus=True)} to {pfmt(st[8], plus=True)}) | "
                    f"OR={sfmt(st[10], 2)}"
                )
            for fn_n, fn, dg in uc_feats:
                st = cont_stat(sub, fn, sad_dates, lambda x: x["cdate"], d_sc)
                out.append(
                    f"MECH_UNCOND_CONT | truth={tl} | arm={nm} | feat={fn_n} | n_drop={st[0]} | n_keep={st[1]} | "
                    f"med_drop={sfmt(st[2], dg)} | med_keep={sfmt(st[5], dg)} | "
                    f"cliffs_delta={sfmt(st[11], 4, True)} ({sfmt(st[12], 4, True)} to {sfmt(st[13], 4, True)})"
                )

    # 11. Bridge to T-5592
    for tgt in ("ALL", *REGION_ORDER):
        st = six_cln if tgt == "ALL" else [x for x in six_cln if x["region"] == tgt]
        for fnd in ("old", "new"):
            fl = [x for x in st if x["finder"] == fnd and x["follow"] >= 0.15]
            drp = [x for x in fl if x["twice"] > 0.50]
            kep = [x for x in fl if x["twice"] <= 0.50]
            nd, nk = len(drp), len(kep)
            in_bc = sum(x["nb"] for x in drp)
            eq1 = sum(x["nb_bad"] == 1 for x in drp)
            ge2 = sum(x["nb_bad"] >= 2 for x in drp)
            ge3 = sum(x["nb_bad"] >= 3 for x in drp)
            harm = sum(x["h2x"] == 1 or x["hhalf"] == 1 for x in drp)
            bch = sum(x["nb"] == 1 and (x["h2x"] == 1 or x["hhalf"] == 1) for x in drp)
            bchw = sum(x["nb"] == 1 and (x["h2x"] == 1 or x["hhalf"] == 1) and x["way"] == 0.0 for x in drp)
            out.append(
                f"BRIDGE_T5592_SUMMARY | target={tgt} | finder={fnd} | n_fol={len(fl)} | "
                f"n_drop={nd} ({pfmt(nd / len(fl))}%) | "
                f"drop_in_beat_cluster={in_bc}/{nd} ({pfmt(in_bc / nd)}%) | "
                f"drop_nb_bad60s=(eq1:{eq1},ge2:{ge2},ge3:{ge3}) | "
                f"drop_harm=(any:{harm},bc_and_harm:{bch},bc_harm_way0:{bchw}) | "
                f"drop_has2x={sum(x['h2x'] for x in drp)}/{nd} ({pfmt(sum(x['h2x'] for x in drp) / nd)}%) | "
                f"keep_has2x={sum(x['h2x'] for x in kep)}/{nk} ({pfmt(sum(x['h2x'] for x in kep) / nk)}%) | "
                f"drop_multi={sum(x['ml'] for x in drp)}/{nd} ({pfmt(sum(x['ml'] for x in drp) / nd)}%) | "
                f"keep_multi={sum(x['ml'] for x in kep)}/{nk} ({pfmt(sum(x['ml'] for x in kep) / nk)}%) | "
                f"med_in30s_all={sfmt(q7([float(x['in_30s']) for x in fl], 0.5), 1)} | "
                f"med_ms=({sfmt(q7([x['ms'] for x in drp], 0.5), 1)} vs {sfmt(q7([x['ms'] for x in kep], 0.5), 1)}) | "
                f"med_sounds=({sfmt(q7([float(x['sounds']) for x in drp], 0.5), 1)} vs {sfmt(q7([float(x['sounds']) for x in kep], 0.5), 1)})"
            )

    d_6c = gen_mults(len(six_weeks), 2000, 20270105)
    t59_cf = (
        ("ms", lambda x: x["ms"], 2), ("delay_to_2way", lambda x: x["d2w"], 3),
        ("lines_within_15s", lambda x: float(x["w15"]), 2), ("sounds", lambda x: float(x["sounds"]), 1),
        ("in_30s", lambda x: float(x["in_30s"]), 1), ("abs_way", lambda x: x["abs_way"], 3),
        ("track_span_s", lambda x: x["span"], 1), ("score", lambda x: x["score"], 2),
        ("follow", lambda x: x["follow"], 3),
    )
    for fnd in ("old", "new"):
        fl = [x for x in six_cln if x["finder"] == fnd and x["follow"] >= 0.15]
        for fn_n, fn in (("has_2x_line", lambda x: x["h2x"]), ("in_beat_cluster", lambda x: x["nb"]), ("multi_line_within_15s", lambda x: x["ml"])):
            st = bin_stat(fl, fn, six_weeks, lambda x: x["rweek"], d_6w)
            out.append(
                f"BRIDGE_T5592_ALL_BIN | finder={fnd} | feat={fn_n} | "
                f"f1_drop={st[0]}/{st[1]} ({pfmt(st[4])}%) | f0_drop={st[2]}/{st[3]} ({pfmt(st[5])}%) | "
                f"diff_pp={pfmt(st[6], plus=True)} ({pfmt(st[7], plus=True)} to {pfmt(st[8], plus=True)})"
            )
        for fn_n, fn, dg in t59_cf:
            st = cont_stat(fl, fn, six_weeks, lambda x: x["rweek"], d_6c)
            out.append(
                f"BRIDGE_T5592_ALL_CONT | finder={fnd} | feat={fn_n} | n_drop={st[0]} | n_keep={st[1]} | "
                f"med_drop={sfmt(st[2], dg)} | med_keep={sfmt(st[5], dg)} | "
                f"cliffs_delta={sfmt(st[11], 4, True)} ({sfmt(st[12], 4, True)} to {sfmt(st[13], 4, True)})"
            )

    for reg in REGION_ORDER:
        sub_r = [x for x in six_cln if x["region"] == reg]
        for fnd in ("old", "new"):
            fl = [x for x in sub_r if x["finder"] == fnd and x["follow"] >= 0.15]
            drp = [x for x in fl if x["twice"] > 0.50]
            kep = [x for x in fl if x["twice"] <= 0.50]
            for fn_n, fn, dg in t59_cf:
                dv = sorted(float(fn(x)) for x in drp)
                kv = sorted(float(fn(x)) for x in kep)
                md = q7(dv, 0.5) if dv else math.nan
                mk = q7(kv, 0.5) if kv else math.nan
                cd = wcliff_bisect(dv, [1] * len(dv), kv, [1] * len(kv)) if (dv and kv) else math.nan
                out.append(
                    f"BRIDGE_T5592_REG_CONT | region={reg} | finder={fnd} | feat={fn_n} | "
                    f"n_drop={len(dv)} | n_keep={len(kv)} | med_drop={sfmt(md, dg)} | "
                    f"med_keep={sfmt(mk, dg)} | cliffs_delta={sfmt(cd, 4, True)}"
                )

    # 12. Verdicts
    def nz(lo: float, hi: float) -> bool:
        return (not math.isnan(lo)) and (not math.isnan(hi)) and (lo > 0.0 or hi < 0.0)

    d3 = diffs[("four", "follow_and_twice", "new_3mends", "old")]
    dn = diffs[("four", "follow_and_twice", "new_with_nobeat", "old")]
    dm = diffs[("four", "follow_and_twice", "new_with_nobeat", "new_3mends")]
    a1 = (
        (abs(d3[0]) >= 0.05 and nz(d3[1], d3[2])) or (abs(d3[3]) >= 0.05 and nz(d3[4], d3[5]))
        or (abs(dn[0]) >= 0.05 and nz(dn[1], dn[2])) or (abs(dn[3]) >= 0.05 and nz(dn[4], dn[5]))
    )
    a2 = (abs(dm[0]) >= 0.03 and nz(dm[1], dm[2])) or (abs(dm[3]) >= 0.03 and nz(dm[4], dm[5]))
    aft = t_res[("ALL", "follow_and_twice")]
    rlo, rhi, _ = ci_bounds(aft["bdrej"])
    shrk = 1.0 - sym_all["dp"] / aft["dp"]
    a3 = abs(aft["drej"]) >= 0.15 and nz(rlo, rhi) and shrk >= 0.50
    any_a = nz(d3[1], d3[2]) or nz(d3[4], d3[5]) or nz(dn[1], dn[2]) or nz(dn[4], dn[5]) or nz(dm[1], dm[2]) or nz(dm[4], dm[5]) or nz(rlo, rhi)
    va = "CIRCULARITY_AND_UNEQUAL_JUDGE_CONFIRMED" if (a1 or a2 or a3) else "MODERATE_JUDGE_ASYMMETRY" if any_a else "NO_EVIDENCE_OF_JUDGE_ASYMMETRY"
    out.append(
        f"VERDICT_A | outcome={va} | cond_a1_sadeon_5pp={a1} | cond_a2_mend5_3pp={a2} | "
        f"cond_a3_t5592_rej_and_shrink={a3} | t5592_rej_diff_pp={pfmt(aft['drej'], plus=True)} | "
        f"t5592_sym_gap_shrink_pct={sfmt(100 * shrk, 1)}"
    )

    for tgt in ("ALL", *REGION_ORDER):
        rft = d_store[("cal_separate_nobeat", "follow_and_twice", tgt)]
        rf = d_store[("cal_separate_nobeat", "follow_only", tgt)]
        l1, h1, _ = ci_bounds(rft[16][2])
        l2, h2, _ = ci_bounds(rf[16][2])
        if rft[12] and rf[12] and l1 > 0.0 and l2 > 0.0:
            vb = "DECONVOLVED_PRECISION_GAIN_SUPPORTED"
        elif rft[12] and h1 < 0.0:
            vb = "DECONVOLVED_PRECISION_LOSS_DETECTED"
        else:
            vb = "PRECISION_GAIN_UNVERIFIED_NON_TRANSPORTABLE"
        out.append(
            f"VERDICT_B | target={tgt} | outcome={vb} | ft_gate={'PASS' if rft[12] else 'FAIL'} | "
            f"ft_d_clip={pfmt(rft[9], plus=True)}pp ({pfmt(l1, plus=True)} to {pfmt(h1, plus=True)}) | "
            f"f_gate={'PASS' if rf[12] else 'FAIL'} | "
            f"f_d_clip={pfmt(rf[9], plus=True)}pp ({pfmt(l2, plus=True)} to {pfmt(h2, plus=True)})"
        )

    for nm in ("old", "new_3mends"):
        h1 = h1_rec[nm]
        vh1 = "PRIMARY_DRIVER" if h1[5] < 0.10 else "SECONDARY_CONTRIBUTOR" if (h1[6] >= 0.10 and nz(h1[7], h1[8])) else "NOT_SUPPORTED"
        bsh = mb[("answer_1_strict", nm, "is_shallow_lt300m")]
        b2x = mb[("answer_1_strict", nm, "has_2x_line")]
        cms = mc[("answer_1_strict", nm, "ms")]
        cd2 = mc[("answer_1_strict", nm, "delay_to_2way")]
        h2p = (bsh[6] >= 0.15 and nz(bsh[7], bsh[8])) or (b2x[6] >= 0.25 and nz(b2x[7], b2x[8])) or (abs(cms[11]) >= 0.25 and nz(cms[12], cms[13])) or (abs(cd2[11]) >= 0.25 and nz(cd2[12], cd2[13]))
        h2s = (bsh[6] >= 0.08 and nz(bsh[7], bsh[8])) or (b2x[6] >= 0.08 and nz(b2x[7], b2x[8])) or (abs(cms[11]) >= 0.12 and nz(cms[12], cms[13])) or (abs(cd2[11]) >= 0.12 and nz(cd2[12], cd2[13]))
        vh2 = "PRIMARY_DRIVER" if h2p else "SECONDARY_CONTRIBUTOR" if h2s else "NOT_SUPPORTED"

        bml = mb[("answer_1_strict", nm, "multi_line_within_15s")]
        bmw = mb[("answer_1_strict", nm, "multi_whale_min_ge2")]
        ccr = mc[("answer_1_strict", nm, "click_rate_s")]
        cln = mc[("answer_1_strict", nm, "lines_within_15s")]
        h3p = (bml[6] >= 0.15 and nz(bml[7], bml[8])) or (bmw[6] >= 0.15 and nz(bmw[7], bmw[8])) or (abs(ccr[11]) >= 0.25 and nz(ccr[12], ccr[13])) or (abs(cln[11]) >= 0.25 and nz(cln[12], cln[13]))
        h3s = (bml[6] >= 0.08 and nz(bml[7], bml[8])) or (bmw[6] >= 0.08 and nz(bmw[7], bmw[8])) or (abs(ccr[11]) >= 0.12 and nz(ccr[12], ccr[13])) or (abs(cln[11]) >= 0.12 and nz(cln[12], cln[13]))
        vh3 = "PRIMARY_DRIVER" if h3p else "SECONDARY_CONTRIBUTOR" if h3s else "NOT_SUPPORTED"

        h4c = [mc[("answer_1_strict", nm, f)] for f in ("score", "follow", "track_span_s", "abs_way")]
        vh4 = "PRIMARY_DRIVER" if any(abs(c[11]) >= 0.25 and nz(c[12], c[13]) for c in h4c) else "SECONDARY_CONTRIBUTOR" if any(abs(c[11]) >= 0.12 and nz(c[12], c[13]) for c in h4c) else "NOT_SUPPORTED"
        out.append(
            f"VERDICT_C | arm={nm} | H1_side_only_beats={vh1} | H2_multipath_depth_delay={vh2} | "
            f"H3_whale_click_crowding={vh3} | H4_weak_short_unstable_track={vh4} | "
            f"H3_signs=(multi_line={pfmt(bml[6], plus=True)}pp,multi_whale={pfmt(bmw[6], plus=True)}pp,"
            f"click_rate_cd={sfmt(ccr[11], 4, True)},lines15s_cd={sfmt(cln[11], 4, True)})"
        )
    return out


def main() -> int:
    expected = [
        ln for ln in SUMMARY.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    computed = recompute_all_data_lines()
    if len(expected) != len(computed):
        sys.stderr.write(f"RECOUNT FAIL: line count mismatch ({len(computed)} computed vs {len(expected)} in summary.txt)\n")
        return 1
    mismatches = 0
    for idx, (e, c) in enumerate(zip(expected, computed), 1):
        if e != c:
            mismatches += 1
            if mismatches <= 10:
                sys.stderr.write(f"MISMATCH data line {idx}:\n  summary: {e}\n  recount: {c}\n")
    if mismatches:
        sys.stderr.write(f"RECOUNT FAIL: {mismatches} mismatches out of {len(expected)} data lines.\n")
        return 1
    print(f"RECOUNT PASS: verified {len(computed)}/{len(expected)} data lines (100.0%, 0 skipped, 0 mismatches).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

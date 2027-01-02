#!/usr/bin/env python3
"""Plant links of known size into no-real-link worlds and count how often each study's own rule says "found".

Follows plan.md. The three score.py are imported unchanged. Standard library only.
  python3 -I experiments/partner-test-sensitivity/sensitivity.py --data-dir "$D" --work "$W"
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import random
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KINDS = ("turned", "family")
PER_KIND = 100
WORLDS = [(k, s) for k in KINDS for s in range(1, PER_KIND + 1)]


def module(name, folder):
    spec = importlib.util.spec_from_file_location(name, ROOT / "experiments" / folder / "score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = module("t4571", "partner-bout-termination")
P = module("t4560", "post-overlap-perturbation")
M = module("t4553", "match-response-latency")


def published(folder):
    return json.loads((ROOT / "experiments" / folder / "results.json").read_text(encoding="utf-8"))


L = math.log
F = [1.05, 1.1, 1.2, 1.35, 1.6]
SIZES = {
    "type_match": [0.02, 0.035, 0.07, 0.12, 0.20],
    "ln_dur_partner": [0.02, 0.035, 0.07, 0.12, 0.20],
    "P1_Delta_tempo": [L(f) for f in (1.02, 1.05, 1.1, 1.2, 1.35)],
    "P2_Delta_abs_tempo": [L(f) for f in F],
    "P3_Delta_switch": [0.02, 0.05, 0.10, 0.15, 0.25],
    "E3b": [L(f) for f in F + [2.0]],
}
STUDY_TARGETS = {
    "T-4571": ["type_match", "ln_dur_partner"],
    "T-4560": ["P1_Delta_tempo", "P2_Delta_abs_tempo", "P3_Delta_switch"],
    "T-4553": ["E3b"],
}


def signed(target):
    return [0.0] + [sg * s for sg in (1, -1) for s in SIZES[target]]


class Ctx:
    """Fixed things taken from the published tables."""

    def __init__(self, data, work):
        self.data, self.work = data, work
        s19a = data / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
        self.s19a = s19a
        pairs = ROOT / "tools" / "coda-pairs.csv"
        self.keys = S.load_s19a_rows(s19a, second_lines=S.load_coda_pairs_second(pairs))[2]
        self.nums = P.load_excluded_coda_nums(s19a, pairs)[1]
        real = M.load_s19a_rows(s19a)
        lines = M.load_second_lines(pairs)
        self.ids = {r["coda_id"] for r in real if r["line"] in lines}
        self.null4560 = published("post-overlap-perturbation")["null_calibration"]
        cal = published("match-response-latency")["null_calibration"]
        self.null4553 = {k: [w["E3b_adj"] for w in cal[k]["worlds"]] for k in KINDS}


CTX: Ctx


def read_table(path):
    with path.open("r", encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write_table(path, head, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, head)
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- T-4571

def events_4571(path):
    """The study's events, with what planting needs: onset, bout end and CSV row."""
    rows = S.load_s19a_rows(path)[0]
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    out = []
    for tag in sorted(tags):
        focals = sorted((r for r in tags[tag] if r["focal"] == 1), key=lambda r: (r["tsto"], r["line_no"]))
        partners = sorted((r for r in tags[tag] if r["focal"] == 0), key=lambda r: (r["tsto"], r["line_no"]))
        last = [0.0] * len(focals)
        for i in range(len(focals) - 1, -1, -1):
            chained = i + 1 < len(focals) and focals[i + 1]["tsto"] - focals[i]["tsto"] <= 30.0
            last[i] = last[i + 1] if chained else focals[i]["tsto"]
        j = 0
        for i, f in enumerate(focals):
            t = f["tsto"]
            nxt = focals[i + 1]["tsto"] if i + 1 < len(focals) else math.inf
            while j < len(partners) and partners[j]["tsto"] <= t:
                j += 1
            if j == len(partners) or not (partners[j]["tsto"] - t <= 10.0 and partners[j]["tsto"] < nxt):
                continue
            if f["fkey"] in CTX.keys:
                continue
            p = partners[j]
            out.append({
                "tag": tag, "stratum": (f["date"], tag), "t": t, "last": last[i], "stop": nxt - t > 30.0,
                "x": math.log(p["dur"]),
                "same": None if f["guy_type"] is None or p["guy_type"] is None else f["guy_type"] == p["guy_type"],
            })
    return out


def high_flags(events, target):
    """True/False group of each event (None: in neither), from S.build_events-like dicts."""
    if target == "type_match":
        return [e["same"] for e in events]
    by = defaultdict(list)
    for e in events:
        by[e["stratum"]].append(e["x"])
    med = {k: statistics.median(v) for k, v in by.items()}
    return [e["x"] > med[e["stratum"]] for e in events]


def plant_4571(rows, events, target, size, key):
    if size == 0:
        return rows
    rng = random.Random(key)
    want = size > 0
    group = [g is not None and g == want for g in high_flags(events, target)]
    members = [e["stop"] for e, g in zip(events, group) if g]
    q = abs(size) / (1 - sum(members) / len(members))
    cut = defaultdict(list)
    for e, g in zip(events, group):
        u = rng.random()
        gone = any(a < e["t"] <= b for a, b in cut[e["tag"]])
        if g and not e["stop"] and not gone and u < q:
            cut[e["tag"]].append((e["t"], e["last"] + 0.15))
    return [
        r for r in rows
        if not (r["Focal"].strip() in ("1", "1.0") and any(a < float(r["TsTo"]) <= b for a, b in cut.get(r["Tag"].strip(), ())))
    ]


def score_4571(path, target):
    events = S.build_events(S.load_s19a_rows(path)[0], CTX.keys)[0]
    res = S.evaluate_fe_ols(
        S.make_predictor_records(events, target), S.SEEDS[target]["boot"], S.SEEDS[target]["perm"])
    flat = [{
        "stratum": e["stratum"], "x": e["ln_dur_partner"], "stop": e["stop"],
        "same": None if e["guy_focal"] is None or e["guy_partner"] is None else e["guy_focal"] == e["guy_partner"],
    } for e in events]
    flags = high_flags(flat, target)
    share = {g: statistics.fmean(e["stop"] for e, f in zip(flat, flags) if f is g) for g in (True, False)}
    return res["passed_real_gate"], res["beta"], share[True] - share[False]


# ---------------------------------------------------------------- T-4560

def transitions_4560(path):
    """(coda i+1 row, type of i, tag, overlapped, switched) in the scorer's order."""
    rows = P.remove_single_tag_duplicates(P.parse_rows(path))[0]
    other, groups = defaultdict(list), defaultdict(list)
    for r in rows:
        if r["Focal"] != "1.0":
            other[r["Tag"]].append(r)
        elif r["Duration"] > 0:
            groups[(r["Date"], r["Tag"], r["Bout"], r["Whale"])].append(r)
    out = []
    for key in sorted(groups):
        seq = sorted(groups[key], key=lambda r: (r["TsTo"], r["orig_idx"]))
        for a, b in zip(seq, seq[1:]):
            if not 0.0 < b["TsTo"] - a["End"] <= 10.0:
                continue
            ta, tb = a["guy_coda_type"], b["guy_coda_type"]
            if not ta or not tb or a["codaNUM2018"] in CTX.nums:
                continue
            ov = any(o["TsTo"] < a["End"] and o["End"] > a["TsTo"] for o in other[key[1]])
            out.append((b["orig_idx"], ta, key[1], ov, ta != tb))
    return out


def plant_4560(rows, trans, target, size, key):
    if size == 0:
        return rows
    rng = random.Random(key)
    want = size > 0
    members = [t[4] for t in trans if t[3] == want]
    q = abs(size) / (1 - sum(members) / len(members)) if target == "P3_Delta_switch" else 0.0
    types = defaultdict(list)
    for r in rows:
        if r["Focal"].strip() == "1.0" and r["guy_coda_type"].strip():
            types[r["Tag"]].append(r["guy_coda_type"].strip())
    new = list(rows)
    for idx, type_i, tag, ov, switched in trans:
        u, v = rng.random(), rng.random()
        if target == "P1_Delta_tempo":
            if ov:
                new[idx] = dict(new[idx], Duration=repr(float(new[idx]["Duration"]) * math.exp(size)))
        elif target == "P2_Delta_abs_tempo":
            if ov == want:
                s = abs(size) if u < 0.5 else -abs(size)
                new[idx] = dict(new[idx], Duration=repr(float(new[idx]["Duration"]) * math.exp(s)))
        elif ov == want and not switched and u < q:
            others = [t for t in types[tag] if t != type_i]
            if others:
                new[idx] = dict(new[idx], guy_coda_type=others[int(v * len(others))])
    return new


def score_4560(path):
    tr = P.extract_transitions(P.parse_rows(path), CTX.nums)[0]
    est, info = P.compute_stratified_estimates(tr)
    real = {
        "estimates": est,
        "bootstrap": P.date_cluster_bootstrap(tr),
        "permutation": P.within_stratum_permutation(tr, est),
        "lodo": P.lodo_sensitivity(tr, est, info["informative_dates"]),
    }
    per = P.evaluate_decision(real, CTX.null4560)["per_estimand"]
    return {k: (per[k]["supported"], est[k]) for k in P.ESTIMANDS}


# ---------------------------------------------------------------- T-4553

def plant_4553(rows, parsed, pairs, size):
    if size == 0:
        return rows
    lag = {(p["tag"], p["coda_id_b"]): p["lag"] for p in pairs if p["match"] == 1}
    tags = defaultdict(list)
    for r in parsed:
        tags[r["tag"]].append(r)
    new = list(rows)
    for tag, grp in tags.items():
        shift = 0.0
        for r in sorted(grp, key=lambda r: (r["onset"], r["coda_id"])):
            shift += lag.get((tag, r["coda_id"]), 0.0) * (math.exp(size) - 1)
            if shift:
                i = r["line"] - 2
                new[i] = dict(new[i], TsTo=repr(r["onset"] + shift))
    return new


def score_4553(pairs):
    """The study's rule, cheapest condition first, with its seeds and draw order."""
    dates, grams, nn, dim = M.build_date_grams(pairs)[:4]
    ones = {d: 1 for d in dates}
    b = M.schur_ols_last_col(M.sum_grams(dim, grams, ones), nn)
    no = (False, b)
    if abs(b) <= 0.05:
        return no
    sg = 1 if b > 0 else -1
    e3a = M.compute_e3a(pairs)[0]
    if e3a is None or e3a * sg <= 0:
        return no
    d4, g4, n4, dim4 = M.build_date_grams(pairs, include_pace=True)[:4]
    e4 = M.schur_ols_last_two(M.sum_grams(dim4, g4, {d: 1 for d in d4}), n4)[0]
    if e4 is None or e4 * sg <= 0:
        return no
    for kind, need in (("family", 19), ("turned", 18)):
        if sum((b - x) * sg > 0 for x in CTX.null4553[kind]) < need:
            return no
    for d in dates:
        v = M.schur_ols_last_col(M.sum_grams(dim, grams, dict(ones, **{d: 0})), nn)
        if v is not None and v * sg <= 0:
            return no
    rng = random.Random(M.SEED_BOOT)
    boot = []
    for _ in range(M.B_BOOT):
        counts = defaultdict(int)
        for _ in range(len(dates)):
            counts[dates[rng.randrange(len(dates))]] += 1
        v = M.schur_ols_last_col(M.sum_grams(dim, grams, counts), nn)
        if v is not None:
            boot.append(v)
    boot.sort()
    if M.quantile(boot, 0.025 if sg > 0 else 0.975) * sg <= 0:
        return no
    weights = M.compute_fwl_weights_e3b(pairs)[0]
    by = defaultdict(list)
    for i, p in enumerate(pairs):
        by[p["date"]].append(i)
    rng = random.Random(M.SEED_PERM)
    ge = 0
    for _ in range(M.B_PERM):
        s = 0.0
        for d in dates:
            vals = [pairs[i]["y"] for i in by[d]]
            rng.shuffle(vals)
            for i, y in zip(by[d], vals):
                s += weights[i] * y
        ge += abs(s) >= abs(b) - 1e-12
    return (1 + ge) / (M.B_PERM + 1) <= 0.05, b


def full_4553(pairs):
    """The same rule on the scorer's unchanged evaluate_pairs, for the equivalence test."""
    r = M.evaluate_pairs(pairs)
    b = r["E3b_adj"]
    sg = 1 if b > 0 else -1
    lo, hi = r["CI95_E3b"]
    return (
        abs(b) > 0.05 and (lo if sg > 0 else hi) * sg > 0 and r["p_perm_E3b"] <= 0.05 and r["LODO_E3b_same_sign"]
        and r["E3a_date_typeB"] * sg > 0 and r["E4_pace_adj"] * sg > 0
        and all(sum((b - x) * sg > 0 for x in CTX.null4553[k]) >= n for k, n in (("family", 19), ("turned", 18)))
    ), b


# ---------------------------------------------------------------- one world

def run_world(job):
    """job = (study, kind, seed, {target: sizes}). Returns {(target, size): (found, estimate, natural)}."""
    study, kind, seed, wanted = job
    path = CTX.work / "nulls" / f"{kind}{seed:02d}" / "retag.csv"
    tmp = CTX.work / f"planted-{study}-{kind}{seed}.csv"
    head, rows = read_table(path)
    out = {}
    if study == "T-4571":
        events = events_4571(path)
        for target, sizes in wanted.items():
            for size in sizes:
                write_table(tmp, head, plant_4571(rows, events, target, size, f"{study}|{target}|{kind}|{seed}"))
                out[target, size] = score_4571(tmp, target)
    elif study == "T-4560":
        trans = transitions_4560(path)
        zero = None
        for target, sizes in wanted.items():
            for size in sizes:
                if size == 0 and zero is not None:
                    res = zero
                else:
                    write_table(tmp, head, plant_4560(rows, trans, target, size, f"{study}|{target}|{kind}|{seed}"))
                    res = score_4560(tmp)
                if size == 0:
                    zero = res
                found, est = res[target]
                out[target, size] = (found, est, est)
    else:
        parsed = M.load_s19a_rows(path)
        pairs = M.build_pairs(parsed, CTX.ids)
        for size in wanted["E3b"]:
            write_table(tmp, head, plant_4553(rows, parsed, pairs, size))
            planted = M.build_pairs(M.load_s19a_rows(tmp), CTX.ids)
            found, est = score_4553(planted)
            out["E3b", size] = (found, est, est)
    tmp.unlink(missing_ok=True)
    return out


# ---------------------------------------------------------------- summary

def crossing(sizes, rates, level):
    """Smallest size found in `level` of worlds, linear between grid points; None if not reached."""
    pts = [(0.0, rates[0])] + list(zip(sizes, rates[1:]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y1 >= level:
            return x1 if y0 >= level else x0 + (x1 - x0) * (level - y0) / (y1 - y0)
    return None


def summarise(target, per_world):
    zero = [w[target, 0.0] for w in per_world]
    out = {"false_alarms": sum(z[0] for z in zero), "directions": {}}
    sizes = {}
    for sg, name in ((1, "positive"), (-1, "negative")):
        cells = []
        for s in [0.0] + SIZES[target]:
            res = [w[target, sg * s if s else 0.0] for w in per_world]
            cells.append({
                "size": sg * s if s else 0.0,
                "found": "".join("1" if r[0] else "0" for r in res),
                "n_found": sum(r[0] for r in res),
                "estimates": [round(r[1], 6) for r in res],
                **({"naturals": [round(r[2], 6) for r in res]} if any(r[1] != r[2] for r in res) else {}),
                "n_found_wrong_sign": sum(bool(r[0]) and r[1] * sg < 0 for r in res) if s else 0,
                "shift_mean": statistics.fmean(r[1] - z[1] for r, z in zip(res, zero)),
                "natural_shift_mean": statistics.fmean(r[2] - z[2] for r, z in zip(res, zero)),
            })
        rates = [c["n_found"] / len(per_world) for c in cells]
        d = {"cells": cells}
        for level in (0.5, 0.8):
            x = crossing(SIZES[target], rates, level)
            tag = f"{int(level * 100)}"
            d["size" + tag] = None if x is None else sg * x
            for field in ("shift_mean", "natural_shift_mean"):
                y = [c[field] for c in cells]
                d[f"{field}_at_{tag}"] = None if x is None else _interp([0.0] + SIZES[target], y, x)
        sizes[name] = d
    out["directions"] = sizes
    out["zero_estimate_mean"] = statistics.fmean(z[1] for z in zero)
    return out


def _interp(xs, ys, x):
    for (x0, y0), (x1, y1) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError(x)


R_M = {
    "type_match": (0.035, 0.07), "ln_dur_partner": (0.035, 0.07),
    "P1_Delta_tempo": (L(1.05), L(1.2)), "P2_Delta_abs_tempo": (L(1.1), L(1.2)),
    "P3_Delta_switch": (0.05, 0.15), "E3b": (L(1.2), L(1.4)),
}


def word(target, false_alarms, size80, n):
    r, m = R_M[target]
    if false_alarms > n / 10:
        return "false alarms too frequent"
    if size80 is not None and abs(size80) <= r + 1e-12:
        return "could have seen a change of X or more"
    if size80 is not None and abs(size80) <= m + 1e-12:
        return "could see only a large change, X or more"
    return "could see nothing of plausible size"


def published_agrees(data):
    """Reproduce the published point estimates on the real table, and return the published 95% intervals."""
    a = published("partner-bout-termination")["real_primary"]
    b = published("post-overlap-perturbation")["real_s19a"]
    c = published("match-response-latency")["real_primary"]
    ev = S.build_events(S.load_s19a_rows(data)[0], CTX.keys)[0]
    ci = {}
    for k in STUDY_TARGETS["T-4571"]:
        got = S.evaluate_fe_ols(S.make_predictor_records(ev, k), S.SEEDS[k]["boot"], S.SEEDS[k]["perm"])
        assert abs(got["beta"] - a[k]["beta"]) < 1e-9, (k, got["beta"], a[k]["beta"])
        ci[k] = a[k]["ci_95"]
    est = P.compute_stratified_estimates(P.extract_transitions(P.parse_rows(data), CTX.nums)[0])[0]
    for k in STUDY_TARGETS["T-4560"]:
        assert abs(est[k] - b["estimates"][k]) < 1e-9, k
        ci[k] = b["bootstrap"]["ci95"][k]
    got = M.evaluate_pairs(M.build_pairs(M.load_s19a_rows(data), CTX.ids), run_inference=False)
    assert abs(got["E3b_adj"] - c["E3b_adj"]) < 1e-9
    ci["E3b"] = c["CI95_E3b"]
    return ci


def make_worlds(data, work):
    for kind in KINDS:
        if not all((work / "nulls" / f"{kind}{s:02d}" / "retag.csv").is_file() for s in range(1, PER_KIND + 1)):
            subprocess.run([
                sys.executable, "-I", str(ROOT / "tools" / "no_answer.py"), str(work / "nulls"),
                str(data / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"),
                str(data / "S01" / "sperm-whale-dialogues.csv"), str(data / "S01" / "DominicaCodas.csv"),
                "--world", kind, "--tables", str(PER_KIND), "--first", "1"], check=True)


def main():
    global CTX
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True, help="scratch directory outside the repository")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--json-out", type=Path, default=HERE / "results.json")
    args = ap.parse_args()
    for path, sha in (
        (args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv", P.EXPECTED_SHA["S19A"]),
        (args.data_dir / "S01" / "sperm-whale-dialogues.csv", P.EXPECTED_SHA["dialogues"]),
        (args.data_dir / "S01" / "DominicaCodas.csv", P.EXPECTED_SHA["DominicaCodas"]),
    ):
        if P.sha256_file(path) != sha:
            sys.exit(f"SHA-256 mismatch: {path.name}")
    args.work.mkdir(parents=True, exist_ok=True)
    make_worlds(args.data_dir, args.work)
    CTX = Ctx(args.data_dir, args.work)
    intervals = published_agrees(CTX.s19a)
    results = {"worlds_per_size": len(WORLDS), "input_sha256": P.EXPECTED_SHA, "studies": {}}
    with ProcessPoolExecutor(args.workers, mp_context=get_context("fork")) as pool:
        # the faster T-4553 route against the scorer's own evaluate_pairs
        jobs = [(k, s, size) for k in KINDS for s in (1, 2, 3) for size in (0.0, L(1.35), L(2.0), -L(1.35), -L(2.0))]
        checked = list(pool.map(equivalence, jobs))
        assert all(c[0] for c in checked), "faster T-4553 route disagrees"
        results["equivalence_4553"] = {
            "worlds": len(checked), "found": sum(c[1] for c in checked), "disagreements": 0}
        print("equivalence", results["equivalence_4553"], flush=True)
        for study, targets in STUDY_TARGETS.items():
            jobs = [(study, k, s, {t: signed(t) for t in targets}) for k, s in WORLDS]
            per_world = []
            for i, res in enumerate(pool.map(run_world, jobs), 1):
                per_world.append(res)
                if i % 20 == 0:
                    print(study, i, flush=True)
            block = {"targets": {}, "false_alarm_worlds_any": sum(
                any(w[t, 0.0][0] for t in targets) for w in per_world)}
            for t in targets:
                d = summarise(t, per_world)
                d["published_ci95"] = intervals[t]
                for name, sg in (("positive", 1), ("negative", -1)):
                    v = d["directions"][name]
                    v["verdict"] = word(t, d["false_alarms"], v["size80"], len(WORLDS))
                    shift = v["shift_mean_at_80"]
                    v["published_interval_excludes"] = None if shift is None else bool(
                        shift > intervals[t][1] if shift > 0 else shift < intervals[t][0])
                d["false_alarms_by_kind"] = {
                    k: sum(w[t, 0.0][0] for (kk, _), w in zip(WORLDS, per_world) if kk == k) for k in KINDS}
                block["targets"][t] = d
            results["studies"][study] = block
    text = json.dumps(results, indent=1) + "\n"
    text = re.sub(r"\[[-0-9.e+,\s]+\]", lambda m: " ".join(m.group().split()), text)  # number lists on one line
    args.json_out.write_text(text, encoding="utf-8")
    for study, block in results["studies"].items():
        print(study, "false-alarm worlds (any estimate):", block["false_alarm_worlds_any"])
        for t, d in block["targets"].items():
            for name, v in d["directions"].items():
                print(f"  {t} {name}: FA={d['false_alarms']} size50={v['size50']} size80={v['size80']} "
                      f"[{v['verdict']}] ci_excludes={v['published_interval_excludes']}")


def equivalence(job):
    kind, seed, size = job
    path = CTX.work / "nulls" / f"{kind}{seed:02d}" / "retag.csv"
    tmp = CTX.work / f"eq-{kind}{seed}-{size:.4f}.csv"
    head, rows = read_table(path)
    parsed = M.load_s19a_rows(path)
    write_table(tmp, head, plant_4553(rows, parsed, M.build_pairs(parsed, CTX.ids), size))
    pairs = M.build_pairs(M.load_s19a_rows(tmp), CTX.ids)
    tmp.unlink()
    fast, full = score_4553(pairs), full_4553(pairs)
    return fast[0] == full[0] and abs(fast[1] - full[1]) < 1e-12, fast[0]


if __name__ == "__main__":
    main()

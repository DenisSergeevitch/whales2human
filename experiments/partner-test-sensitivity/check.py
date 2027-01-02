#!/usr/bin/env python3
"""Second route, written from plan.md. Does not import sensitivity.py or any score.py.

Planting and the decisions are written again here. The statistics come from the three studies' own check.py,
which were written apart from their scorers. Four worlds are planted and scored at every size; all summary
numbers are recomputed from the stored per-world results of all 200.
  python3 -I experiments/partner-test-sensitivity/check.py --data-dir "$D" --work "$W"
"""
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
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAIRS = ROOT / "tools" / "coda-pairs.csv"
PICK = (("turned", 1), ("turned", 58), ("family", 23), ("family", 91))
NAMES = {"T-4571": "partner-bout-termination", "T-4560": "post-overlap-perturbation", "T-4553": "match-response-latency"}


def load(study):
    spec = importlib.util.spec_from_file_location("check_" + study[2:], ROOT / "experiments" / NAMES[study] / "check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C1, C2, C3 = load("T-4571"), load("T-4560"), load("T-4553")
PUB = {s: json.loads((ROOT / "experiments" / f / "results.json").read_text(encoding="utf-8")) for s, f in NAMES.items()}
FAILS, COUNT = [], 0


def same(label, a, b, tol=0.0):
    global COUNT
    COUNT += 1
    if not (a == b or (isinstance(a, float) and isinstance(b, float) and abs(a - b) <= tol)):
        FAILS.append(f"{label}: check {a!r} vs results {b!r}")


def table(path):
    with path.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def save(path, head, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, head)
        w.writeheader()
        w.writerows(rows)


# ---------------- T-4571

def groups_4571(target, events):
    if target == "type_match":
        return [None if e["guy_f"] is None or e["guy_p"] is None else e["guy_f"] == e["guy_p"] for e in events]
    by = defaultdict(list)
    for e in events:
        by[e["stratum"]].append(e["ln_dur_p"])
    return [e["ln_dur_p"] > statistics.median(by[e["stratum"]]) for e in events]


def plant_4571(path, rows, target, size, key, second):
    if size == 0:
        return rows
    kept = C1.read_and_clean(path)[0]
    events = []
    for tag in sorted({r["tag"] for r in kept}):
        own = sorted((r for r in kept if r["tag"] == tag and r["foc"] == 1), key=lambda r: (r["t0"], r["idx"]))
        other = sorted((r for r in kept if r["tag"] == tag and r["foc"] == 0), key=lambda r: (r["t0"], r["idx"]))
        for i, f in enumerate(own):
            after = own[i + 1]["t0"] if i + 1 < len(own) else math.inf
            first = next((o for o in other if o["t0"] > f["t0"]), None)
            if first is None or first["t0"] - f["t0"] > 10 or first["t0"] >= after or f["key"] in second:
                continue
            end = i
            while end + 1 < len(own) and own[end + 1]["t0"] - own[end]["t0"] <= 30:
                end += 1
            events.append({"tag": tag, "t": f["t0"], "end": own[end]["t0"], "stop": after - f["t0"] > 30,
                           "stratum": (f["date"], tag), "ln_dur_p": math.log(first["dur"]),
                           "guy_f": f["guy"], "guy_p": first["guy"]})
    member = [g is not None and g == (size > 0) for g in groups_4571(target, events)]
    inside = [e["stop"] for e, m in zip(events, member) if m]
    chance = abs(size) / (1 - sum(inside) / len(inside))
    rng, dead = random.Random(key), set()
    for e, m in zip(events, member):
        u = rng.random()
        if not m or e["stop"] or u >= chance:
            continue
        if any(tag == e["tag"] and a < e["t"] <= b for tag, a, b in dead):
            continue
        dead.add((e["tag"], e["t"], e["end"] + 0.15))
    return [r for r in rows if not (float(r["Focal"] or -1) == 1 and any(
        r["Tag"].strip() == tag and a < float(r["TsTo"]) <= b for tag, a, b in dead))]


def score_4571(path, target, second):
    cfg = PUB["T-4571"]["config"]
    events = C1.extract_events(C1.read_and_clean(path)[0], second, 30.0)[0]
    res = C1.run_fe_ols_full(C1.build_pred_recs(events, target), cfg["seeds"][target]["boot"],
                             cfg["seeds"][target]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
    flags = groups_4571(target, events)
    share = [statistics.fmean(e["stop"] for e, g in zip(events, flags) if g is w) for w in (True, False)]
    return res["passed_real_gate"], res["beta"], share[0] - share[1]


# ---------------- T-4560

def plant_4560(rows, target, size, key, second):
    if size == 0:
        return rows
    seen, by_tag = set(), defaultdict(list)
    for i, r in enumerate(rows):
        by_tag[r["Tag"]].append((float(r["TsTo"]), i))
    for tag in by_tag:
        kept = []
        for t, i in sorted(by_tag[tag]):
            r = rows[i]
            if any(t - s < 0.05 and all(r[c] == rows[j][c] for c in ("Whale", "nClicks"))
                   and r["Focal"].strip() == rows[j]["Focal"].strip()
                   and abs(float(r["Duration"]) - float(rows[j]["Duration"])) < 0.05 for s, j in kept):
                seen.add(i)
            else:
                kept.append((t, i))
    nonfocal, bouts = defaultdict(list), defaultdict(list)
    for i, r in enumerate(rows):
        if i in seen:
            continue
        t, d = float(r["TsTo"]), float(r["Duration"])
        if r["Focal"].strip() != "1.0":
            nonfocal[r["Tag"]].append((t, t + d))
        elif d > 0:
            bouts[(C2.canonical_date(r["Date"]), r["Tag"], r["Bout"], r["Whale"])].append((t, i))
    trans = []
    for k in sorted(bouts):
        seq = sorted(bouts[k])
        for (t, i), (t2, j) in zip(seq, seq[1:]):
            a, b = rows[i], rows[j]
            end = t + float(a["Duration"])
            kind, after = a["guy_coda_type"].strip(), b["guy_coda_type"].strip()
            if 0 < t2 - end <= 10 and kind and after and a["codaNUM2018"] not in second:
                trans.append((j, kind, k[1], any(x < end and y > t for x, y in nonfocal[k[1]]), kind != after))
    side = size > 0
    chance = 0.0
    if target == "P3_Delta_switch":
        inside = [x[4] for x in trans if x[3] == side]
        chance = abs(size) / (1 - sum(inside) / len(inside))
    rng, new = random.Random(key), [dict(r) for r in rows]
    for j, kind, tag, over, switched in trans:
        u, v = rng.random(), rng.random()
        factor = None
        if target == "P1_Delta_tempo" and over:
            factor = math.exp(size)
        elif target == "P2_Delta_abs_tempo" and over == side:
            factor = math.exp(abs(size) * (1 if u < 0.5 else -1))
        elif target == "P3_Delta_switch" and over == side and not switched and u < chance:
            pool = [r["guy_coda_type"].strip() for r in rows if r["Tag"] == tag and r["Focal"].strip() == "1.0"
                    and r["guy_coda_type"].strip() not in ("", kind)]
            if pool:
                new[j]["guy_coda_type"] = pool[int(v * len(pool))]
        if factor is not None:
            new[j]["Duration"] = repr(float(new[j]["Duration"]) * factor)
    return new


def score_4560(path, second):
    tr = C2.load_transitions(path, second, "guy_coda_type", 10.0)[0]
    est, info = C2.stratified_contrast(tr)
    ci = C2.fast_date_bootstrap(tr, 2000, 20261228)["ci95"]
    p = C2.perm_test(tr, est, 2000, 20261229)
    left = [C2.stratified_contrast([t for t in tr if t[0] != d])[0] for d in info["informative_dates"]]
    cal = PUB["T-4560"]["null_calibration"]
    out = {}
    for k in C2.ESTIMANDS:
        x = est[k]
        gate = all(cal[w]["summary"][k]["false_alarms"] <= 2 for w in ("turned", "family"))
        rank = all(sum(abs(w["estimates"][k]) >= abs(x) for w in cal[f]["worlds"]) <= 1 for f in ("turned", "family"))
        held = x != 0 and all(e[k] * x > 0 for e in left)
        out[k] = (bool(gate and rank and held and p[k] < 0.05 / 3 and (ci[k][0] > 0 or ci[k][1] < 0)), x)
    return out


# ---------------- T-4553

def plant_4553(rows, size, second):
    if size == 0:
        return rows
    new = [dict(r) for r in rows]
    tags = defaultdict(list)
    for i, r in enumerate(rows):
        tags[r["Tag"].strip()].append((float(r["TsTo"]), int(float(r["codaNUM2018"])), i))
    for seq in tags.values():
        seq.sort()
        moved = 0.0
        for n, (t, cid, i) in enumerate(seq):
            if n and cid not in second:
                a, b = rows[seq[n - 1][2]], rows[i]
                gap = t - (seq[n - 1][0] + float(a["Duration"]))
                ra, rb = a["REC"].strip(), b["REC"].strip()
                if (0 < gap <= 10 and {a["Focal"].strip(), b["Focal"].strip()} == {"0.0", "1.0"}
                        and a["Whale"].strip() != b["Whale"].strip() and (not ra or not rb or ra == rb)
                        and a["guy_coda_type"].strip() == b["guy_coda_type"].strip()):
                    moved += gap * (math.exp(size) - 1)
            if moved:
                new[i]["TsTo"] = repr(t + moved)
    return new


def score_4553(path, second):
    cfg = PUB["T-4553"]["config"]
    r = C3.verify_world(C3.extract_pairs(C3.parse_retag_csv(path), second), cfg)
    b = r["E3b_adj"]
    sg = 1 if b > 0 else -1
    cal = PUB["T-4553"]["null_calibration"]
    ok = (all(cal[w]["false_alarms"] <= 2 for w in ("turned", "family"))
          and abs(b) > 0.05
          and (r["CI95_E3b"][0] > 0 if sg > 0 else r["CI95_E3b"][1] < 0)
          and r["p_perm_E3b"] <= 0.05 and r["LODO_E3b_same_sign"]
          and r["E3a_date_typeB"] * sg > 0 and r["E4_pace_adj"] * sg > 0
          and sum((b - w["E3b_adj"]) * sg > 0 for w in cal["family"]["worlds"]) >= 19
          and sum((b - w["E3b_adj"]) * sg > 0 for w in cal["turned"]["worlds"]) >= 18)
    return bool(ok), b


# ---------------- summaries

RM = {"type_match": (0.035, 0.07), "ln_dur_partner": (0.035, 0.07),
      "P1_Delta_tempo": (math.log(1.05), math.log(1.2)), "P2_Delta_abs_tempo": (math.log(1.1), math.log(1.2)),
      "P3_Delta_switch": (0.05, 0.15), "E3b": (math.log(1.2), math.log(1.4))}


def recompute(study, target, d):
    zero = d["directions"]["positive"]["cells"][0]
    z = zero["estimates"]
    alarms = zero["found"].count("1")
    same(f"{target} false alarms", alarms, d["false_alarms"])
    for name, sg in (("positive", 1), ("negative", -1)):
        v = d["directions"][name]
        xs, ys, shifts = [], [], []
        for c in v["cells"]:
            bits, est = c["found"], c["estimates"]
            same(f"{target} {name} {c['size']} worlds", len(bits), 200)
            same(f"{target} {name} {c['size']} found", bits.count("1"), c["n_found"])
            same(f"{target} {name} {c['size']} wrong sign",
                 sum(b == "1" and e * sg < 0 for b, e in zip(bits, est)) if c["size"] else 0, c["n_found_wrong_sign"])
            shift = statistics.fmean(a - b for a, b in zip(est, z))
            same(f"{target} {name} {c['size']} shift", shift, c["shift_mean"], 2e-6)
            natural = statistics.fmean(a - b for a, b in zip(c.get("naturals", est), zero.get("naturals", z)))
            same(f"{target} {name} {c['size']} natural shift", natural, c["natural_shift_mean"], 2e-6)
            xs.append(abs(c["size"]))
            ys.append(bits.count("1") / 200)
            shifts.append(shift)
        for level, tag in ((0.5, "50"), (0.8, "80")):
            hit = next((i for i in range(1, len(ys)) if ys[i] >= level), None)
            if hit is None:
                same(f"{target} {name} size{tag}", None, v["size" + tag])
                continue
            frac = 1.0 if ys[hit - 1] >= level else (level - ys[hit - 1]) / (ys[hit] - ys[hit - 1])
            x = xs[hit - 1] + frac * (xs[hit] - xs[hit - 1])
            same(f"{target} {name} size{tag}", sg * x, v["size" + tag], 1e-9)
            if tag == "80":
                s = shifts[hit - 1] + frac * (shifts[hit] - shifts[hit - 1])
                lo, hi = d["published_ci95"]
                same(f"{target} {name} interval excludes", s > hi if s > 0 else s < lo, v["published_interval_excludes"])
        r, m = RM[target]
        size = v["size80"]
        word = ("false alarms too frequent" if alarms > 20 else
                "could have seen a change of X or more" if size is not None and abs(size) <= r + 1e-12 else
                "could see only a large change, X or more" if size is not None and abs(size) <= m + 1e-12 else
                "could see nothing of plausible size")
        same(f"{target} {name} verdict", word, v["verdict"])


LABELS = {"type_match": ("T-4571 same type", "more after same", "more after other"),
          "ln_dur_partner": ("T-4571 partner duration", "more after longer", "more after shorter"),
          "P1_Delta_tempo": ("T-4560 P1", "longer", "shorter"), "P2_Delta_abs_tempo": ("T-4560 P2", "more change", "less change"),
          "P3_Delta_switch": ("T-4560 P3", "more", "fewer"), "E3b": ("T-4553 gap", "longer", "shorter")}


def interval_rows(res):
    """Post hoc table of the result page: mean estimate shift at R and M against the published 95% interval."""
    rows = []
    for block in res["studies"].values():
        for target, d in block["targets"].items():
            lo, hi = d["published_ci95"]
            for n, name in enumerate(("positive", "negative")):
                cells = d["directions"][name]["cells"]
                pts = [(abs(c["size"]), statistics.fmean(c["estimates"]) - statistics.fmean(cells[0]["estimates"]),
                        c["found"].count("1")) for c in cells]
                out = []
                for size in RM[target]:
                    i = next(i for i in range(1, len(pts)) if size <= pts[i][0] + 1e-12)
                    (x0, y0, n0), (x1, y1, n1) = pts[i - 1], pts[i]
                    shift = y0 + (y1 - y0) * (size - x0) / (x1 - x0)
                    found = str(n1) if abs(size - x1) < 1e-9 else f"{n0} at {math.exp(x0):.2f}"
                    word = "excluded" if (shift > hi if shift > 0 else shift < lo) else "allowed"
                    out.append(f"{shift:+.3f} {word}, {found}")
                rows.append(f"| {LABELS[target][0]} | {LABELS[target][n + 1]} | {lo:+.3f} to {hi:+.3f} | {out[0]} | {out[1]} |")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=HERE / "results.json")
    args = ap.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))
    s19a = args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    s01 = [args.data_dir / "S01" / n for n in ("sperm-whale-dialogues.csv", "DominicaCodas.csv")]
    for path, key in zip([s19a] + s01, ("S19A", "dialogues", "DominicaCodas")):
        same(f"sha256 {key}", C2.file_sha(path), res["input_sha256"][key])
    second1 = C1.read_and_clean(s19a, C1.read_second_lines(PAIRS))[2]
    second2 = C2.read_second_copy_ids(s19a, PAIRS)[1]
    drop = C3.read_drop_lines(PAIRS)
    second3 = {r["cid"] for r in C3.parse_retag_csv(s19a) if r["line"] in drop}

    for study in NAMES:
        targets = res["studies"][study]["targets"]
        for t, d in targets.items():
            recompute(study, t, d)
        zeros = [d["directions"]["positive"]["cells"][0]["found"] for d in targets.values()]
        same(f"{study} any false alarm", sum("1" in w for w in zip(*zeros)),
             res["studies"][study]["false_alarm_worlds_any"])

    page = (HERE / "README.md").read_text(encoding="utf-8")
    for row in interval_rows(res):
        print(row)
        same("interval row on the page", row if row in page.splitlines() else None, row)

    args.work.mkdir(parents=True, exist_ok=True)
    tmp = args.work / "check-planted.csv"
    for kind, seed in PICK:
        path = args.work / "check-nulls" / f"{kind}{seed:02d}" / "retag.csv"
        if not path.is_file():
            subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "no_answer.py"), str(args.work / "check-nulls"),
                            str(s19a), str(s01[0]), str(s01[1]), "--world", kind, "--tables", "1", "--first", str(seed)],
                           check=True)
        at = (0 if kind == "turned" else 100) + seed - 1
        head, rows = table(path)
        for study in NAMES:
            zero = None
            for target, d in res["studies"][study]["targets"].items():
                for name in ("positive", "negative"):
                    for c in d["directions"][name]["cells"]:
                        size, key = c["size"], f"{study}|{target}|{kind}|{seed}"
                        if size == 0 and name == "negative":
                            continue
                        # the stored size keeps all digits, so it is the planted size itself
                        if study == "T-4571":
                            save(tmp, head, plant_4571(path, rows, target, size, key, second1))
                            found, est, natural = score_4571(tmp, target, second1)
                            same(f"{kind}{seed} {target} {size} natural", natural,
                                 c.get("naturals", c["estimates"])[at], 2e-6)
                        elif study == "T-4560":
                            if size != 0 or zero is None:
                                save(tmp, head, plant_4560(rows, target, size, key, second2))
                                out = score_4560(tmp, second2)
                            else:
                                out = zero
                            zero = out if size == 0 else zero
                            found, est = out[target]
                        else:
                            save(tmp, head, plant_4553(rows, size, second3))
                            found, est = score_4553(tmp, second3)
                        same(f"{kind}{seed} {target} {size} found", "1" if found else "0", c["found"][at])
                        same(f"{kind}{seed} {target} {size} estimate", float(est), c["estimates"][at], 2e-6)
            print("checked", kind, seed, study, flush=True)
    tmp.unlink(missing_ok=True)

    for line in FAILS[:20]:
        print("DIFF", line)
    print(f"{COUNT} comparisons, {len(FAILS)} differ")
    print("CHECK PASS" if not FAILS else "CHECK FAIL")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()

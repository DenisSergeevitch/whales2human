"""Score the frozen companion-coda depth-gap plan on three camera-clocked pairs.

Plan: experiments/companion-depth-other-pairs/plan.md
Usage: python3 -I experiments/companion-depth-other-pairs/score.py RETAG_CSV S06_DIR
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED = 20261227
N_SHIFT = 999
PAIRS = (
    ("2014-04-16", "sw14_106a", "sw14_106b", 12898.0, 2.0),
    ("2014-04-24", "sw14_114a", "sw14_114b", 4286.0, 2.0),
    ("2015-04-10", "sw15_100a", "sw15_100b", 2751.0, 5.0),
)
S19A_TAG = {
    "sw14_106a": "sw106a", "sw14_106b": "sw106b",
    "sw14_114a": "sw114a", "sw14_114b": "sw114b",
    "sw15_100a": "sw100a", "sw15_100b": "sw100b",
}
WEAR = {
    "sw14_106a": (9925.0, 30598.0), "sw14_106b": (0.0, 32117.0),
    "sw14_114a": (3050.0, 27988.0), "sw14_114b": (0.0, 23339.0),
    "sw15_100a": (0.0, 20510.0), "sw15_100b": (0.0, 33917.0),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_inputs(csv_path, s06_dir):
    digest = sha256(csv_path)
    assert digest == S19A_SHA, digest
    listed = {}
    for line in (ROOT / "experiments" / "inputs.sha256").read_text().splitlines():
        parts = line.split()
        if len(parts) == 2:
            listed[parts[1]] = parts[0]
    for tag in WEAR:
        path = Path(s06_dir) / f"{tag}prh10.mat"
        got = sha256(path)
        want = listed[f"S06/{tag}prh10.mat"]
        assert got == want, (tag, got, want)


def listed_coda(row):
    try:
        n = int(float(row["nClicks"]))
    except (TypeError, ValueError):
        return None
    if n < 2:
        return None
    ici = []
    for k in range(1, n):
        raw = row.get(f"ICI{k}", "")
        if raw in ("", None):
            return None
        v = float(raw)
        if not (v > 0):
            return None
        ici.append(v)
    start = float(row["TsTo"])
    dur_raw = row.get("Duration", "")
    try:
        dur = float(dur_raw)
    except (TypeError, ValueError):
        dur = float("nan")
    end = start + dur if math.isfinite(dur) and dur > 0 else start + sum(ici)
    focal = str(row.get("Focal", "")).strip() in ("1.0", "1")
    return {"start": start, "end": end, "n": n, "ici": ici, "focal": focal}


def load_codas(csv_path):
    rows = {tag: [] for tag in WEAR}
    inv = {v: k for k, v in S19A_TAG.items()}
    with open(csv_path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            tag = inv.get(row["Tag"])
            if tag is None:
                continue
            coda = listed_coda(row)
            if coda is not None:
                rows[tag].append(coda)
    for tag in rows:
        rows[tag].sort(key=lambda c: c["start"])
    return rows


def load_depth(s06_dir):
    out = {}
    for tag in WEAR:
        m = s06.loadmat(str(Path(s06_dir) / f"{tag}prh10.mat"), variable_names=["p", "fs"])
        p = np.asarray(m["p"], float).ravel()
        fs = float(np.ravel(m["fs"])[0])
        out[tag] = {"p": p, "fs": fs, "last": (len(p) - 1) / fs}
    return out


def depth_at(rec, t):
    i = int(round(t * rec["fs"]))
    if i < 0 or i >= len(rec["p"]):
        return float("nan")
    return float(rec["p"][i])


def on_wear(tag, t):
    on, off = WEAR[tag]
    return on <= t < off


def covers(rec, t0, t1):
    return t0 >= 0 and t1 <= rec["last"]


def finite_seconds(rec, t):
    lo = math.ceil(t - 30 - 1e-12)
    hi = math.floor(t + 60 + 1e-12)
    for k in range(lo, hi + 1):
        if not math.isfinite(depth_at(rec, k)):
            return False
    return True


def same_call(a, b):
    return a["n"] == b["n"] and len(a["ici"]) == len(b["ici"]) and max(
        abs(x - y) for x, y in zip(a["ici"], b["ici"])
    ) <= 0.002


def double_credit(coda, mapped_start, listener_focal):
    for other in listener_focal:
        if same_call(coda, other) and abs(other["start"] - mapped_start) <= 2.0:
            return True
    return False


def map_time(t, caller_is_a, offset):
    return t - offset if caller_is_a else t + offset


def unmap_time(t_l, caller_is_a, offset):
    return t_l + offset if caller_is_a else t_l - offset


def overlap_listener(caller, listener, caller_is_a, offset, depth):
    rec_c, rec_l = depth[caller], depth[listener]
    on_c, off_c = WEAR[caller]
    on_l, off_l = WEAR[listener]
    start = max(on_l, 0.0, map_time(on_c, caller_is_a, offset), map_time(0.0, caller_is_a, offset))
    end = min(off_l, rec_l["last"], map_time(off_c, caller_is_a, offset), map_time(rec_c["last"], caller_is_a, offset))
    return start, end


def grid_seconds(start, end):
    first = math.ceil((start + 90.0) / 10.0) * 10
    last = end - 60.0
    t = first
    out = []
    while t <= last + 1e-9:
        out.append(float(t))
        t += 10.0
    return out


def towards(d_c, d_l, d_later):
    return math.copysign(1.0, d_c - d_l) * (d_later - d_l)


def moment_ok(caller, listener, t_c, t_l, depth):
    rec_c, rec_l = depth[caller], depth[listener]
    if not on_wear(caller, t_c) or not on_wear(listener, t_l):
        return False
    if not covers(rec_c, t_c - 90.0, t_c + 60.0) or not covers(rec_l, t_l - 90.0, t_l + 60.0):
        return False
    if not finite_seconds(rec_c, t_c) or not finite_seconds(rec_l, t_l):
        return False
    d_c, d_l = depth_at(rec_c, t_c), depth_at(rec_l, t_l)
    if not (math.isfinite(d_c) and math.isfinite(d_l)):
        return False
    if d_c < 5.0 or d_l < 5.0:
        return False
    if abs(d_c - d_l) < 10.0:
        return False
    return True


def quiet(starts, t):
    return not any(t - 60.0 <= s <= t + 60.0 for s in starts)


def cue_features(caller, listener, t_c, t_l, depth):
    rec_c, rec_l = depth[caller], depth[listener]
    d_c = depth_at(rec_c, t_c)
    d_l = depth_at(rec_l, t_l)
    d_l60 = depth_at(rec_l, t_l + 60.0)
    d_lm60 = depth_at(rec_l, t_l - 60.0)
    d_lm20 = depth_at(rec_l, t_l - 20.0)
    speed = (d_l - d_lm20) / 20.0
    return {
        "d_c": d_c, "d_l": d_l, "gap": abs(d_c - d_l), "speed": speed,
        "towards": towards(d_c, d_l, d_l60),
        "placebo": towards(d_c, d_lm60, d_l),
    }


def match_controls(cue, controls):
    kept = []
    for ctl in controls:
        if abs(ctl["t_l"] - cue["t_l"]) <= 40.0:
            continue
        if abs(ctl["d_l"] - cue["d_l"]) > 20.0:
            continue
        if abs(ctl["gap"] - cue["gap"]) > 20.0:
            continue
        if abs(ctl["speed"] - cue["speed"]) > 0.10:
            continue
        kept.append(ctl)
    return kept


def score_direction(date, caller, listener, caller_is_a, offset, codas, depth, caller_focal):
    listener_focal = [c for c in codas[listener] if c["focal"]]
    listener_starts = [c["start"] for c in listener_focal]
    caller_starts = [c["start"] for c in caller_focal]
    counts = {k: 0 for k in (
        "focal", "double", "mapped", "wear", "depth", "deep", "gap", "controls", "scored"
    )}
    gap_pass = []
    scored = []
    rec_l = depth[listener]
    for coda in caller_focal:
        counts["focal"] += 1
        mapped_start = map_time(coda["start"], caller_is_a, offset)
        if double_credit(coda, mapped_start, listener_focal):
            counts["double"] += 1
            continue
        mapped_end = map_time(coda["end"], caller_is_a, offset)
        if not (0 <= mapped_start <= rec_l["last"] and 0 <= mapped_end <= rec_l["last"]):
            continue
        counts["mapped"] += 1
        t_c, t_l = coda["end"], mapped_end
        rec_c = depth[caller]
        if not on_wear(caller, t_c) or not on_wear(listener, t_l):
            continue
        if not covers(rec_c, t_c - 90.0, t_c + 60.0) or not covers(rec_l, t_l - 90.0, t_l + 60.0):
            continue
        counts["wear"] += 1
        if not finite_seconds(rec_c, t_c) or not finite_seconds(rec_l, t_l):
            continue
        counts["depth"] += 1
        d_c, d_l = depth_at(rec_c, t_c), depth_at(rec_l, t_l)
        if not (math.isfinite(d_c) and math.isfinite(d_l) and d_c >= 5.0 and d_l >= 5.0):
            continue
        counts["deep"] += 1
        if abs(d_c - d_l) < 10.0:
            continue
        counts["gap"] += 1
        gap_pass.append((date, caller, listener, coda["start"], abs(d_c - d_l)))
        feat = cue_features(caller, listener, t_c, t_l, depth)
        feat.update(date=date, caller=caller, listener=listener, t_c=t_c, t_l=t_l, start=coda["start"])
        scored.append(feat)

    ov_start, ov_end = overlap_listener(caller, listener, caller_is_a, offset, depth)
    controls = []
    for t_l in grid_seconds(ov_start, ov_end):
        t_c = unmap_time(t_l, caller_is_a, offset)
        if not moment_ok(caller, listener, t_c, t_l, depth):
            continue
        if not quiet(caller_starts, t_c) or not quiet(listener_starts, t_l):
            continue
        feat = cue_features(caller, listener, t_c, t_l, depth)
        feat["t_l"] = t_l
        controls.append(feat)

    kept = []
    n_control_fail = 0
    for cue in scored:
        matched = match_controls(cue, controls)
        if len(matched) < 8:
            n_control_fail += 1
            continue
        mean_ctl = sum(c["towards"] for c in matched) / len(matched)
        cue["n_controls"] = len(matched)
        cue["excess"] = cue["towards"] - mean_ctl
        kept.append(cue)
    counts["controls"] = len(kept)
    counts["scored"] = len(kept)
    return counts, gap_pass, kept, n_control_fail, (ov_start, ov_end)


def shift_focal(focal, ov_c0, ov_c1, rng):
    length = ov_c1 - ov_c0
    if length <= 0:
        return [dict(c) for c in focal]
    shift = float(rng.uniform(0.0, length))
    out = []
    for coda in focal:
        c = dict(coda)
        if ov_c0 <= coda["start"] <= ov_c1:
            start = ov_c0 + ((coda["start"] - ov_c0 + shift) % length)
            dur = coda["end"] - coda["start"]
            c["start"] = start
            c["end"] = start + dur
        out.append(c)
    out.sort(key=lambda c: c["start"])
    return out


def date_means(cues, key):
    by = {}
    for cue in cues:
        by.setdefault(cue["date"], []).append(cue[key])
    return {d: sum(v) / len(v) for d, v in by.items()}


def primary(cues):
    means = date_means(cues, "excess")
    if not means:
        return float("nan"), means
    return sum(means.values()) / len(means), means


def verdict(cues, stat, p, placebo_means):
    n = len(cues)
    dates = {c["date"] for c in cues}
    n20 = sum(1 for c in cues if c["gap"] >= 20.0)
    if n < 20 or len(dates) < 3 or n20 < 10:
        return "inconclusive"
    by_date = {}
    for cue in cues:
        by_date.setdefault(cue["date"], []).append(cue)
    dominant = max(by_date, key=lambda d: len(by_date[d]))
    leave = [c for c in cues if c["date"] != dominant]
    leave_stat, _ = primary(leave)
    lodo = []
    for drop in dates:
        rest = [c for c in cues if c["date"] != drop]
        s, _ = primary(rest)
        lodo.append(s)
    placebo = sum(placebo_means.values()) / len(placebo_means) if placebo_means else float("nan")
    all_pos = all(date_means(cues, "excess")[d] > 0 for d in dates)
    if (
        stat > 0 and p <= 0.05 and len(dates) == 3 and all_pos
        and leave_stat > 0 and placebo < stat
    ):
        return "exploratory support"
    if stat <= 0 or (lodo and max(lodo) < 5.0):
        return "failed"
    return "inconclusive"


def run(csv_path, s06_dir, offset_delta=None):
    check_inputs(csv_path, s06_dir)
    codas = load_codas(csv_path)
    depth = load_depth(s06_dir)
    totals = {k: 0 for k in (
        "focal", "double", "mapped", "wear", "depth", "deep", "gap", "controls", "scored"
    )}
    all_gap = []
    all_scored = []
    control_fail = 0
    directions = []
    for date, a, b, offset, bound in PAIRS:
        for caller, listener, caller_is_a in ((a, b, True), (b, a, False)):
            off = offset + (0.0 if offset_delta is None else offset_delta[date])
            counts, gap_pass, scored, n_fail, overlap = score_direction(
                date, caller, listener, caller_is_a, off, codas, depth,
                [c for c in codas[caller] if c["focal"]],
            )
            for k in totals:
                totals[k] += counts[k]
            all_gap.extend(gap_pass)
            all_scored.extend(scored)
            control_fail += n_fail
            directions.append((date, caller, listener, caller_is_a, off, overlap))
    return totals, all_gap, all_scored, control_fail, directions, codas, depth


def print_report(label, totals, gap_pass, scored, control_fail, stat, means, p, verd, extra=""):
    print(label)
    print(
        "eligibility",
        "focal", totals["focal"],
        "double_drop", totals["double"],
        "mapped", totals["mapped"],
        "wear", totals["wear"],
        "depth", totals["depth"],
        "deep", totals["deep"],
        "gap", totals["gap"],
        "scored", totals["scored"],
    )
    print("gap_pass", len(gap_pass), "control_fail", control_fail)
    if gap_pass:
        gaps = [g[-1] for g in gap_pass]
        print("gap_pass_min", min(gaps), "gap_pass_max", max(gaps))
    print("dates_with_cues", sorted({c["date"] for c in scored}))
    print("date_means", {d: round(v, 6) for d, v in means.items()})
    print("primary", stat)
    print("shift_p", p)
    print("VERDICT", verd)
    if extra:
        print(extra)


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: score.py RETAG_CSV S06_DIR")
    csv_path, s06_dir = sys.argv[1], sys.argv[2]
    totals, gap_pass, scored, control_fail, directions, codas, depth = run(csv_path, s06_dir)
    stat, means = primary(scored)
    placebo_means = date_means(scored, "placebo") if scored else {}
    p = float("nan")
    if scored:
        rng = np.random.default_rng(SEED)
        beats = 0
        for _ in range(N_SHIFT):
            shifted = []
            for date, caller, listener, caller_is_a, offset, overlap in directions:
                ov_l0, ov_l1 = overlap
                ov_c0 = unmap_time(ov_l0, caller_is_a, offset)
                ov_c1 = unmap_time(ov_l1, caller_is_a, offset)
                if ov_c1 < ov_c0:
                    ov_c0, ov_c1 = ov_c1, ov_c0
                focal = shift_focal([c for c in codas[caller] if c["focal"]], ov_c0, ov_c1, rng)
                _counts, _gap, kept, _fail, _ov = score_direction(
                    date, caller, listener, caller_is_a, offset, codas, depth, focal,
                )
                shifted.extend(kept)
            s, _ = primary(shifted)
            if math.isfinite(s) and math.isfinite(stat) and s >= stat:
                beats += 1
        p = (1 + beats) / 1000.0
    verd = verdict(scored, stat, p, placebo_means)
    print_report("primary", totals, gap_pass, scored, control_fail, stat, means, p, verd)
    if scored:
        print("placebo_date_means", {d: round(v, 6) for d, v in placebo_means.items()})
        print("n_gap20", sum(1 for c in scored if c["gap"] >= 20.0))

    changed = False
    for sign in (+1.0, -1.0):
        deltas = {date: sign * bound for date, _a, _b, _o, bound in PAIRS}
        t2, g2, s2, f2, *_ = run(csv_path, s06_dir, deltas)
        ids = {(c["date"], c["caller"], round(c["start"], 6)) for c in scored}
        ids2 = {(c["date"], c["caller"], round(c["start"], 6)) for c in s2}
        print("clock", sign, "gap", t2["gap"], "scored", t2["scored"], "same_set", ids == ids2)
        if ids != ids2:
            changed = True
    print("clock_set_changed", changed)


if __name__ == "__main__":
    main()

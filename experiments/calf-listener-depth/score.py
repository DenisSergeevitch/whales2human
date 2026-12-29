"""Calf listener after a companion Focal coda. Plan: plan.md.

    python3 -I experiments/calf-listener-depth/score.py S19A_CSV S06_DIR
"""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

S19A_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
S06_FILES = {
    "sw16_133a": ("sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw16_133b": ("sw16_133bprh13.mat", "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
}
S19A_TAG = {"sw133a": "sw16_133a", "sw133b": "sw16_133b"}
CALLER = "sw16_133a"
LISTENER = "sw16_133b"
DATE = "2016-05-12"
# t_listener = t_caller + ADD
ADD = -109.238
BOUND = 0.2
SEED = 20261227
N_SHIFT = 999


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_focal(value):
    return str(value).strip() in {"1", "1.0"}


def load_wear():
    path = ROOT / "experiments" / "behaviour-labels" / "deployments.csv"
    assert sha256(path) == DEPLOY_HASH, path
    wear = {}
    with path.open(newline="") as fh:
        for row in csv.DictReader(fh):
            wear[row["tag"]] = (float(row["on_whale_s"]), float(row["off_whale_s"]))
    return wear


def load_codas(path):
    assert sha256(path) == S19A_HASH, path
    rows = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            tag = S19A_TAG.get(row["Tag"])
            if tag is None:
                continue
            n = int(float(row["nClicks"]))
            n_ici = min(max(n - 1, 0), 40)
            ici = [float(row[f"ICI{k}"]) for k in range(1, n_ici + 1)]
            if n < 2 or not ici or min(ici) <= 0:
                continue
            start = float(row["TsTo"])
            try:
                dur = float(row.get("Duration", ""))
            except ValueError:
                dur = float("nan")
            end = start + dur if math.isfinite(dur) and dur > 0 else start + sum(ici)
            rows[tag].append({
                "start": start, "end": end, "dur": end - start,
                "n": n, "ici": ici, "focal": is_focal(row["Focal"]),
            })
    for tag in rows:
        rows[tag].sort(key=lambda c: c["start"])
    return rows


def load_depth(folder):
    out = {}
    for tag, (name, digest) in S06_FILES.items():
        path = Path(folder) / name
        assert sha256(path) == digest, path
        mat = s06.loadmat(str(path), variable_names=["p", "fs"])
        p = np.asarray(mat["p"], float).ravel()
        fs = float(np.ravel(mat["fs"])[0])
        out[tag] = {"p": p, "fs": fs, "last": (len(p) - 1) / fs}
    return out


def at(rec, t):
    i = int(round(t * rec["fs"]))
    if 0 <= i < len(rec["p"]):
        return float(rec["p"][i])
    return float("nan")


def same_call(a, b):
    return a["n"] == b["n"] and len(a["ici"]) == len(b["ici"]) and max(
        abs(x - y) for x, y in zip(a["ici"], b["ici"])
    ) <= 0.002


def double_credit(coda, add, other_rows):
    mapped = coda["start"] + add
    for row in other_rows:
        if same_call(coda, row) and abs(row["start"] - mapped) <= 2.0:
            return True
    return False


def finite_window(rec, t0, t1):
    k0 = math.ceil(t0 - 1e-12)
    k1 = math.floor(t1 + 1e-12)
    for k in range(k0, k1 + 1):
        if not math.isfinite(at(rec, float(k))):
            return False
    return True


def covers(rec, t0, t1):
    return t0 >= 0.0 and t1 <= rec["last"]


def worn(wear, tag, t):
    on, off = wear[tag]
    return on <= t < off


def overlap_caller(add, wear, depth):
    c, l = depth[CALLER], depth[LISTENER]
    on_c, off_c = wear[CALLER]
    on_l, off_l = wear[LISTENER]
    start_l = max(on_l, 0.0, on_c + add, add)
    end_l = min(off_l, l["last"], off_c + add, c["last"] + add)
    return start_l - add, end_l - add


def eligible_cue(coda, add, wear, depth, other_rows, counts, tally):
    if tally:
        counts["focal"] += 1
    if double_credit(coda, add, other_rows):
        if tally:
            counts["double"] += 1
        return None
    t_start = coda["start"] + add
    t_end = coda["end"] + add
    rec_l = depth[LISTENER]
    if not (0.0 <= t_start <= rec_l["last"] and 0.0 <= t_end <= rec_l["last"]):
        if tally:
            counts["unmapped"] += 1
        return None
    if tally:
        counts["mapped"] += 1
    t_c = coda["end"]
    t_l = t_end
    if not (worn(wear, CALLER, t_c) and worn(wear, LISTENER, t_l)):
        if tally:
            counts["wear"] += 1
        return None
    if not (covers(depth[CALLER], t_c - 90.0, t_c + 60.0) and covers(rec_l, t_l - 90.0, t_l + 60.0)):
        if tally:
            counts["cover"] += 1
        return None
    if tally:
        counts["worn"] += 1
    if not (finite_window(depth[CALLER], t_c - 30.0, t_c + 60.0) and finite_window(rec_l, t_l - 30.0, t_l + 60.0)):
        if tally:
            counts["depth"] += 1
        return None
    d_c = at(depth[CALLER], t_c)
    d_l = at(rec_l, t_l)
    if not (math.isfinite(d_c) and math.isfinite(d_l)):
        if tally:
            counts["depth"] += 1
        return None
    if d_c < 5.0 or d_l < 5.0:
        if tally:
            counts["shallow"] += 1
        return None
    if tally:
        counts["deep"] += 1
    gap = abs(d_c - d_l)
    if gap < 10.0:
        if tally:
            counts["gap"] += 1
        return None
    if tally:
        counts["gap_pass"] += 1
    d_l_after = at(rec_l, t_l + 60.0)
    d_l_before = at(rec_l, t_l - 60.0)
    if not (math.isfinite(d_l_after) and math.isfinite(d_l_before)):
        if tally:
            counts["follow"] += 1
        return None
    towards = math.copysign(1.0, d_c - d_l) * (d_l_after - d_l)
    placebo = math.copysign(1.0, d_c - d_l_before) * (d_l - d_l_before)
    return {
        "t_c": t_c, "t_l": t_l, "gap": gap,
        "towards": towards, "placebo": placebo, "excess": towards - placebo,
    }


def score_rows(codas, add, wear, depth, starts=None, tally=False):
    counts = defaultdict(int)
    scored = []
    rows = [c for c in codas.get(CALLER, []) if c["focal"]]
    other = codas.get(LISTENER, [])
    if starts is None:
        use = rows
    else:
        use = []
        for coda, start in zip(rows, starts):
            moved = dict(coda)
            moved["start"] = start
            moved["end"] = start + coda["dur"]
            use.append(moved)
    ov_c0, ov_c1 = overlap_caller(add, wear, depth)
    if ov_c1 < ov_c0:
        ov_c0, ov_c1 = ov_c1, ov_c0
    for coda in use:
        if starts is not None and not (ov_c0 <= coda["start"] <= ov_c1):
            continue
        hit = eligible_cue(coda, add, wear, depth, other, counts, tally)
        if hit:
            scored.append(hit)
    return scored, counts, (ov_c0, ov_c1), rows


def verdict_of(scored, primary):
    if len(scored) < 20:
        return "inconclusive"
    if primary <= 0:
        return "failed"
    return "inconclusive"


def run(csv_path, s06_dir, add=ADD, do_shift=True, tally=True):
    wear = load_wear()
    depth = load_depth(s06_dir)
    codas = load_codas(csv_path)
    scored, counts, overlap, focal_rows = score_rows(
        codas, add, wear, depth, tally=tally
    )
    if tally:
        print(
            f"{DATE} {CALLER}->{LISTENER}: Focal {counts['focal']}, double {counts['double']}, "
            f"mapped {counts['mapped']}, worn {counts['worn']}, deep {counts['deep']}, "
            f"gap-pass {counts['gap_pass']}, scored {len(scored)}"
        )
    if not scored:
        if tally:
            print("primary undefined")
            print("shift p undefined")
            print("VERDICT inconclusive")
        return scored, None, None, "inconclusive", wear, depth, codas, focal_rows, overlap
    primary = float(np.mean([r["excess"] for r in scored]))
    towards = float(np.mean([r["towards"] for r in scored]))
    placebo = float(np.mean([r["placebo"] for r in scored]))
    if tally:
        print(f"mean excess {primary:.6f}")
        print(f"mean towards {towards:.6f}")
        print(f"mean placebo {placebo:.6f}")
        print(f"primary {primary:.6f}")
    p = None
    empty_shifts = 0
    if do_shift:
        rng = np.random.default_rng(SEED)
        beat = 0
        ov_c0, ov_c1 = overlap
        length = ov_c1 - ov_c0
        for _ in range(N_SHIFT):
            u = float(rng.uniform(0.0, length)) if length > 0 else 0.0
            starts = []
            for coda in focal_rows:
                if length <= 0 or not (ov_c0 <= coda["start"] <= ov_c1):
                    starts.append(coda["start"])
                    continue
                starts.append(ov_c0 + ((coda["start"] - ov_c0 + u) % length))
            shifted, _, _, _ = score_rows(codas, add, wear, depth, starts=starts, tally=False)
            if not shifted:
                empty_shifts += 1
                continue
            stat = float(np.mean([r["excess"] for r in shifted]))
            if stat >= primary:
                beat += 1
        p = (1 + beat) / (N_SHIFT + 1)
        if tally:
            print(f"shift p {p:.4f} empty_shifts {empty_shifts}")
    verdict = verdict_of(scored, primary)
    if tally:
        print(f"VERDICT {verdict}")
    return scored, primary, p, verdict, wear, depth, codas, focal_rows, overlap


def clock_check(csv_path, s06_dir):
    wear = load_wear()
    depth = load_depth(s06_dir)
    codas = load_codas(csv_path)
    for sign in (-1.0, 1.0):
        scored, _, _, _ = score_rows(codas, ADD + sign * BOUND, wear, depth, tally=False)
        print(f"clock move {sign:+.0f} bound: scored {len(scored)}")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: score.py S19A_CSV S06_DIR")
    run(sys.argv[1], sys.argv[2])
    clock_check(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

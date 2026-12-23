"""Independent source-level recount of T-2009 rates; no scorer imports."""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.stats import t as student_t

ROOT = Path(__file__).resolve().parents[1]
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def day_key(raw: str) -> str:
    x = raw.strip().replace("מרץ", "03").replace("מאי", "05")
    return datetime.strptime(x, "%d-%m-%Y").date().isoformat()


def tag_key(raw: str) -> str:
    x = raw.lower()
    m = re.fullmatch(r"sw\d{2}_(.*)", x)
    return "sw" + m.group(1) if m else x


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--s19a", type=Path, required=True)
    parser.add_argument("--s06-dir", type=Path, required=True)
    args = parser.parse_args()
    if hashlib.sha256(args.s19a.read_bytes()).hexdigest() != S19A_SHA:
        raise SystemExit("S19A checksum mismatch")

    manifest = ROOT / "experiments" / "behaviour-labels" / "inputs.sha256"
    pinned = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, rel = line.split()[:2]
        if rel.lower().endswith(".mat"):
            pinned[Path(rel).name] = digest
    mats = list(args.s06_dir.glob("sw*prh*.mat"))
    if len(mats) != 22:
        raise SystemExit(f"expected 22 S06 files, found {len(mats)}")
    if any(hashlib.sha256(p.read_bytes()).hexdigest() != pinned.get(p.name) for p in mats):
        raise SystemExit("S06 checksum mismatch")

    deployment_file = ROOT / "experiments" / "behaviour-labels" / "deployments.csv"
    if hashlib.sha256(deployment_file.read_bytes()).hexdigest() != DEPLOY_SHA:
        raise SystemExit("deployment table checksum mismatch")
    with deployment_file.open(encoding="utf-8-sig", newline="") as f:
        deployments = {tag_key(r["tag"]): r for r in csv.DictReader(f)}
    mats_by_tag = {tag_key(p.name.split("prh", 1)[0]): p for p in mats}

    opportunities = set()
    target = defaultdict(list)
    seen = set()
    with args.s19a.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["Focal"].strip() not in {"1", "1.0", "True", "TRUE"}:
                continue
            tag = r["Tag"].strip().lower()
            raw_day = r["Date"].strip()
            if not tag or not raw_day:
                continue
            day = day_key(raw_day)
            key = (tag, day)
            opportunities.add(key)
            if r["decision_tree_coda_type"].strip() != "1+1+3":
                continue
            if r["overlap_pair"].strip() in {"1", "1.0", "True", "TRUE"}:
                continue
            try:
                onset = float(r["TsTo"])
            except ValueError:
                continue
            signature = (tag, day, onset, r["nClicks"], tuple(r[f"ICI{i}"] for i in range(1, 41)))
            if signature not in seen:
                target[key].append(onset)
                seen.add(signature)

    per_tag_date = []
    for tag, day in sorted(opportunities):
        if tag.endswith("115a") or tag not in mats_by_tag or tag not in deployments:
            continue
        d = deployments[tag]
        on = max(0, int(float(d["on_whale_s"])))
        off = int(float(d["off_whale_s"]))
        loaded = loadmat(mats_by_tag[tag], variable_names=["p", "fs"])
        pressure = np.asarray(loaded["p"], dtype=float).reshape(-1)
        fs = float(np.asarray(loaded["fs"]).reshape(-1)[0])
        samples_per_second = int(round(fs))
        n_seconds = min(len(pressure) // samples_per_second, off)

        # Rebuild one-second depth bins independently, then trim every continuous
        # run that is both on-whale and supported by the pressure samples.
        depths = [None] * n_seconds
        for sec in range(n_seconds):
            chunk = pressure[sec * samples_per_second:(sec + 1) * samples_per_second]
            finite = chunk[np.isfinite(chunk)]
            if len(finite) >= math.ceil(.8 * samples_per_second):
                depths[sec] = float(np.median(finite))
        usable = [on <= sec < off and depths[sec] is not None for sec in range(n_seconds)]
        run_start = None
        for sec in range(n_seconds + 1):
            state = sec < n_seconds and usable[sec]
            if state and run_start is None:
                run_start = sec
            if not state and run_start is not None:
                run_stop = sec
                for edge in range(run_start, min(run_stop, run_start + 60)):
                    usable[edge] = False
                for edge in range(max(run_start, run_stop - 60), run_stop):
                    usable[edge] = False
                run_start = None

        shallow_seconds = sum(usable[i] and depths[i] < 2 for i in range(n_seconds))
        sub_seconds = sum(usable[i] and 2 <= depths[i] < 200 for i in range(n_seconds))
        if shallow_seconds < 60 or sub_seconds < 60:
            continue
        n_shallow = n_sub = 0
        for onset in target.get((tag, day), []):
            sec = math.floor(onset)
            if not (0 <= sec < n_seconds and usable[sec]):
                continue
            if depths[sec] < 2:
                n_shallow += 1
            elif depths[sec] < 200:
                n_sub += 1
        per_tag_date.append((tag, day, shallow_seconds, sub_seconds, n_shallow, n_sub))

    by_date = defaultdict(list)
    for tag, day, ns, nd, a, b in per_tag_date:
        by_date[day].append((3600 * a / ns, 3600 * b / nd, ns, nd, a, b))
    date_rows = []
    for day, rows in sorted(by_date.items()):
        date_rows.append((date.fromisoformat(day), np.mean([x[0] for x in rows]), np.mean([x[1] for x in rows])))
    encounters, current = [], []
    for row in date_rows:
        if current and (row[0] - current[-1][0]).days > 3:
            encounters.append(current)
            current = []
        current.append(row)
    if current:
        encounters.append(current)
    contrasts = np.asarray([np.mean([x[2] - x[1] for x in group]) for group in encounters])
    mean = float(np.mean(contrasts))
    half = float(student_t.ppf(.975, len(contrasts) - 1) * np.std(contrasts, ddof=1) / math.sqrt(len(contrasts)))
    n_shallow = sum(x[4] for x in per_tag_date)
    n_sub = sum(x[5] for x in per_tag_date)
    s_shallow = sum(x[2] for x in per_tag_date)
    s_sub = sum(x[3] for x in per_tag_date)
    rr = (n_sub / s_sub) / (n_shallow / s_shallow) if n_shallow else math.inf
    print(f"independent tag_dates={len(per_tag_date)} dates={len(date_rows)} encounters={len(encounters)}")
    print(f"shallow={n_shallow}/{s_shallow}s submerged={n_sub}/{s_sub}s pooled_RR={rr:.6f}")
    print(f"equal_encounter_delta_per_hour={mean:.6f} CI95=[{mean-half:.6f},{mean+half:.6f}]")
    print(f"tag_dates_submerged_higher={sum(x[5]/x[3]>x[4]/x[2] for x in per_tag_date)}/{len(per_tag_date)} dates_submerged_higher={sum(x[2]>x[1] for x in date_rows)}/{len(date_rows)}")
    loo = []
    for i in range(len(contrasts)):
        rest = np.delete(contrasts, i)
        m = float(np.mean(rest))
        h = float(student_t.ppf(.975, len(rest) - 1) * np.std(rest, ddof=1) / math.sqrt(len(rest)))
        loo.append(f"{m:.3f}[{m-h:.3f},{m+h:.3f}]")
    print("leave_one_encounter_mean_CI=" + ";".join(loo))


if __name__ == "__main__":
    main()

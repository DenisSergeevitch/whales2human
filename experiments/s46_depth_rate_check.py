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
PAIR_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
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
    parser.add_argument("--coda-pairs", type=Path, help="exclude both rows in each pinned pair marked focal on both tags")
    parser.add_argument("--without-090b-cut", action="store_true", help="replay the deployment-end sensitivity")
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
    focal_calls = defaultdict(list)
    focal_lines = set()
    seen = set()
    with args.s19a.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            if r["Focal"].strip() not in {"1", "1.0", "True", "TRUE"}:
                continue
            focal_lines.add(line)
            tag = r["Tag"].strip().lower()
            raw_day = r["Date"].strip()
            if not tag or not raw_day:
                continue
            day = day_key(raw_day)
            key = (tag, day)
            opportunities.add(key)
            try:
                onset = float(r["TsTo"])
            except ValueError:
                continue
            signature = (tag, day, onset, r["nClicks"], tuple(r[f"ICI{i}"] for i in range(1, 41)))
            if signature not in seen:
                focal_calls[key].append((line, onset, r["decision_tree_coda_type"].strip() == "1+1+3"))
                seen.add(signature)

    excluded_lines = set()
    if args.coda_pairs is not None:
        if hashlib.sha256(args.coda_pairs.read_bytes()).hexdigest() != PAIR_SHA:
            raise SystemExit("coda-pairs.csv checksum mismatch")
        pair_count = 0
        with args.coda_pairs.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row["table"] == "S19A":
                    members = {int(row["line"]), int(row["other_line"])}
                    if members <= focal_lines:
                        pair_count += 1
                        excluded_lines.update(members)
        print(f"count=without_disputed_copies double_focal_pairs={pair_count} "
              f"excluded_focal_rows={len(excluded_lines)}")
    else:
        print("count=listed_rows")

    per_tag_date = []
    trim_seconds = trim_target = trim_all = 0
    removed, removed_targets = [0]*3, [0]*3
    for tag, day in sorted(opportunities):
        if tag.endswith("115a") or tag not in mats_by_tag or tag not in deployments:
            continue
        d = deployments[tag]
        on = max(0, int(float(d["on_whale_s"])))
        off = int(float(d["off_whale_s"]))
        loaded = loadmat(mats_by_tag[tag], variable_names=["p", "fs"])
        pressure = np.asarray(loaded["p"], dtype=float).reshape(-1)
        fs = float(np.asarray(loaded["fs"]).reshape(-1)[0])
        n_seconds = min(math.floor(len(pressure) / fs), off)

        # Use recorded sample times to find the bin boundaries independently.
        sample_seconds = np.floor(np.arange(len(pressure)) / fs).astype(int)
        edges = np.searchsorted(sample_seconds, np.arange(n_seconds + 1))
        depths = [None] * n_seconds
        for sec in range(n_seconds):
            chunk = pressure[edges[sec]:edges[sec + 1]]
            finite = chunk[np.isfinite(chunk)]
            if 5 * len(finite) >= 4 * len(chunk):
                depths[sec] = float(np.median(finite))
        if tag == "sw090b" and not args.without_090b_cut:
            # Locate the published descent containing the final 300 m crossing.
            # The trace is still deeper than 300 m at the original deployment end.
            last_shallow = max(i for i, depth in enumerate(depths) if depth is not None and depth < 300)
            crossing = last_shallow + 1
            if crossing >= n_seconds or depths[crossing] is None or depths[crossing] < 300:
                raise SystemExit("Could not verify sw090b's final crossing")
            bouts_file = deployment_file.with_name("bouts.csv")
            with bouts_file.open(encoding="utf-8-sig", newline="") as stream:
                matching = [
                    int(row["start_s"]) for row in csv.DictReader(stream)
                    if row["tag"] == "sw15_090b" and row["phase"] == "descent"
                    and int(row["start_s"]) <= crossing < int(row["end_s"])
                ]
            off, = matching
        usable = [on <= sec < off and depths[sec] is not None for sec in range(n_seconds)]
        initially_usable = usable.copy()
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

        trimmed = {sec for sec in range(n_seconds) if initially_usable[sec] and not usable[sec]}
        trim_seconds += len(trimmed)
        counts, all_counts, seconds = [0]*3, [0]*3, [0]*3
        bands = {}
        for sec, is_usable in enumerate(usable):
            if not is_usable:
                continue
            depth = depths[sec]
            if depth < 2:
                band = 0
            elif depth < 200:
                band = 1
            elif depth < 400:
                band = 2
            else:
                continue
            bands[sec] = band
            seconds[band] += 1
        for line, onset, is_target in focal_calls.get((tag, day), []):
            if not math.isfinite(onset):
                continue
            sec = math.floor(onset)
            if line in excluded_lines:
                if min(seconds[:2]) >= 60 and sec in bands:
                    band = bands[sec]
                    removed[band] += 1
                    removed_targets[band] += is_target
                continue
            if sec in trimmed:
                trim_all += 1
                trim_target += is_target
            if sec in bands:
                band = bands[sec]
                all_counts[band] += 1
                counts[band] += is_target
        if min(seconds[:2]) < 60:
            continue
        per_tag_date.append((tag, day, *seconds[:2], *counts[:2],
                             seconds[2], counts[2], *all_counts))

    by_date = defaultdict(list)
    for tag, day, ns, nd, a, b, *_ in per_tag_date:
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
    print("tag,date,shallow_s,submerged_s,shallow_n,submerged_n,deeper_s,deeper_n,all_shallow_n,all_submerged_n,all_deeper_n")
    for row in per_tag_date:
        print(",".join(map(str, row)))
    print(f"independent tag_dates={len(per_tag_date)} dates={len(date_rows)} encounters={len(encounters)}")
    print(f"shallow={n_shallow}/{s_shallow}s submerged={n_sub}/{s_sub}s pooled_RR={rr:.6f}")
    print(f"equal_date_delta_per_h {np.mean([ds - ss for _, ss, ds in date_rows]):.6f}")
    print(f"trim_seconds={trim_seconds} trim_target_calls={trim_target} trim_all_focal_calls={trim_all}")
    if args.coda_pairs is not None:
        print(f"removed_focal_rows_by_band={removed} removed_target_rows_by_band={removed_targets}")
    all_shallow, all_sub, all_deep = (sum(x[i] for x in per_tag_date) for i in (8, 9, 10))
    all_ratio = (all_sub / s_sub) / (all_shallow / s_shallow)
    print(f"all_focal_shallow={all_shallow}/{s_shallow}s all_focal_submerged={all_sub}/{s_sub}s "
          f"all_focal_RR={all_ratio:.6f}")
    deep_s, deep_n = (sum(x[i] for x in per_tag_date) for i in (6, 7))
    print(f"descriptive_200_400m_target={deep_n}/{deep_s}s all_focal={all_deep}/{deep_s}s")
    print(f"listing_upper_1653={rr * .48 / .53:.6f} listing_upper_1992_corrected={rr * .50 / .53:.6f}")
    print(f"equal_encounter_delta_per_hour={mean:.6f} CI95=[{mean-half:.6f},{mean+half:.6f}]")
    print(f"encounters_submerged_higher={np.count_nonzero(contrasts > 0)}/{len(contrasts)}")
    print(f"tag_dates_submerged_higher={sum(x[5]/x[3]>x[4]/x[2] for x in per_tag_date)}/{len(per_tag_date)} dates_submerged_higher={sum(x[2]>x[1] for x in date_rows)}/{len(date_rows)}")
    loo = []
    for i in range(len(contrasts)):
        rest = np.delete(contrasts, i)
        m = float(np.mean(rest))
        h = float(student_t.ppf(.975, len(rest) - 1) * np.std(rest, ddof=1) / math.sqrt(len(rest)))
        loo.append(f"{m:.3f}[{m-h:.3f},{m+h:.3f}]")
    print("leave_one_encounter_mean_CI=" + ";".join(loo))
    print("date,diff_per_h,shallow_per_h,submerged_per_h,tags")
    for day, sh, su in date_rows:
        print(f"{day.isoformat()},{su-sh:.6g},{sh:.6g},{su:.6g},{len(by_date[day.isoformat()])}")


if __name__ == "__main__":
    main()

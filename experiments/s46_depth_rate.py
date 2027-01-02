"""Observed S19A 1+1+3 coda rates over S06 tag-on exposure."""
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
MANIFEST = ROOT / "experiments" / "behaviour-labels" / "inputs.sha256"
DEPLOYMENTS = ROOT / "experiments" / "behaviour-labels" / "deployments.csv"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CODA_PAIRS_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
# T-1632 bouts.csv: start of the final deep descent in sw15_090b.
LAST_DEEP_DIVE_090B = 32141
DEPLOYMENT_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def norm_date(value: str) -> str:
    s = value.strip()
    for month, number in (("מרץ", "03"), ("מאי", "05")):
        s = s.replace(month, number)
    if re.fullmatch(r"\d+(?:\.0+)?", s):
        n = int(float(s))
        # Excel serial dates, when supplied as numeric days.
        if n > 20000:
            return date.fromordinal(date(1899, 12, 30).toordinal() + n).isoformat()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%m-%d-%Y"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    return s


def file_for(tag: str, directory: Path) -> Path | None:
    matches = []
    for p in directory.glob("sw*prh*.mat"):
        stem = p.name.lower().split("prh", 1)[0]
        m = re.fullmatch(r"sw\d{2}_(.*)", stem)
        normalized = "sw" + m.group(1) if m else stem
        if normalized == tag.lower():
            matches.append(p)
    return matches[0] if len(matches) == 1 else None


def load_pins(s06_dir: Path) -> None:
    found = 0
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, name = line.split()[:2]
        if not name.lower().endswith(".mat"):
            continue
        p = s06_dir / Path(name).name
        if p.exists():
            found += 1
            got = hashlib.sha256(p.read_bytes()).hexdigest()
            if got != digest:
                raise SystemExit(f"hash mismatch: {p.name}")
    if found != 22:
        raise SystemExit(f"expected 22 staged S06 files, found {found}")


def load_deployments() -> dict[str, tuple[int, int]]:
    if hashlib.sha256(DEPLOYMENTS.read_bytes()).hexdigest() != DEPLOYMENT_SHA:
        raise SystemExit("deployment interval table hash mismatch")
    result = {}
    with DEPLOYMENTS.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["tag"].lower()
            m = re.fullmatch(r"sw\d{2}_(.*)", tag)
            if m:
                tag = "sw" + m.group(1)
            result[tag] = (int(float(r["on_whale_s"])), int(float(r["off_whale_s"])))
    return result


def read_calls(path: Path, coda_pairs: Path | None) -> dict[str, dict[str, dict[str, int]]]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != S19A_SHA:
        raise SystemExit("S19A hash mismatch")
    out = defaultdict(lambda: defaultdict(lambda: {"shallow": 0, "submerged": 0, "excluded": 0}))
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        focal_rows = {
            i: row for i, row in enumerate(csv.DictReader(f), start=2)
            if row.get("Focal", "").strip() in ("1", "1.0", "True", "TRUE")
        }
    excluded_lines = set()
    if coda_pairs is not None:
        if hashlib.sha256(coda_pairs.read_bytes()).hexdigest() != CODA_PAIRS_SHA:
            raise SystemExit("coda-pairs.csv hash mismatch")
        with coda_pairs.open(encoding="utf-8", newline="") as f:
            pairs = [
                (int(row["line"]), int(row["other_line"]))
                for row in csv.DictReader(f) if row["table"] == "S19A"
            ]
        disputed = [(a, b) for a, b in pairs if a in focal_rows and b in focal_rows]
        excluded_lines = {i for pair in disputed for i in pair}
        print(f"count=without_disputed_copies double_focal_pairs={len(disputed)} "
              f"excluded_focal_rows={len(excluded_lines)}")
    else:
        print("count=listed_rows")
    for line, r in focal_rows.items():
        tag = r.get("Tag", "").strip().lower()
        day = norm_date(r.get("Date", ""))
        if not tag or not day:
            continue
        bucket = out[tag][day]
        target = r.get("decision_tree_coda_type", "").strip() == "1+1+3"
        try:
            sec = float(r["TsTo"])
        except (ValueError, KeyError):
            bucket["excluded"] += int(target)
            continue
        clicks = r.get("nClicks", "")
        intervals = tuple(r.get(f"ICI{i}", "") for i in range(1, 41))
        key = (tag, day, sec, clicks, intervals)
        if key in seen:
            continue
        seen.add(key)
        if line in excluded_lines:
            bucket["excluded"] += int(target)
            continue
        bucket.setdefault("_calls", []).append((sec, target))
    return out


def score(s19a: Path, s06_dir: Path, *, cut_090b: bool = True, coda_pairs: Path | None = None) -> list[dict]:
    if hashlib.sha256(s19a.read_bytes()).hexdigest() != S19A_SHA:
        raise SystemExit("S19A hash mismatch")
    load_pins(s06_dir)
    deps, calls = load_deployments(), read_calls(s19a, coda_pairs)
    rows = []
    trim_seconds = trim_target = trim_all = 0
    for tag, days in calls.items():
        mat = file_for(tag, s06_dir)
        if mat is None or tag not in deps or tag.endswith("115a"):
            continue
        loaded = loadmat(mat, variable_names=["p", "fs"])
        p = np.asarray(loaded["p"], dtype=float).reshape(-1)
        fs = float(np.asarray(loaded["fs"]).reshape(-1)[0])
        nsec = math.floor(len(p) / fs)
        sec_depth = np.full(nsec, np.nan)
        for i in range(nsec):
            # Sample j belongs to second i when i <= j / fs < i + 1.
            v = p[math.ceil(i * fs):math.ceil((i + 1) * fs)]
            finite = v[np.isfinite(v)]
            if len(finite) >= math.ceil(0.8 * len(v)):
                sec_depth[i] = float(np.median(finite))
        on, off = deps[tag]
        if tag == "sw090b" and cut_090b:
            off = min(off, LAST_DEEP_DIVE_090B)
        lo, hi = max(0, on), min(nsec, off)
        eligible = np.zeros(nsec, dtype=bool)
        eligible[lo:hi] = True
        eligible &= np.isfinite(sec_depth)
        before_trim = eligible.copy()
        edges = np.diff(np.r_[False, eligible, False].astype(np.int8))
        for start, stop in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            eligible[start:min(stop, start + 60)] = False
            eligible[max(start, stop - 60):stop] = False
        trimmed = before_trim & ~eligible
        trim_seconds += int(trimmed.sum())
        shallow = eligible & (sec_depth < 2.0)
        sub = eligible & (sec_depth >= 2.0) & (sec_depth < 200.0)
        deeper = eligible & (sec_depth >= 200.0) & (sec_depth < 400.0)
        ss, ds, deeper_s = map(lambda mask: int(mask.sum()), (shallow, sub, deeper))
        for day, c in days.items():
            evs = {"shallow": 0, "submerged": 0, "deeper": 0, "excluded": c["excluded"]}
            all_evs = dict.fromkeys(("shallow", "submerged", "deeper"), 0)
            for t, target in c.get("_calls", []):
                if not math.isfinite(t):
                    evs["excluded"] += int(target)
                    continue
                ix = math.floor(t)
                if 0 <= ix < nsec and trimmed[ix]:
                    trim_all += 1
                    trim_target += int(target)
                if 0 <= ix < nsec and shallow[ix]:
                    band = "shallow"
                elif 0 <= ix < nsec and sub[ix]:
                    band = "submerged"
                elif 0 <= ix < nsec and deeper[ix]:
                    band = "deeper"
                else:
                    evs["excluded"] += int(target)
                    continue
                evs[band] += int(target)
                all_evs[band] += 1
            if ss < 60 or ds < 60:
                continue
            rows.append({"tag": tag, "date": day, "shallow_s": ss, "submerged_s": ds, "deeper_s": deeper_s,
                         "shallow_n": evs["shallow"], "submerged_n": evs["submerged"], "deeper_n": evs["deeper"],
                         "excluded_n": evs["excluded"] + evs["deeper"], "all_shallow_n": all_evs["shallow"],
                         "all_submerged_n": all_evs["submerged"], "all_deeper_n": all_evs["deeper"],
                         "shallow_hr": evs["shallow"] * 3600 / ss,
                         "submerged_hr": evs["submerged"] * 3600 / ds})
    print(f"trim_seconds={trim_seconds} trim_target_calls={trim_target} trim_all_focal_calls={trim_all}")
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path, required=True)
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--coda-pairs", type=Path, help="exclude both rows in each pinned pair marked focal on both tags")
    ap.add_argument("--without-090b-cut", action="store_true", help="replay the deployment-end sensitivity")
    a = ap.parse_args()
    rows = score(a.s19a, a.s06_dir, cut_090b=not a.without_090b_cut, coda_pairs=a.coda_pairs)
    print("tag,date,shallow_s,submerged_s,shallow_n,submerged_n,excluded_n,shallow_per_h,submerged_per_h")
    for r in rows:
        print(f"{r['tag']},{r['date']},{r['shallow_s']},{r['submerged_s']},{r['shallow_n']},{r['submerged_n']},{r['excluded_n']},{r['shallow_hr']:.6g},{r['submerged_hr']:.6g}")
    print("eligible_tag_dates", len(rows))
    print("deep_higher_rate", sum(r["submerged_hr"] > r["shallow_hr"] for r in rows))
    by_date = defaultdict(list)
    for r in rows:
        by_date[r["date"]].append(r)
    date_rows = []
    for d, rs in sorted(by_date.items()):
        shallow = sum(x["shallow_hr"] for x in rs) / len(rs)
        submerged = sum(x["submerged_hr"] for x in rs) / len(rs)
        date_rows.append((date.fromisoformat(d), shallow, submerged, submerged - shallow))
    print(f"equal_date_delta_per_h {np.mean([row[3] for row in date_rows]):.6f}")
    encounters, cur = [], []
    for item in date_rows:
        if cur and (item[0] - cur[-1][0]).days > 3:
            encounters.append(cur)
            cur = []
        cur.append(item)
    if cur:
        encounters.append(cur)
    diffs = np.array([np.mean([x[3] for x in e]) for e in encounters], dtype=float)
    if len(diffs) > 1:
        half = float(student_t.ppf(0.975, len(diffs) - 1) * np.std(diffs, ddof=1) / math.sqrt(len(diffs)))
        mean = float(np.mean(diffs))
        print(f"encounters {len(encounters)} equal_encounter_delta_per_h {mean:.6f} ci95 [{mean-half:.6f},{mean+half:.6f}]")
    else:
        print("encounters", len(encounters), "equal_date_delta_per_h unavailable")
    shallow_n = sum(r["shallow_n"] for r in rows)
    sub_n = sum(r["submerged_n"] for r in rows)
    shallow_s = sum(r["shallow_s"] for r in rows)
    sub_s = sum(r["submerged_s"] for r in rows)
    rr = (sub_n / sub_s) / (shallow_n / shallow_s) if shallow_n else float("inf")
    print(f"pooled_rate_ratio {rr:.6f} pooled_shallow {shallow_n}/{shallow_s}s pooled_submerged {sub_n}/{sub_s}s")
    all_shallow, all_sub = (sum(r[k] for r in rows) for k in ("all_shallow_n", "all_submerged_n"))
    all_ratio = (all_sub / sub_s) / (all_shallow / shallow_s)
    print(f"all_focal_shallow={all_shallow}/{shallow_s}s all_focal_submerged={all_sub}/{sub_s}s "
          f"all_focal_RR={all_ratio:.6f}")
    deep_s, deep_n, all_deep = (sum(r[k] for r in rows) for k in ("deeper_s", "deeper_n", "all_deeper_n"))
    print(f"descriptive_200_400m_target={deep_n}/{deep_s}s all_focal={all_deep}/{deep_s}s")
    print(f"listing_upper_1653={rr * .48 / .53:.6f} listing_upper_1992_corrected={rr * .50 / .53:.6f}")
    print("date,diff_per_h,shallow_per_h,submerged_per_h,tags")
    for d, sh, su, de in date_rows:
        print(f"{d.isoformat()},{de:.6g},{sh:.6g},{su:.6g},{len(by_date[d.isoformat()])}")


if __name__ == "__main__":
    main()

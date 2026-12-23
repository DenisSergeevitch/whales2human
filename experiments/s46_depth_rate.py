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


def read_calls(path: Path) -> dict[str, dict[str, dict[str, int]]]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != S19A_SHA:
        raise SystemExit("S19A hash mismatch")
    out = defaultdict(lambda: defaultdict(lambda: {"shallow": 0, "submerged": 0, "excluded": 0}))
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("Focal", "").strip() not in ("1", "1.0", "True", "TRUE"):
                continue
            tag = r.get("Tag", "").strip().lower()
            day = norm_date(r.get("Date", ""))
            if not tag or not day:
                continue
            bucket = out[tag][day]
            if r.get("decision_tree_coda_type", "").strip() != "1+1+3":
                continue
            try:
                sec = float(r["TsTo"])
            except (ValueError, KeyError):
                out[tag][day]["excluded"] += 1
                continue
            if r.get("overlap_pair", "").strip() in ("1", "1.0", "True", "TRUE"):
                out[tag][day]["excluded"] += 1
                continue
            clicks = r.get("nClicks", "")
            intervals = tuple(r.get(f"ICI{i}", "") for i in range(1, 41))
            key = (tag, day, sec, clicks, intervals)
            if key in seen:
                continue
            seen.add(key)
            out[tag][day]["_events"] = out[tag][day].get("_events", 0) + 1
            out[tag][day]["_times"] = out[tag][day].get("_times", []) + [sec]
    return out


def score(s19a: Path, s06_dir: Path, details: bool = True) -> list[dict]:
    if hashlib.sha256(s19a.read_bytes()).hexdigest() != S19A_SHA:
        raise SystemExit("S19A hash mismatch")
    load_pins(s06_dir)
    deps, calls = load_deployments(), read_calls(s19a)
    rows = []
    for tag, days in calls.items():
        mat = file_for(tag, s06_dir)
        if mat is None or tag not in deps or tag.endswith("115a"):
            continue
        p = np.asarray(loadmat(mat, variable_names=["p", "fs"])["p"], dtype=float).reshape(-1)
        fs = float(np.asarray(loadmat(mat, variable_names=["fs"])["fs"]).reshape(-1)[0])
        per_sec = int(round(fs))
        nsec = len(p) // per_sec
        sec_depth = np.full(nsec, np.nan)
        for i in range(nsec):
            v = p[i * per_sec:(i + 1) * per_sec]
            finite = v[np.isfinite(v)]
            if len(finite) >= math.ceil(0.8 * per_sec):
                sec_depth[i] = float(np.median(finite))
        on, off = deps[tag]
        lo, hi = max(0, on), min(nsec, off)
        eligible = np.zeros(nsec, dtype=bool)
        eligible[lo:hi] = True
        eligible &= np.isfinite(sec_depth)
        edges = np.diff(np.r_[False, eligible, False].astype(np.int8))
        for start, stop in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            eligible[start:min(stop, start + 60)] = False
            eligible[max(start, stop - 60):stop] = False
        shallow = eligible & (sec_depth < 2.0)
        sub = eligible & (sec_depth >= 2.0) & (sec_depth < 200.0)
        for day, c in days.items():
            times = c.get("_times", [])
            evs = {"shallow": 0, "submerged": 0, "excluded": c.get("excluded", 0)}
            for t in times:
                ix = int(math.floor(t))
                if ix < 0 or ix >= nsec or not eligible[ix]:
                    evs["excluded"] += 1
                elif shallow[ix]:
                    evs["shallow"] += 1
                elif sub[ix]:
                    evs["submerged"] += 1
                else:
                    evs["excluded"] += 1
            ss, ds = int(shallow.sum()), int(sub.sum())
            if ss < 60 or ds < 60:
                continue
            rows.append({"tag": tag, "date": day, "shallow_s": ss, "submerged_s": ds,
                         "shallow_n": evs["shallow"], "submerged_n": evs["submerged"],
                         "excluded_n": evs["excluded"],
                         "shallow_hr": evs["shallow"] * 3600 / ss,
                         "submerged_hr": evs["submerged"] * 3600 / ds})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path, required=True)
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--details", action="store_true")
    a = ap.parse_args()
    rows = score(a.s19a, a.s06_dir, a.details)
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
        print(f"encounters {len(encounters)} equal_encounter_delta_per_h {mean:.6g} ci95 [{mean-half:.6g},{mean+half:.6g}]")
    else:
        print("encounters", len(encounters), "equal_date_delta_per_h unavailable")
    shallow_n = sum(r["shallow_n"] for r in rows)
    sub_n = sum(r["submerged_n"] for r in rows)
    shallow_s = sum(r["shallow_s"] for r in rows)
    sub_s = sum(r["submerged_s"] for r in rows)
    rr = (sub_n / sub_s) / (shallow_n / shallow_s) if shallow_n else float("inf")
    print(f"pooled_rate_ratio {rr:.6g} pooled_shallow {shallow_n}/{shallow_s}s pooled_submerged {sub_n}/{sub_s}s")
    print("date,diff_per_h,shallow_per_h,submerged_per_h,tags")
    for d, sh, su, de in date_rows:
        print(f"{d.isoformat()},{de:.6g},{sh:.6g},{su:.6g},{len(by_date[d.isoformat()])}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build deterministic, zero-leakage blind schedule.tsv from NOAA GCS metadata only (zero audio read)."""
from __future__ import annotations

import csv
import gzip
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

BUCKET_API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
BUCKET_PUB = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
STAMP_RE = re.compile(r"_(\d{6}|\d{8})_(\d{6})")

# Prior-study overlap ledgers inside this repository
PRIOR_RECORDING_CSVS = [
    "experiments/deep-callers/recordings.csv",
    "experiments/who-calls-next/recordings.csv",
    "experiments/echo-tells-who/recordings.csv",
    "experiments/own-clicks/recordings.csv",
    "experiments/seabed-copy/recordings.csv",
    "experiments/pacific-fast-start/seabed-echo.csv",
    "experiments/weber-openwhale/openwhale_5_10_even_candidates.csv",
]
STRETCHES_CSV = "experiments/who-calls-next/stretches.csv"
BACKGROUND_FILES_CSVS = [
    "experiments/peak-spacing/files.csv",
    "experiments/bin-origin/files.csv",
]
PIPAN10_OVERLAP_CSVS = [
    "experiments/pacific-fast-start/recordings.csv",
    "experiments/pacific-pace-hour/files.csv",
    "experiments/quake-silence/files.csv",
]
PIPAN10_EVENT_CSVS = [
    ("experiments/pacific-pace-hour/pieces.csv", "deployment", "utc"),
    ("experiments/pacific-pace-hour/second.csv", "deployment", "utc"),
    ("experiments/pacific-fast-start/minutes.csv", "recorder", "utc"),
    ("experiments/pacific-fast-start/calls.csv", "recorder", "utc"),
    ("experiments/pacific-fast-start/calls_weak.csv", "recorder", "utc"),
    ("experiments/pacific-fast-start/surface.csv", "recorder", "utc"),
]

# Stratum A: Primary Blind (zero overlap with prior IPI/coda studies; +-1 day date exclusion on all whale ledgers)
STRATUM_A_PIPAN = [
    ("equator_a_01", "pifsc/audio/pipan_200/equator_a/pipan_equator_a_01_200/", 240),
    ("kingman_a_01", "pifsc/audio/pipan_200/kingman_a/pipan_kingman_a_01_200/", 240),
    ("palmyra_ns_07", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_07_200/", 180),
    ("palmyra_ns_08", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_08_200/", 120),
    ("palmyra_ns_09", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_09_200/", 180),
    ("palmyra_ns_10", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_10_200/", 180),
    ("palmyra_wt_03", "pifsc/audio/pipan_200/palmyra_wt/pipan_palmyra_wt_03_200/", 120),
    ("palmyra_wt_05", "pifsc/audio/pipan_200/palmyra_wt/pipan_palmyra_wt_05_200/", 120),
    ("palmyra_wt_06", "pifsc/audio/pipan_200/palmyra_wt/pipan_palmyra_wt_06_200/", 120),
    ("tinian_a_07", "pifsc/audio/pipan_200/tinian_a/pipan_tinian_a_07_200/", 180),
    ("wake_s_03", "pifsc/audio/pipan_200/wake_s/pipan_wake_s_03_200/", 120),
    ("wake_s_05", "pifsc/audio/pipan_200/wake_s/pipan_wake_s_05_200/", 120),
    ("ladd_d_03", "pifsc/audio/pipan_200/ladd_d/pipan_ladd_d_03_200/", 180),
]

STRATUM_A_DCLDE = [
    ("gofmx-dt_08", "GoM", "dclde/2018/audio/dclde_2018_gofmx-dt_08_", 240, 20.0),
    ("hat-a_04", "Atlantic", "dclde/2018/audio/dclde_2018_hat-a_04_", 240, 20.0),
    ("jax-d_11", "Atlantic", "dclde/2018/audio/dclde_2018_jax-d_11_", 120, 20.0),
]

# Stratum B: duty-cycled PIPAN_200 deployments (excluding +-1 day around any prior-study file)
STRATUM_B_PIPAN = [
    ("phr_b_08", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_08_200/", 180),
    ("phr_b_09", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_09_200/", 180),
    ("phr_b_10", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_10_200/", 180),
    ("phr_b_11", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_11_200/", 180),
    ("phr_b_12", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_12_200/", 180),
    ("phr_a_01", "pifsc/audio/pipan_200/phr_a/pipan_phr_a_01_200/", 180),
    ("phr_a_02", "pifsc/audio/pipan_200/phr_a/pipan_phr_a_02_200/", 180),
    ("kauai_a_05", "pifsc/audio/pipan_200/kauai_a/pipan_kauai_a_05_200/", 240),
    ("saipan_a_03", "pifsc/audio/pipan_200/saipan_a/pipan_saipan_a_03_200/", 180),
    ("saipan_a_05", "pifsc/audio/pipan_200/saipan_a/pipan_saipan_a_05_200/", 180),
    ("saipan_a_06", "pifsc/audio/pipan_200/saipan_a/pipan_saipan_a_06_200/", 180),
    ("saipan_a_07", "pifsc/audio/pipan_200/saipan_a/pipan_saipan_a_07_200/", 180),
]

# Stratum C: exploratory bridge on the 3 reused T-2994 level-caller exchange recordings
# PHR B uses 14.5 m per experiments/seabed-copy/region.py:13 (dual {10, 14.5} m scored)
STRATUM_C_FILES = [
    ("phr_b_13", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_13_200/audio/PHR_B_13_200603_054500.x.flac", 990.0, 14.5),
    ("phr_b_13", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_13_200/audio/PHR_B_13_200607_214615.x.flac", 990.0, 14.5),
    ("phr_b_16", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_16_200/audio/PHR_B_16_240315_144230.x.flac", 1163.0, 14.5),
]

FIELDS = [
    "stratum", "basin", "deployment", "z_h_m", "h_bot_m", "iso_week", "date_utc",
    "file_name", "gcs_object", "size_bytes", "gcs_md5", "h_bot_source",
]


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t04-schedule/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status} for {url}")
        return json.load(resp)


def list_objects(prefix: str) -> list[dict]:
    items: list[dict] = []
    page: str | None = None
    while True:
        params = {"prefix": prefix, "maxResults": "1000", "fields": "items(name,size,md5Hash),nextPageToken"}
        if page:
            params["pageToken"] = page
        data = get_json(BUCKET_API + "?" + urllib.parse.urlencode(params))
        items.extend(data.get("items", []))
        page = data.get("nextPageToken")
        if not page:
            break
    if not items:
        raise RuntimeError(f"Empty GCS listing for prefix: {prefix}")
    return items


def list_prefixes(prefix: str) -> list[str]:
    params = {"prefix": prefix, "delimiter": "/", "fields": "prefixes"}
    data = get_json(BUCKET_API + "?" + urllib.parse.urlencode(params))
    prefs = data.get("prefixes", [])
    if not prefs:
        raise RuntimeError(f"No GCS prefixes under: {prefix}")
    return prefs


def parse_stamp_date(name: str) -> tuple[str, str]:
    matches = STAMP_RE.findall(name.rsplit("/", 1)[-1])
    if not matches:
        raise ValueError(f"Cannot parse date timestamp from {name}")
    date_part, _hh = matches[-1]
    full_date = date_part if len(date_part) == 8 else "20" + date_part
    dt = datetime.strptime(full_date, "%Y%m%d").replace(tzinfo=timezone.utc)
    iso_y, iso_w, _ = dt.isocalendar()
    return dt.strftime("%Y-%m-%d"), f"{iso_y}-W{iso_w:02d}"


def evenly_spaced(items: list, cap: int) -> list:
    if len(items) <= cap:
        return items
    if cap <= 0:
        return []
    idxs = [round(i * (len(items) - 1) / (cap - 1)) for i in range(cap)] if cap > 1 else [0]
    seen: set[int] = set()
    out = []
    for idx in idxs:
        if idx not in seen:
            seen.add(idx)
            out.append(items[idx])
    return out


def fetch_depth_meta(dep_prefix: str, dep_name: str, default_h_bot: float | None = None) -> tuple[float, float, str]:
    meta_items = [it for it in list_objects(dep_prefix + "metadata/") if it["name"].endswith(".json")]
    if not meta_items:
        raise RuntimeError(f"No metadata JSON under {dep_prefix}metadata/")
    mj = get_json(BUCKET_PUB + urllib.parse.quote(meta_items[0]["name"]))
    dep = mj.get("DEPLOYMENT", {})
    raw_z = dep.get("DEPLOY_INSTRUMENT_DEPTH")
    if raw_z in (None, ""):
        raise RuntimeError(f"Missing DEPLOY_INSTRUMENT_DEPTH in {meta_items[0]['name']}")
    z_h = abs(float(raw_z))
    if dep_name.startswith("phr_b_"):
        return z_h, 14.5, "phrb_dual_10_14.5m"
    raw_bot = dep.get("DEPLOY_BOTTOM_DEPTH")
    if raw_bot not in (None, ""):
        h_bot = abs(float(raw_bot)) - z_h
        if not (1.0 <= h_bot <= 50.0):
            raise RuntimeError(f"Unexpected h_bot={h_bot} in {meta_items[0]['name']}")
        return z_h, h_bot, "metadata_json"
    if default_h_bot is None:
        raise RuntimeError(f"Missing DEPLOY_BOTTOM_DEPTH in {meta_items[0]['name']}")
    return z_h, default_h_bot, "dclde_dual_10_20m"


def _norm_dep_from_name(raw_name: str) -> str:
    """Normalize PIPAN filenames or recorder/deployment IDs (e.g. pipan_wake_05, equator_01, Kauai_A_05_...)."""
    base = raw_name.rsplit("/", 1)[-1].lower()
    if base.startswith("pipan_"):
        base = base[6:]
    m = re.match(r"^(equator_a|kingman_a|palmyra_ns|palmyra_wt|tinian_a|wake_s|ladd_d|phr_a|phr_b|kauai_a|saipan_a|hawaii_k)_(\d{2})", base)
    if m:
        return f"{m.group(1)}_{m.group(2)}"
    short_map = {
        "equator": "equator_a", "kingman": "kingman_a", "kauai": "kauai_a",
        "saipan": "saipan_a", "tinian": "tinian_a", "wake": "wake_s", "ladd": "ladd_d",
    }
    m2 = re.match(r"^(equator|kingman|kauai|saipan|tinian|wake|ladd)_(\d{2})(?:$|_)", base)
    if m2:
        return f"{short_map[m2.group(1)]}_{m2.group(2)}"
    if base.startswith("gofmx_dt08"):
        return "gofmx-dt_08"
    if base.startswith("hat04a") or base.startswith("hat_a_04"):
        return "hat-a_04"
    if base.startswith("jax11d") or base.startswith("jax_d_11"):
        return "jax-d_11"
    return ""


def _parse_event_utc_date(raw_utc: str) -> str | None:
    s = raw_utc.strip()
    if not s:
        return None
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        return s[:10]
    try:
        ts = float(s)
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
    except ValueError:
        return None


def load_prior_exclusions(repo_root: pathlib.Path) -> tuple[set[str], dict[str, set[str]], set[str]]:
    used_basenames: set[str] = set()
    blocked_dates: dict[str, set[str]] = {}
    bg_objects: set[str] = set()

    def _block(dep: str, date_str: str) -> None:
        if not dep:
            return
        d0 = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        s = blocked_dates.setdefault(dep, set())
        for delta in (-1, 0, 1):
            s.add((d0 + timedelta(days=delta)).strftime("%Y-%m-%d"))

    for rel in PRIOR_RECORDING_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing prior overlap ledger: {path}")
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                dep = row.get("deployment", "").strip()
                fn = (row.get("file", "") or row.get("recording", "")).strip()
                if not fn:
                    continue
                base = fn.rsplit("/", 1)[-1]
                used_basenames.add(base)
                norm_d = dep or _norm_dep_from_name(base)
                if norm_d and STAMP_RE.search(base):
                    d_str, _ = parse_stamp_date(base)
                    _block(norm_d, d_str)

    st_path = repo_root / STRETCHES_CSV
    if not st_path.is_file():
        raise RuntimeError(f"Missing stretches overlap ledger: {st_path}")
    with st_path.open(newline="") as f:
        for row in csv.DictReader(f):
            dep = row.get("deployment", "").strip()
            stamp = row.get("file", "").strip()
            if dep and len(stamp) >= 8 and stamp[:8].isdigit():
                _block(dep, f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}")

    for rel in PIPAN10_OVERLAP_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing PIPAN-10 overlap ledger: {path}")
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                fn = (row.get("file", "") or row.get("name", "") or row.get("recording", "")).strip()
                if not fn:
                    continue
                dep = _norm_dep_from_name(fn)
                if not dep:
                    continue
                d_str, _ = parse_stamp_date(fn)
                _block(dep, d_str)

    for rel, dep_col, utc_col in PIPAN10_EVENT_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing PIPAN-10 event ledger: {path}")
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                dep = _norm_dep_from_name(row.get(dep_col, "").strip())
                if not dep:
                    continue
                d_str = _parse_event_utc_date(row.get(utc_col, ""))
                if d_str:
                    _block(dep, d_str)

    for rel in BACKGROUND_FILES_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing background-files overlap ledger: {path}")
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                obj = row.get("object", "").strip()
                if obj:
                    bg_objects.add(obj)
                    used_basenames.add(obj.rsplit("/", 1)[-1])
    return used_basenames, blocked_dates, bg_objects


def build(out_path: pathlib.Path, repo_root: pathlib.Path) -> None:
    used_basenames, blocked_dates, bg_objects = load_prior_exclusions(repo_root)
    rows: list[dict] = []

    def add_pipan(stratum: str, dep: str, dep_prefix: str, cap: int) -> None:
        z_h, h_bot, src = fetch_depth_meta(dep_prefix, dep)
        flacs = [it for it in list_objects(dep_prefix + "audio/") if it["name"].endswith(".flac")]
        flacs.sort(key=lambda it: it["name"])
        kept = []
        skipped_bad_ts = 0
        skipped_overlap = 0
        for it in flacs:
            base = it["name"].rsplit("/", 1)[-1]
            if "Palmyra_NS_07_000101_" in base:
                skipped_bad_ts += 1
                continue
            d_str, wk = parse_stamp_date(base)
            if d_str.startswith("2000-01-01"):
                skipped_bad_ts += 1
                continue
            if base in used_basenames or d_str in blocked_dates.get(dep, set()):
                skipped_overlap += 1
                continue
            kept.append((it, base, d_str, wk))
        chosen = evenly_spaced(kept, cap)
        print(
            f"[Stratum {stratum}] {dep:16s} z_h={z_h:6.1f} h_bot={h_bot:4.1f} ({src}) "
            f"total={len(flacs):5d} bad_ts={skipped_bad_ts} excl_overlap={skipped_overlap:4d} selected={len(chosen):3d}",
            flush=True,
        )
        for it, base, d_str, wk in chosen:
            rows.append({
                "stratum": stratum, "basin": "Pacific", "deployment": dep,
                "z_h_m": f"{z_h:.1f}", "h_bot_m": f"{h_bot:.1f}", "iso_week": wk, "date_utc": d_str,
                "file_name": base, "gcs_object": it["name"], "size_bytes": str(int(it["size"])),
                "gcs_md5": it["md5Hash"], "h_bot_source": src,
            })

    for dep, pref, cap in STRATUM_A_PIPAN:
        add_pipan("A", dep, pref, cap)

    all_dclde = list_prefixes("dclde/2018/audio/")
    for dep, basin, match_pref, cap, def_h_bot in STRATUM_A_DCLDE:
        folders = sorted(p for p in all_dclde if p.startswith(match_pref) and p.endswith("_hf/"))
        if not folders:
            raise RuntimeError(f"No DCLDE HF folders matching {match_pref}")
        z_h, h_bot, src = fetch_depth_meta(folders[0], dep, default_h_bot=def_h_bot)
        flacs_all = []
        for fld in folders:
            flacs_all.extend(it for it in list_objects(fld + "audio/") if it["name"].endswith(".flac"))
        flacs = []
        for it in flacs_all:
            base = it["name"].rsplit("/", 1)[-1]
            if it["name"] in bg_objects or base in used_basenames:
                continue
            d_str, _wk = parse_stamp_date(base)
            if d_str in blocked_dates.get(dep, set()):
                continue
            flacs.append(it)
        flacs.sort(key=lambda it: it["name"])
        chosen = evenly_spaced(flacs, cap)
        print(
            f"[Stratum A] {dep:16s} z_h={z_h:6.1f} h_bot={h_bot:4.1f} ({src}) "
            f"folders={len(folders)} total={len(flacs_all):5d} excl_bg={len(flacs_all)-len(flacs):2d} selected={len(chosen):3d}",
            flush=True,
        )
        for it in chosen:
            base = it["name"].rsplit("/", 1)[-1]
            d_str, wk = parse_stamp_date(base)
            rows.append({
                "stratum": "A", "basin": basin, "deployment": dep,
                "z_h_m": f"{z_h:.1f}", "h_bot_m": f"{h_bot:.1f}", "iso_week": wk, "date_utc": d_str,
                "file_name": base, "gcs_object": it["name"], "size_bytes": str(int(it["size"])),
                "gcs_md5": it["md5Hash"], "h_bot_source": src,
            })

    for dep, pref, cap in STRATUM_B_PIPAN:
        add_pipan("B", dep, pref, cap)

    for dep, obj, z_h, h_bot in STRATUM_C_FILES:
        meta = get_json(BUCKET_API + "/" + urllib.parse.quote(obj, safe=""))
        base = obj.rsplit("/", 1)[-1]
        d_str, wk = parse_stamp_date(base)
        rows.append({
            "stratum": "C", "basin": "Pacific", "deployment": dep,
            "z_h_m": f"{z_h:.1f}", "h_bot_m": f"{h_bot:.1f}", "iso_week": wk, "date_utc": d_str,
            "file_name": base, "gcs_object": obj, "size_bytes": str(int(meta["size"])),
            "gcs_md5": meta["md5Hash"], "h_bot_source": "phrb_dual_10_14.5m",
        })

    out_path.parent.mkdir(parents=True, exist_ok=True)
    opener = (lambda p: gzip.open(p, "wt", encoding="utf-8", newline="")) if out_path.suffix == ".gz" else (lambda p: p.open("w", encoding="utf-8", newline=""))
    with opener(out_path) as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    counts = {s: sum(1 for r in rows if r["stratum"] == s) for s in ("A", "B", "C")}
    print(f"Wrote {len(rows)} rows to {out_path} (A={counts['A']}, B={counts['B']}, C={counts['C']})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: build_schedule.py <out_schedule.tsv>")
    build(pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parents[2])

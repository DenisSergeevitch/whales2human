#!/usr/bin/env python3
"""Build deterministic, zero-leakage blind schedule.tsv.gz and frozen blocked_dates.tsv from NOAA
GCS metadata only (zero audio read).

Excludes +-1 day around every prior repository ledger (200 kHz and 10 kHz event UTCs) PLUS all
T04 (PR #4172, commit d976ad150d) Stage-B files and decoded block_utc dates in t04_exclusions.tsv.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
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

# Prior-study 200 kHz / whale recording ledgers inside upstream/main
PRIOR_RECORDING_CSVS = [
    "experiments/deep-callers/recordings.csv",
    "experiments/deep-callers/samoa/recordings.csv",
    "experiments/who-calls-next/recordings.csv",
    "experiments/echo-tells-who/recordings.csv",
    "experiments/own-clicks/recordings.csv",
    "experiments/seabed-copy/recordings.csv",
    "experiments/distil-echoes/recordings.csv",
    "experiments/distil-echoes/pacific_calls.csv",
    "experiments/pacific-fast-start/seabed-echo.csv",
    "experiments/weber-openwhale/openwhale_5_10_even_candidates.csv",
]
STRETCH_CSVS = [
    "experiments/who-calls-next/stretches.csv",
    "experiments/who-calls-next/mended-stretches.csv",
    "experiments/who-calls-next/voices-samoa.csv",
]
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
    ("experiments/quake-silence/files.csv", "deployment", "utc"),
    ("experiments/quake-silence/files.csv", "deployment", "moment0"),
]

# Stratum A: Primary Blind deep PIPAN_200 deployments (z_h >= 690 m, 300 s continuous bursts;
# zero prior 200 kHz social-coda or dual-path IPI studies; +-1 day excluded from all 24 repo ledgers
# incl. 4 seabed-copy files on equator_a_01/tinian_a_07/wake_s_05, plus T04 PR #4172)
STRATUM_A_PIPAN = [
    ("ladd_d_03", "pifsc/audio/pipan_200/ladd_d/pipan_ladd_d_03_200/", 360),
    ("palmyra_ns_07", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_07_200/", 300),
    ("palmyra_ns_08", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_08_200/", 180),
    ("palmyra_ns_09", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_09_200/", 240),
    ("palmyra_ns_10", "pifsc/audio/pipan_200/palmyra_ns/pipan_palmyra_ns_10_200/", 240),
    ("kingman_a_01", "pifsc/audio/pipan_200/kingman_a/pipan_kingman_a_01_200/", 240),
    ("equator_a_01", "pifsc/audio/pipan_200/equator_a/pipan_equator_a_01_200/", 240),
    ("tinian_a_07", "pifsc/audio/pipan_200/tinian_a/pipan_tinian_a_07_200/", 240),
    ("wake_s_03", "pifsc/audio/pipan_200/wake_s/pipan_wake_s_03_200/", 200),
    ("wake_s_05", "pifsc/audio/pipan_200/wake_s/pipan_wake_s_05_200/", 200),
]

# Stratum B: Secondary Blind deep PIPAN_200 deployments (z_h >= 590 m, 300 s continuous bursts;
# unused dates of partially-touched deployments; +-1 day excluded from all 24 repo ledgers & T04;
# phr_a_05 & kauai_a_01 excluded due to documented <4 kHz click-like dropout fault in SOURCES.md)
STRATUM_B_PIPAN = [
    ("howland_a_01", "pifsc/audio/pipan_200/howland_a/pipan_howland_a_01_200/", 300),
    ("phr_b_08", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_08_200/", 240),
    ("phr_b_09", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_09_200/", 240),
    ("phr_b_10", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_10_200/", 200),
    ("phr_b_11", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_11_200/", 300),
    ("phr_b_12", "pifsc/audio/pipan_200/phr_b/pipan_phr_b_12_200/", 300),
    ("phr_a_01", "pifsc/audio/pipan_200/phr_a/pipan_phr_a_01_200/", 240),
    ("saipan_a_03", "pifsc/audio/pipan_200/saipan_a/pipan_saipan_a_03_200/", 300),
    ("saipan_a_05", "pifsc/audio/pipan_200/saipan_a/pipan_saipan_a_05_200/", 240),
]

SCHEDULED_DEPS = {d for d, _, _ in STRATUM_A_PIPAN} | {d for d, _, _ in STRATUM_B_PIPAN}

FIELDS = [
    "stratum", "basin", "deployment", "z_h_m", "h_bot_m", "iso_week", "date_utc",
    "file_name", "gcs_object", "size_bytes", "gcs_md5", "h_bot_source",
]


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-b201-schedule/1.0"})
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


def fetch_depth_meta(dep_prefix: str, dep_name: str) -> tuple[float, float, str]:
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
    if raw_bot in (None, ""):
        raise RuntimeError(f"Missing DEPLOY_BOTTOM_DEPTH in {meta_items[0]['name']}")
    h_bot = abs(float(raw_bot)) - z_h
    if not (1.0 <= h_bot <= 50.0):
        raise RuntimeError(f"Unexpected h_bot={h_bot} in {meta_items[0]['name']}")
    return z_h, h_bot, "metadata_json"


def norm_dep_from_name(raw_name: str) -> str:
    """Normalize PIPAN filenames or recorder/deployment IDs."""
    base = raw_name.rsplit("/", 1)[-1].lower()
    if base.startswith("pipan_"):
        base = base[6:]
    m = re.match(
        r"^(amsam_a|cross_a|equator_a|howland_a|kingman_a|palmyra_ns|palmyra_wt|tinian_a|wake_s|ladd_d|ladd_s|phr_a|phr_b|kauai_a|saipan_a|hawaii_k)_(\d{2})",
        base,
    )
    if m:
        return f"{m.group(1)}_{m.group(2)}"
    m_laddsm = re.match(r"^laddsm_([ds])_(\d{2})(?:$|_)", base)
    if m_laddsm:
        return f"ladd_{m_laddsm.group(1)}_{m_laddsm.group(2)}"
    short_map = {
        "amsam": "amsam_a",
        "crosssm": "cross_a",
        "cross": "cross_a",
        "equator": "equator_a",
        "hawaii": "hawaii_k",
        "howland": "howland_a",
        "kingman": "kingman_a",
        "kauai": "kauai_a",
        "saipan": "saipan_a",
        "tinian": "tinian_a",
        "wake": "wake_s",
        "ladd": "ladd_d",
    }
    m2 = re.match(r"^(amsam|crosssm|cross|equator|hawaii|howland|kingman|kauai|saipan|tinian|wake|ladd)_(\d{2})(?:$|_)", base)
    if m2:
        return f"{short_map[m2.group(1)]}_{m2.group(2)}"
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


def load_prior_exclusions(
    repo_root: pathlib.Path,
    t04_excl_path: pathlib.Path | None = None,
) -> tuple[set[str], dict[str, set[str]], set[str]]:
    """Load +-1 day blocked dates and exact filenames across ALL 24 upstream ledgers AND T04 PR #4172."""
    used_basenames: set[str] = set()
    blocked_dates: dict[str, set[str]] = {}
    bg_objects: set[str] = set()

    def _block(dep: str, date_str: str) -> None:
        if not dep or not date_str:
            return
        d0 = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        s = blocked_dates.setdefault(dep, set())
        for delta in (-1, 0, 1):
            s.add((d0 + timedelta(days=delta)).strftime("%Y-%m-%d"))

    for rel in PRIOR_RECORDING_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing prior overlap ledger: {path}")
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                dep = norm_dep_from_name(row.get("deployment", "").strip())
                fn = (row.get("file", "") or row.get("recording", "")).strip()
                if not fn:
                    continue
                base = fn.rsplit("/", 1)[-1]
                used_basenames.add(base)
                norm_d = dep or norm_dep_from_name(base)
                if norm_d and STAMP_RE.search(base):
                    d_str, _ = parse_stamp_date(base)
                    _block(norm_d, d_str)

    for rel in STRETCH_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing stretches overlap ledger: {path}")
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                dep = norm_dep_from_name(row.get("deployment", "").strip())
                stamp = row.get("file", "").strip()
                if dep and len(stamp) >= 8 and stamp[:8].isdigit():
                    _block(dep, f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}")

    for rel in PIPAN10_OVERLAP_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing PIPAN-10 overlap ledger: {path}")
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                fn = (row.get("file", "") or row.get("name", "") or row.get("recording", "")).strip()
                if not fn:
                    continue
                dep = norm_dep_from_name(row.get("deployment", "").strip()) or norm_dep_from_name(row.get("recorder", "").strip()) or norm_dep_from_name(fn)
                if dep and STAMP_RE.search(fn):
                    d_str, _ = parse_stamp_date(fn)
                    _block(dep, d_str)

    for rel, dep_col, utc_col in PIPAN10_EVENT_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing PIPAN-10 event ledger: {path}")
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                dep = norm_dep_from_name(row.get(dep_col, "").strip())
                if not dep:
                    continue
                d_str = _parse_event_utc_date(row.get(utc_col, ""))
                if d_str:
                    _block(dep, d_str)

    for rel in BACKGROUND_FILES_CSVS:
        path = repo_root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing background-files overlap ledger: {path}")
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                obj = row.get("object", "").strip()
                if obj:
                    bg_objects.add(obj)
                    base = obj.rsplit("/", 1)[-1]
                    used_basenames.add(base)
                    dep = norm_dep_from_name(base)
                    d_str = _parse_event_utc_date(row.get("date", ""))
                    if dep and d_str:
                        _block(dep, d_str)

    t04_path = t04_excl_path if t04_excl_path is not None else (pathlib.Path(__file__).resolve().parent / "t04_exclusions.tsv")
    if not t04_path.is_file():
        raise RuntimeError(f"Missing T04 PR #4172 exclusion manifest: {t04_path}")
    with t04_path.open(encoding="utf-8", newline="") as f:
        t04_rows = list(csv.DictReader(f, delimiter="\t"))
    if not t04_rows:
        raise RuntimeError(f"Empty T04 exclusion manifest: {t04_path}")
    for row in t04_rows:
        dep = norm_dep_from_name(row.get("deployment", "").strip()) or row.get("deployment", "").strip()
        d_str = row.get("date_utc", "").strip()
        fn = row.get("file_name", "").strip()
        if fn:
            used_basenames.add(fn)
        if dep and d_str:
            _block(dep, d_str)

    return used_basenames, blocked_dates, bg_objects


def write_blocked_dates(path: pathlib.Path, blocked_dates: dict[str, set[str]], deps: set[str] | None = None) -> int:
    """Write deterministic frozen blocked_dates.tsv consumed by pipeline.py, score.py, and check.py."""
    rows = []
    for dep in sorted(blocked_dates):
        if deps is not None and dep not in deps:
            continue
        for d_str in sorted(blocked_dates[dep]):
            rows.append({"deployment": dep, "date_utc": d_str})
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["deployment", "date_utc"], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def build(out_path: pathlib.Path, repo_root: pathlib.Path, blocked_out: pathlib.Path | None = None) -> None:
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
            if it["name"] in bg_objects or base in used_basenames or d_str in blocked_dates.get(dep, set()):
                skipped_overlap += 1
                continue
            kept.append((it, base, d_str, wk))
        chosen = evenly_spaced(kept, cap)
        n_dates = len({d_str for _, _, d_str, _ in chosen})
        print(
            f"[Stratum {stratum}] {dep:15s} z_h={z_h:6.1f} h_bot={h_bot:4.1f} ({src:18s}) "
            f"total={len(flacs):5d} bad_ts={skipped_bad_ts} excl={skipped_overlap:4d} elig={len(kept):5d} sel={len(chosen):3d} ({n_dates:3d}d)",
            flush=True,
        )
        for it, base, d_str, wk in chosen:
            rows.append({
                "stratum": stratum,
                "basin": "Pacific",
                "deployment": dep,
                "z_h_m": f"{z_h:.1f}",
                "h_bot_m": f"{h_bot:.1f}",
                "iso_week": wk,
                "date_utc": d_str,
                "file_name": base,
                "gcs_object": it["name"],
                "size_bytes": str(int(it["size"])),
                "gcs_md5": it["md5Hash"],
                "h_bot_source": src,
            })

    for dep, pref, cap in STRATUM_A_PIPAN:
        add_pipan("A", dep, pref, cap)
    for dep, pref, cap in STRATUM_B_PIPAN:
        add_pipan("B", dep, pref, cap)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    raw_bytes = buf.getvalue().encode("utf-8")
    raw_sha = hashlib.sha256(raw_bytes).hexdigest()

    if out_path.suffix == ".gz":
        with out_path.open("wb") as raw_f:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw_f, mtime=0) as gz:
                gz.write(raw_bytes)
    else:
        out_path.write_bytes(raw_bytes)
    file_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()

    blk_path = blocked_out if blocked_out is not None else (out_path.parent / "blocked_dates.tsv")
    n_blk = write_blocked_dates(blk_path, blocked_dates, deps=SCHEDULED_DEPS)
    blk_sha = hashlib.sha256(blk_path.read_bytes()).hexdigest()

    counts = {s: sum(1 for r in rows if r["stratum"] == s) for s in ("A", "B")}
    print(f"Wrote {len(rows)} rows to {out_path} (A={counts['A']}, B={counts['B']}, raw_sha256={raw_sha}, file_sha256={file_sha})")
    print(f"Wrote {n_blk} frozen blocked (deployment, date_utc) rows to {blk_path} (sha256={blk_sha})")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage: build_schedule.py <out_schedule.tsv[.gz]> [blocked_dates.tsv]")
    blk_p = pathlib.Path(sys.argv[2]) if len(sys.argv) == 3 else None
    build(pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parents[2], blocked_out=blk_p)

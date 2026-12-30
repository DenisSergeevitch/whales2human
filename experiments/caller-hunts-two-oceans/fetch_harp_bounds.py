#!/usr/bin/env python3
"""Fetch HARP block-boundary headers (8 kB each) for all 51 Pacific SPIPAN200
windows in manifest.csv (and spot-check Gulf SRHGOM headers for absence of
a 'harp' chunk), saving derived coverage metadata to harp_coverage.csv.

Reuses the exact 'harp' chunk parser from experiments/deep-callers/rests.py.
Zero raw audio is fetched or stored.
"""
import calendar
import csv
import http.client
import json
import pathlib
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
BUCKETS = {
    "gulf": "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/",
    "pacific": "https://storage.googleapis.com/noaa-passive-bioacoustic/pifsc/audio/pipan_200/",
}


def fetch_range(url, a, b):
    u = urllib.parse.urlsplit(url)
    err = None
    for k in range(6):
        conn = None
        try:
            conn = http.client.HTTPSConnection(u.hostname, timeout=60)
            conn.request("GET", u.path, headers={"Range": f"bytes={a}-{b - 1}"})
            r = conn.getresponse()
            d = r.read()
            if r.status in (200, 206) and len(d) == b - a:
                return d
            raise OSError(f"HTTP {r.status}, {len(d)} of {b - a} bytes")
        except Exception as e:
            err = e
            time.sleep(0.5 + 1.5 * k)
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
    raise err


def parse_harp_pieces(b, fs_hz):
    """Exact parser from experiments/deep-callers/rests.py."""
    idx = b.find(b"harp")
    if idx < 0:
        return None
    i = idx + 8
    n_blk = int.from_bytes(b[i + 36 : i + 38], "little")
    out = []
    p = 0
    for k in range(i + 56, i + 56 + 32 * n_blk, 32):
        y, mo, d, h, m, s = b[k : k + 6]
        ms = int.from_bytes(b[k + 6 : k + 8], "little")
        utc = calendar.timegm((2000 + y, mo, d, h, m, s)) + ms / 1e3
        out.append((p / 2.0 / fs_hz, utc))
        p += int.from_bytes(b[k + 12 : k + 16], "little")
    out.append((p / 2.0 / fs_hz, float("nan")))
    return out


def fetch_one_pacific(row):
    url = BUCKETS["pacific"] + row["flac_path"]
    fs_hz = float(row["fs_hz"])
    ws = float(row["win_start_s"])
    we = float(row["win_end_s"])
    b = fetch_range(url, 0, 8000)
    pieces = parse_harp_pieces(b, fs_hz)
    if pieces is None:
        b = fetch_range(url, 0, 200000)
        pieces = parse_harp_pieces(b, fs_hz)
    if pieces is None:
        return {
            "encounter_6h": row["encounter_6h"],
            "encounter_2d": row["encounter_2d"],
            "deployment": row["deployment"],
            "file": row["file"],
            "win_start_s": row["win_start_s"],
            "win_end_s": row["win_end_s"],
            "has_harp": 0,
            "n_blocks": 0,
            "n_rests_file": 0,
            "n_rests_in_win": 0,
            "rest_local_s": "",
            "rest_gap_s": "",
            "max_missing_s": 0.0,
            "has_rest": 0,
            "pieces_json": "[]",
        }
    file_rests = []
    for j in range(1, len(pieces) - 1):
        dt_file = pieces[j][0] - pieces[j - 1][0]
        dt_utc = pieces[j][1] - pieces[j - 1][1]
        gap = dt_utc - dt_file
        if abs(gap) > 0.05:
            file_rests.append((pieces[j][0], gap))
    win_rests = [(t - ws, g) for t, g in file_rests if ws < t <= we]
    max_miss = max((abs(g) for _, g in win_rests), default=0.0)
    return {
        "encounter_6h": row["encounter_6h"],
        "encounter_2d": row["encounter_2d"],
        "deployment": row["deployment"],
        "file": row["file"],
        "win_start_s": row["win_start_s"],
        "win_end_s": row["win_end_s"],
        "has_harp": 1,
        "n_blocks": len(pieces) - 1,
        "n_rests_file": len(file_rests),
        "n_rests_in_win": len(win_rests),
        "rest_local_s": ";".join(f"{t:.4f}" for t, _ in win_rests),
        "rest_gap_s": ";".join(f"{g:.4f}" for _, g in win_rests),
        "max_missing_s": round(max_miss, 4),
        "has_rest": 1 if win_rests else 0,
        "pieces_json": json.dumps([[round(t, 4), None if u != u else round(u, 3)] for t, u in pieces]),
    }


def main():
    with open(HERE / "manifest.csv", encoding="utf-8") as f:
        man = list(csv.DictReader(f))
    pac = [r for r in man if r["ocean"] == "pacific"]
    gulf = [r for r in man if r["ocean"] == "gulf"]

    # Spot-check 3 Gulf Rockhopper headers
    gulf_has_harp = 0
    for r in gulf[:3]:
        b = fetch_range(BUCKETS["gulf"] + r["flac_path"], 0, 8000)
        if b.find(b"harp") >= 0:
            gulf_has_harp += 1
    print(f"Gulf spot-check (3 headers): {gulf_has_harp}/3 contain 'harp' chunk")

    with ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(fetch_one_pacific, pac))
    res.sort(key=lambda r: r["encounter_6h"])

    fields = [
        "encounter_6h", "encounter_2d", "deployment", "file",
        "win_start_s", "win_end_s", "has_harp", "n_blocks",
        "n_rests_file", "n_rests_in_win", "rest_local_s", "rest_gap_s",
        "max_missing_s", "has_rest",
    ]
    out_csv = HERE / "harp_coverage.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in res:
            w.writerow({k: r[k] for k in fields})

    n_harp = sum(r["has_harp"] for r in res)
    n_file_rest = sum(1 for r in res if r["n_rests_file"] > 0)
    n_win_rest = sum(r["has_rest"] for r in res)
    print(f"Pacific headers: {len(res)} total, {n_harp} with 'harp' chunk, {n_file_rest} files with rests, {n_win_rest} windows with rests inside [ws, we]")
    for r in res:
        if r["has_rest"]:
            print(f"  REST IN WIN: {r['encounter_6h']} {r['deployment']} {r['file']} [{r['win_start_s']}, {r['win_end_s']}] local={r['rest_local_s']} gap_s={r['rest_gap_s']}")


if __name__ == "__main__":
    main()

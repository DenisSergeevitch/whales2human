#!/usr/bin/env python3
"""Build the frozen bout-only manifest for T-kalman-slow-click-3d (S-AEONL 2022+2024).

Pure Python standard library.
STRICT CAUSALITY & ANTI-PEEKING:
- Reads ONLY bouts.csv, recordings.csv, sha256.csv, and array.json.
- NEVER reads listeners.csv or any 2022/2024 audio.
- Verifies every pinned SHA-256 before writing manifest.csv and manifest_pin.txt.
"""
import csv
import hashlib
import os
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

PINS = {
    "experiments/slow-listeners/2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "experiments/slow-listeners/2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "experiments/slow-listeners/2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "experiments/slow-listeners/2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
    "experiments/slow-listeners/sha256.csv": "4647af2fae44f05e04865f53831bd24008cd661a8fb8f6930593e328e3438468",
    "experiments/slow-listeners/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
}

QUIET_S = 90.0
MIN_PRE_S = 65.0
MIN_POST_S = 65.0
SLICE_PRE_S = 60.0
SLICE_DUR_S = 125.0


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_pins():
    for rel, expected in PINS.items():
        path = os.path.join(REPO, rel)
        got = sha256_file(path)
        if got != expected:
            raise RuntimeError(f"SHA-256 mismatch for {rel}: got {got}, expected {expected}")


def iso_week_from_rec(rec):
    # AMAR511.20220202T010110Z -> 2022-W05
    stamp = rec.split(".")[1]
    dt = datetime.strptime(stamp[:8], "%Y%m%d")
    iso_yr, iso_wk, _ = dt.isocalendar()
    return f"{iso_yr}-W{iso_wk:02d}"


def main():
    verify_pins()

    sha_map = {}
    with open(os.path.join(REPO, "experiments/slow-listeners/sha256.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sha_map[r["recording"]] = (r["file"], int(r["bytes"]), r["sha256"])

    rows = []
    counts = defaultdict(int)
    recs_seen = defaultdict(set)
    weeks_seen = set()

    for season in ("2022", "2024"):
        recs_len = {}
        with open(os.path.join(REPO, f"experiments/slow-listeners/{season}-recordings.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                recs_len[r["recording"]] = int(r["seconds"])

        bouts_by_rec = defaultdict(list)
        with open(os.path.join(REPO, f"experiments/slow-listeners/{season}-bouts.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                bouts_by_rec[r["recording"]].append(
                    (
                        float(r["begin"]),
                        float(r["end"]),
                        float(r["bearing"]),
                        int(r["clicks"]),
                        float(r["scatter"]),
                    )
                )

        for rec in sorted(bouts_by_rec.keys()):
            if rec not in sha_map:
                continue
            sec = recs_len.get(rec, 0)
            bs = sorted(bouts_by_rec[rec])
            gcs_path, fbytes, fsha = sha_map[rec]
            iso_wk = iso_week_from_rec(rec)

            elig_bouts = []
            last_t = -1e9
            for t0, t1, bb, ncl, scat in bs:
                if t0 - last_t < QUIET_S:
                    continue
                last_t = t0
                if t0 >= MIN_PRE_S and (sec - t0) >= MIN_POST_S:
                    elig_bouts.append((t0, t1, bb, ncl, scat))

            if not elig_bouts:
                continue

            recs_seen[season].add(rec)
            weeks_seen.add(iso_wk)

            for k, (t0, t1, bb, ncl, scat) in enumerate(elig_bouts):
                row_id = f"{season}_{rec}_BOUT_{k:02d}"
                rows.append({
                    "row_id": row_id,
                    "season": season,
                    "recording": rec,
                    "iso_week": iso_wk,
                    "kind": "BOUT",
                    "t_anchor": f"{t0:.2f}",
                    "caller_az": f"{bb:.2f}",
                    "bout_clicks": str(ncl),
                    "bout_scatter": f"{scat:.4f}",
                    "slice_start": f"{t0 - SLICE_PRE_S:.2f}",
                    "slice_dur": f"{SLICE_DUR_S:.2f}",
                    "gcs_path": gcs_path,
                    "file_bytes": str(fbytes),
                    "file_sha256": fsha,
                })
                counts[(season, "BOUT")] += 1

            # Select up to 1 strictly disjoint within-recording control window
            # whose [tc-60, tc+60] has ZERO overlap with any bout [b0-5, b1+60].
            cands = []
            for tc in range(int(MIN_PRE_S), sec - int(MIN_POST_S) + 1, 10):
                ok = True
                for b0, b1, *_ in bs:
                    if not (tc + 60.0 < b0 - 5.0 or tc - 60.0 > b1 + 60.0):
                        ok = False
                        break
                if ok:
                    cands.append(float(tc))
            if cands:
                tc_mid = cands[len(cands) // 2]
                ref_az = elig_bouts[0][2]
                row_id = f"{season}_{rec}_CTRL_00"
                rows.append({
                    "row_id": row_id,
                    "season": season,
                    "recording": rec,
                    "iso_week": iso_wk,
                    "kind": "CTRL",
                    "t_anchor": f"{tc_mid:.2f}",
                    "caller_az": f"{ref_az:.2f}",
                    "bout_clicks": "0",
                    "bout_scatter": "nan",
                    "slice_start": f"{tc_mid - SLICE_PRE_S:.2f}",
                    "slice_dur": f"{SLICE_DUR_S:.2f}",
                    "gcs_path": gcs_path,
                    "file_bytes": str(fbytes),
                    "file_sha256": fsha,
                })
                counts[(season, "CTRL")] += 1

    out_csv = os.path.join(HERE, "manifest.csv")
    fields = [
        "row_id", "season", "recording", "iso_week", "kind", "t_anchor",
        "caller_az", "bout_clicks", "bout_scatter", "slice_start", "slice_dur",
        "gcs_path", "file_bytes", "file_sha256",
    ]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    m_sha = sha256_file(out_csv)
    with open(os.path.join(HERE, "manifest_pin.txt"), "w", encoding="utf-8") as f:
        f.write(f"{m_sha}  manifest.csv\n")

    n_bout = counts[("2022", "BOUT")] + counts[("2024", "BOUT")]
    n_ctrl = counts[("2022", "CTRL")] + counts[("2024", "CTRL")]
    print(f"Wrote {out_csv} ({len(rows)} rows, SHA-256={m_sha})")
    print(f"  2022: BOUT={counts[('2022','BOUT')]}, CTRL={counts[('2022','CTRL')]}, recs={len(recs_seen['2022'])}")
    print(f"  2024: BOUT={counts[('2024','BOUT')]}, CTRL={counts[('2024','CTRL')]}, recs={len(recs_seen['2024'])}")
    print(f"  TOTAL: BOUT={n_bout}, CTRL={n_ctrl}, ISO weeks={len(weeks_seen)}")


if __name__ == "__main__":
    main()

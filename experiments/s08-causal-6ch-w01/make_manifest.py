#!/usr/bin/env python3
"""Build strictly disjoint DEV / Stratum A / Stratum B manifests for S08 6-ch causal W01 test.

Joins existing metadata only (zero audio downloaded, zero outcomes inspected):
- experiments/hawaii-codas-encounters.csv
- experiments/hawaii-codas-minutes.csv
- experiments/hawaii-coda-effect-minutes.txt (MD5 + GCS path)

Selection rule (metadata-only, pre-outcome):
- DEV: field_encounter == 1706-58, date == 20170719 (top click-dense contiguous blocks)
- Stratum A (Primary Confirmatory): all 14 field_encounters with ZERO overlap with T-1564
  dates or field_encounters AND zero overlap with 1706-58.
- Stratum B (Secondary Expansion): 5 field_encounters with ZERO date and file overlap with T-1564.
- Active minute filter: clicks >= 20, expanded by ±1 flanking consecutive minute within the
  same encounter (if available) so no train is cut at a 60 s file boundary.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent

STRATUM_A_ENCS = {
    "1706-39", "1706-77", "1706-83", "1706-140", "1706-162",
    "1706-172", "1706-174", "1706-176", "1706-271",
    "1705-175", "1705-235", "1705-337", "1705-392", "1705-420",
}

STRATUM_B_ENCS = {
    "1706-121", "1705-304", "1706-285", "1706-41", "1706-187",
}

MIN_CLICKS = 20
MAX_GAP_S = 62.0  # strictly contiguous 1-min files (start diff ~60 s)


def load_t1564_files_and_dates() -> tuple[set[str], set[str]]:
    src = (EXP / "blind_audio_w01.py").read_text(encoding="utf-8")
    files = set(re.findall(r"170[56]_\d{8}_\d{6}_\d+\.flac", src))
    dates = {re.search(r"2017\d{4}", fn).group(0) for fn in files}
    return files, dates


def main() -> None:
    t1564_files, t1564_dates = load_t1564_files_and_dates()

    # Load encounter geometry table
    enc_map: dict[str, dict[str, str]] = {}
    with (EXP / "hawaii-codas-encounters.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            enc_map[row["encounter"]] = row

    # Load MD5 + GCS relative path table
    md5_map: dict[str, tuple[str, str, str]] = {}
    with (EXP / "hawaii-coda-effect-minutes.txt").open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            md5, rel_path, fe = line.split()
            stem = rel_path.split("/")[-1].removesuffix(".flac")
            md5_map[stem] = (md5, rel_path, fe)

    # Load minutes table and join
    rows: list[dict] = []
    missing_md5 = 0
    with (EXP / "hawaii-codas-minutes.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            stem = row["file"].removesuffix(".flac")
            enc_id = row["encounter"]
            e = enc_map.get(enc_id)
            if e is None:
                continue
            if stem not in md5_map:
                missing_md5 += 1
                continue
            md5, rel_path, _fe_txt = md5_map[stem]
            m = re.search(r"(2017\d{4})", stem)
            date = m.group(1)
            pair_a, pair_b = e["pair"].split()
            rows.append({
                "encounter": enc_id,
                "field_encounter": e["field_encounter"],
                "cruise": e["cruise"],
                "date": date,
                "start_s": int(row["start"]),
                "seconds": int(row["seconds"]),
                "clicks_meta": int(row["clicks"]),
                "directions_meta": int(row["directions"]),
                "pair_a": int(pair_a),
                "pair_b": int(pair_b),
                "far_c": int(e["far"]),
                "ratio": float(e["ratio"]),
                "delay_full_ms": float(e["delay_full_ms"]),
                "ahead": int(e["ahead"]),
                "wiring": e["wiring"],
                "md5": md5,
                "rel_path": rel_path,
                "gcs_path": f"dclde_2022_{e['cruise']}/audio/{rel_path.split('/')[-1]}",
                "file": rel_path.split("/")[-1],
            })

    def select_with_flanks(subset: list[dict], only_active: bool = True) -> list[dict]:
        # Group by encounter sorted by start_s
        by_enc: dict[str, list[dict]] = {}
        for r in subset:
            by_enc.setdefault(r["encounter"], []).append(r)
        selected: list[dict] = []
        for enc_id in sorted(by_enc):
            items = sorted(by_enc[enc_id], key=lambda x: x["start_s"])
            keep = [False] * len(items)
            for i, r in enumerate(items):
                if not only_active or r["clicks_meta"] >= MIN_CLICKS:
                    keep[i] = True
                    if i > 0 and (items[i]["start_s"] - items[i - 1]["start_s"]) <= MAX_GAP_S:
                        keep[i - 1] = True
                    if i + 1 < len(items) and (items[i + 1]["start_s"] - items[i]["start_s"]) <= MAX_GAP_S:
                        keep[i + 1] = True
            # Assign contiguous block IDs within encounter
            block_num = 0
            prev_start = None
            prev_enc = None
            for i, r in enumerate(items):
                if not keep[i]:
                    continue
                if prev_enc != enc_id or prev_start is None or (r["start_s"] - prev_start) > MAX_GAP_S:
                    block_num += 1
                rc = dict(r)
                rc["block_id"] = f"{enc_id}_b{block_num:03d}"
                rc["core_active"] = int(r["clicks_meta"] >= MIN_CLICKS)
                selected.append(rc)
                prev_start = r["start_s"]
                prev_enc = enc_id
        return selected

    # DEV: 1706-58, date 20170719 ONLY (exclude 20170718 from all test sets too!)
    dev_pool = [r for r in rows if r["field_encounter"] == "1706-58" and r["date"] == "20170719"]
    dev_sel = select_with_flanks(dev_pool, only_active=True)

    # Stratum A: strictly zero overlap with T-1564 dates, T-1564 field_encounters, and 1706-58
    t1564_fes = {
        r["field_encounter"] for r in rows if r["file"] in t1564_files or r["date"] in t1564_dates
    }
    stratum_a_pool = [
        r for r in rows
        if r["field_encounter"] in STRATUM_A_ENCS
        and r["date"] not in t1564_dates
        and r["date"] not in {"20170718", "20170719"}
        and r["field_encounter"] not in t1564_fes
        and r["field_encounter"] != "1706-58"
    ]
    stratum_a_sel = select_with_flanks(stratum_a_pool, only_active=True)

    # Stratum B: zero date and file overlap with T-1564 and zero overlap with DEV/Stratum A
    stratum_b_pool = [
        r for r in rows
        if r["field_encounter"] in STRATUM_B_ENCS
        and r["date"] not in t1564_dates
        and r["date"] not in {"20170718", "20170719"}
        and r["file"] not in t1564_files
    ]
    stratum_b_sel = select_with_flanks(stratum_b_pool, only_active=True)

    # Strict disjointness assertions
    dev_dates = {r["date"] for r in dev_sel} | {"20170718"}
    a_dates = {r["date"] for r in stratum_a_sel}
    b_dates = {r["date"] for r in stratum_b_sel}
    a_fes = {r["field_encounter"] for r in stratum_a_sel}
    b_fes = {r["field_encounter"] for r in stratum_b_sel}
    a_files = {r["file"] for r in stratum_a_sel}
    b_files = {r["file"] for r in stratum_b_sel}
    dev_files = {r["file"] for r in dev_sel}

    assert not (dev_dates & a_dates), f"DEV/A date overlap: {dev_dates & a_dates}"
    assert not (dev_dates & b_dates), f"DEV/B date overlap: {dev_dates & b_dates}"
    assert not (a_dates & t1564_dates), f"A/T1564 date overlap: {a_dates & t1564_dates}"
    assert not (b_dates & t1564_dates), f"B/T1564 date overlap: {b_dates & t1564_dates}"
    assert not (a_fes & t1564_fes), f"A/T1564 fe overlap: {a_fes & t1564_fes}"
    assert not (a_fes & b_fes), f"A/B fe overlap: {a_fes & b_fes}"
    assert not (a_files & b_files) and not (a_files & dev_files) and not (b_files & dev_files)
    assert not (a_files & t1564_files) and not (b_files & t1564_files)

    cols = [
        "block_id", "core_active", "encounter", "field_encounter", "cruise", "date",
        "start_s", "seconds", "clicks_meta", "directions_meta",
        "pair_a", "pair_b", "far_c", "ratio", "delay_full_ms", "ahead", "wiring",
        "md5", "rel_path", "gcs_path", "file",
    ]
    for name, data in [
        ("dev_manifest.csv", dev_sel),
        ("test_stratum_a_manifest.csv", stratum_a_sel),
        ("test_stratum_b_manifest.csv", stratum_b_sel),
    ]:
        out = HERE / name
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(data)
        blocks = len({r["block_id"] for r in data})
        fes = len({r["field_encounter"] for r in data})
        dts = len({r["date"] for r in data})
        tot_clk = sum(r["clicks_meta"] for r in data)
        core_n = sum(r["core_active"] for r in data)
        print(f"{name}: {len(data)} files ({core_n} core >=20 clk), {blocks} blocks, "
              f"{fes} field_encounters, {dts} dates, {tot_clk} meta_clicks")

    print(f"missing_md5 skipped: {missing_md5}")
    print(f"T-1564 dates ({len(t1564_dates)}): {sorted(t1564_dates)}")
    print(f"T-1564 field_encounters ({len(t1564_fes)}): {sorted(t1564_fes)}")
    print(f"Stratum A field_encounters ({len(a_fes)}): {sorted(a_fes)}")
    print(f"Stratum B field_encounters ({len(b_fes)}): {sorted(b_fes)}")
    print("DISJOINTNESS ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()

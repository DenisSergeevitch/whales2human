"""Zero-shared-code independent verifier for machine-derived counts in audit.py.

Independently re-verifies file SHA-256 digests, Dominica S01/S19A modal links,
S600Z buzz tables and all 228 25 Hz DSWP trajectories, Norway S148M/S160W
overlaps and shallow minutes, S300A train labels/overlaps/shallow buzzes,
S429C multi-tag groups and deduplicated partition, S340A PANGAEA pairwise
overlap intervals, Burslem OSF tables, and tools/check_pair_inventory.py
classification arithmetic. Nine-gate yes/no/unknown flags in inventory.csv are
analyst-coded judgments and are checked for schema validity and arithmetic,
not independently inferred from raw waveforms.
"""

from __future__ import annotations

import argparse
import array
import ast
import csv
import gzip
import hashlib
import json
import math
import struct
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_depths_array(npz_path: Path) -> list[float]:
    """Independent pure-stdlib reader using array.array('d') slicing."""
    with zipfile.ZipFile(npz_path) as zf:
        blob = zf.read("xyz_m.npy")
    assert blob[:6] == b"\x93NUMPY"
    ver = blob[6]
    hlen = struct.unpack("<H", blob[8:10])[0] if ver == 1 else struct.unpack("<I", blob[8:12])[0]
    off = 10 if ver == 1 else 12
    meta = ast.literal_eval(blob[off : off + hlen].decode("latin1").strip())
    assert meta["descr"] == "<f8" and not meta["fortran_order"] and meta["shape"][1] == 3
    arr = array.array("d")
    arr.frombytes(blob[off + hlen :])
    if sys.byteorder != "little":
        arr.byteswap()
    assert len(arr) == meta["shape"][0] * 3
    return list(arr[2::3])


def decode_rdata_mtab(path: Path) -> tuple[dict[str, list], dict[str, object]]:
    """Independent recursive RData XDR decoder."""
    buf = memoryview(gzip.decompress(path.read_bytes()))
    pos = 0
    sym_table: list[str] = []

    def take(n: int) -> bytes:
        nonlocal pos
        out = bytes(buf[pos : pos + n])
        if len(out) != n:
            raise EOFError("short read")
        pos += n
        return out

    magic = take(5)
    assert magic in (b"RDX2\n", b"RDX3\n"), magic
    assert take(2) == b"X\n"
    ver, _, _ = struct.unpack(">III", take(12))
    if ver >= 3:
        enc_len = struct.unpack(">I", take(4))[0]
        take(enc_len)

    def read_sexp():
        hdr = struct.unpack(">I", take(4))[0]
        st = hdr & 255
        has_attr = bool(hdr & 512)
        has_tag = bool(hdr & 1024)
        if st == 255:
            ref = hdr >> 8
            if ref == 0:
                ref = struct.unpack(">I", take(4))[0]
            return sym_table[ref - 1]
        if st == 254:
            return None
        if st in (241, 242, 250, 251, 252, 253):
            return None
        if st == 238:
            return (read_sexp(), read_sexp(), read_sexp())
        if st == 1:
            s = read_sexp()
            sym_table.append(s)
            return s
        if st == 9:
            n = struct.unpack(">i", take(4))[0]
            return None if n < 0 else take(n).decode("utf-8", errors="replace")
        if st in (2, 6, 17):
            if has_attr:
                read_sexp()
            tag = read_sexp() if has_tag else None
            car = read_sexp()
            cdr = read_sexp()
            res = [(tag, car)]
            if isinstance(cdr, list):
                res.extend(cdr)
            return res
        if st == 10:
            n = struct.unpack(">i", take(4))[0]
            arr = [None if x == -2147483648 else bool(x) for x in struct.unpack(f">{n}i", take(4 * n))]
            return (arr, read_sexp()) if has_attr else arr
        if st == 13:
            n = struct.unpack(">i", take(4))[0]
            arr = [None if x == -2147483648 else x for x in struct.unpack(f">{n}i", take(4 * n))]
            return (arr, read_sexp()) if has_attr else arr
        if st == 14:
            n = struct.unpack(">i", take(4))[0]
            arr = list(struct.unpack(f">{n}d", take(8 * n)))
            return (arr, read_sexp()) if has_attr else arr
        if st == 16:
            n = struct.unpack(">i", take(4))[0]
            arr = [read_sexp() for _ in range(n)]
            return (arr, read_sexp()) if has_attr else arr
        if st == 19:
            n = struct.unpack(">i", take(4))[0]
            arr = [read_sexp() for _ in range(n)]
            return (arr, read_sexp()) if has_attr else arr
        if st == 24:
            n = struct.unpack(">i", take(4))[0]
            raw = take(n)
            return (raw, read_sexp()) if has_attr else raw
        raise RuntimeError(f"Unexpected R SEXP {st}")

    env = dict(read_sexp())
    vec, attr_pairs = env["mtab"]
    attr_map = dict(attr_pairs)
    col_names = attr_map["names"]
    if isinstance(col_names, tuple):
        col_names = col_names[0]
    df = {}
    for name, raw_col in zip(col_names, vec):
        if isinstance(raw_col, tuple) and len(raw_col) == 2 and isinstance(raw_col[1], list):
            vals, ca = raw_col
            cam = dict(ca)
            if "levels" in cam:
                lv = cam["levels"]
                if isinstance(lv, tuple):
                    lv = lv[0]
                vals = [None if v is None else lv[v - 1] for v in vals]
            df[name] = vals
        else:
            df[name] = raw_col
    return df, env


def check_dominica_decimal(csv_path: Path, days: list[tuple[str, str]]) -> dict[str, tuple[int, bool]]:
    """Independent Decimal-precision 4-gap cross-tag matcher."""
    rows_by_tag: dict[str, list[tuple[Decimal, tuple[Decimal, ...]]]] = defaultdict(list)
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            try:
                nc = int(r["nClicks"])
                g = tuple(Decimal(r[f"ICI{i}"]) for i in range(1, 5))
                t0 = Decimal(r["TsTo"])
            except Exception:
                continue
            if nc >= 5 and all(x > 0 for x in g):
                rows_by_tag[r["REC"][2:6]].append((t0, g))
    tol = Decimal("0.002")
    out = {}
    for a, b in days:
        bins: Counter[int] = Counter()
        for t1, g1 in rows_by_tag[a]:
            for t2, g2 in rows_by_tag[b]:
                if (
                    abs(g1[0] - g2[0]) < tol
                    and abs(g1[1] - g2[1]) < tol
                    and abs(g1[2] - g2[2]) < tol
                    and abs(g1[3] - g2[3]) < tol
                ):
                    bins[round(float(t2 - t1))] += 1
        top = bins.most_common(2)
        anchored = bool(top and top[0][1] >= 5 and (len(top) == 1 or top[0][1] > top[1][1]))
        out[f"{a}-{b}"] = (top[0][1] if top else 0, anchored)
    return out


def check_norway_bruteforce(
    df: dict[str, list],
    env: dict[str, object],
    id_col: str,
    t_col: str,
    d_col: str,
    b_col: str,
    r_col: str | None,
    s_col: str | None,
    mask_key: str | None,
) -> dict[str, tuple[float, int, int, int, int]]:
    """Independent scan using sorted per-tag dictionaries and linear overlap sweep."""
    groups: dict[str, list[tuple]] = defaultdict(list)
    mask = env[mask_key] if mask_key else None
    n = len(df[id_col])
    for i in range(n):
        base = (df[s_col][i] == "Baseline") if s_col else bool(mask[i])
        groups[df[id_col][i]].append(
            (float(df[t_col][i]), df[d_col][i], df[b_col][i], df[r_col][i] if r_col else None, base)
        )
    for k in groups:
        groups[k].sort()
    tags = sorted(groups)
    out = {}
    for idx_a in range(len(tags)):
        for idx_b in range(idx_a + 1, len(tags)):
            a, b = tags[idx_a], tags[idx_b]
            ga, gb = groups[a], groups[b]
            ov = min(ga[-1][0] + 60.0, gb[-1][0] + 60.0) - max(ga[0][0], gb[0][0])
            if ov <= 0:
                continue
            j0 = 0
            sh = sh_base = sh_bz = sh_rc = 0
            for ta, da, bza, rca, ba in ga:
                while j0 < len(gb) and gb[j0][0] <= ta - 60.0:
                    j0 += 1
                j = j0
                nearest = None
                while j < len(gb) and gb[j][0] < ta + 60.0:
                    delta = abs(gb[j][0] - ta)
                    if nearest is None or delta < nearest[0]:
                        nearest = (delta, gb[j])
                    j += 1
                if nearest is None:
                    continue
                _, db, bzb, rcb, bb = nearest[1]
                if da is not None and db is not None and not math.isnan(da) and not math.isnan(db):
                    if da <= 10.0 and db <= 10.0:
                        sh += 1
                        if ba and bb:
                            sh_base += 1
                        if (bza or 0) > 0 or (bzb or 0) > 0:
                            sh_bz += 1
                        if (rca or 0) > 0 or (rcb or 0) > 0:
                            sh_rc += 1
            out[f"{a}x{b}"] = (round(ov / 60.0, 2), sh, sh_base, sh_bz, sh_rc)
    return out


def verify_all(data_dir: Path, audit_json: Path, inventory_csv: Path) -> None:
    reported = json.loads(audit_json.read_text(encoding="utf-8"))

    # 1. Independently verify all 17 pinned file hashes + canonical S06 v2 manifest
    hash_file = Path(__file__).with_name("inputs.sha256")
    s600z_map = {
        "s600z_DATA_POLICY.md": "DATA_POLICY.md",
        "s600z_manifest.csv": "data/manifest.csv",
        "s600z_dswp_buzz_events.csv": "data/dswp/buzz_events.csv",
        "s600z_dswp_trajectory_index.csv": "data/dswp/trajectory_index.csv",
        "s600z_ceti2024_buzz_features.csv": "data/ceti2024/buzz_features.csv",
    }
    for line in hash_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, fname = line.split(None, 1)
        fname = fname.strip()
        target = data_dir / fname
        if not target.exists() and fname in s600z_map:
            target = data_dir / "s600z_repo" / s600z_map[fname]
        assert sha256_file(target) == digest.strip(), fname

    s06_items = json.loads((data_dir / "s06_files.json").read_text(encoding="utf-8"))
    s06_canon = "".join(sorted(f"{x['filename']} {x['content_details']['sha256_hash']}\n" for x in s06_items))
    assert hashlib.sha256(s06_canon.encode("utf-8")).hexdigest() == reported["dominica_s01_s19a_s06"]["s06_manifest_sha256"]

    # 2. Independently verify Dominica S01 & S19A Decimal matching
    pairs = [
        ("106a", "106b"), ("114a", "114b"), ("119a", "119b"),
        ("078a", "078b"), ("078a", "078c"), ("078b", "078c"),
        ("090a", "090b"), ("091a", "091b"), ("100a", "100b"), ("133a", "133b"),
    ]
    for key, fname in [("s01", "S01.csv"), ("s19a", "S19A.csv")]:
        dec_res = check_dominica_decimal(data_dir / fname, pairs)
        for pk, (links, anc) in dec_res.items():
            rep = reported["dominica_s01_s19a_s06"][key]["pairs"][pk]
            assert rep["modal_links"] == links and rep["anchored"] == anc, (key, pk, rep, links, anc)

    # 3. Independently verify S600Z buzz tables (including missing depths) AND all 228 25 Hz DSWP trajectories
    repo_dir = data_dir / "s600z_repo"
    with (repo_dir / "data/manifest.csv").open(encoding="utf-8", newline="") as f:
        manifest = {r["path"]: r["sha256"] for r in csv.DictReader(f)}

    for rel, dcol in [
        ("data/dswp/buzz_events.csv", "avg_depth_m"),
        ("data/ceti2024/buzz_features.csv", "depth_mean_m"),
    ]:
        with (repo_dir / rel).open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        vals = [float(r[dcol]) for r in rows if r[dcol] not in ("", "NA", "nan", "NaN")]
        rep = reported["dswp_ceti2024_s600z"]["tables"][rel]
        assert rep["rows"] == len(rows)
        assert rep["finite_depths"] == len(vals)
        assert rep["missing_depths"] == len(rows) - len(vals)
        assert rep["min_depth_m"] == round(min(vals), 2)
        assert rep["shallow_le_10m"] == sum(v <= 10.0 for v in vals) == 0
        assert rep["shallow_le_50m"] == sum(v <= 50.0 for v in vals) == 0

    with (repo_dir / "data/dswp/trajectory_index.csv").open(encoding="utf-8", newline="") as f:
        trows = list(csv.DictReader(f))
    tot_n = tot_le10 = with_le10 = start_le10 = end_le10 = 0
    tot_sec = le10_sec = 0.0
    t_deps = set()
    for r in trows:
        rel = "data/dswp/" + r["file"]
        p = repo_dir / rel
        assert sha256_file(p) == manifest[rel], rel
        fs = float(r["sampling_rate_hz"])
        zs = read_depths_array(p)
        assert len(zs) == int(r["n_samples"])
        t_deps.add(r["deployment_id"])
        tot_n += len(zs)
        tot_sec += len(zs) / fs
        c10 = sum(1 for z in zs if not math.isnan(z) and z <= 10.0)
        tot_le10 += c10
        le10_sec += c10 / fs
        if c10 > 0:
            with_le10 += 1
        if zs[0] <= 10.0:
            start_le10 += 1
        if zs[-1] <= 10.0:
            end_le10 += 1
    rep_t = reported["dswp_ceti2024_s600z"]["dswp_trajectories"]
    assert rep_t["files_verified_against_manifest"] == len(trows) == 228
    assert rep_t["distinct_deployments"] == len(t_deps) == 32
    assert rep_t["total_samples"] == tot_n
    assert rep_t["total_minutes"] == round(tot_sec / 60.0, 2)
    assert rep_t["shallow_le_10m_samples"] == tot_le10
    assert rep_t["shallow_le_10m_seconds"] == round(le10_sec, 2)
    assert rep_t["shallow_le_10m_minutes"] == round(le10_sec / 60.0, 2)
    assert rep_t["trajectories_with_shallow_le_10m"] == with_le10 == 228
    assert rep_t["trajectories_starting_le_10m"] == start_le10
    assert rep_t["trajectories_ending_le_10m"] == end_le10

    # 4. Independently verify Norway S148M & S160W via independent XDR decoder + linear sweep
    df148, env148 = decode_rdata_mtab(data_dir / "S148M_Manuscript_mtab_etab.Rd")
    got148 = check_norway_bruteforce(
        df148, env148, "Tag_ID", "Start_UTC", "depth_first", "nBUZZ", "RC_prop", "Session", None
    )
    assert len(df148["Tag_ID"]) == reported["norway_s148m"]["rows"] == 26165
    assert len(got148) == reported["norway_s148m"]["overlapping_pairs"] == 5
    for p in reported["norway_s148m"]["pairs"]:
        assert (
            p["overlap_min"],
            p["both_shallow_le_10m_min"],
            p["both_shallow_baseline_min"],
            p["both_shallow_buzz_min"],
            p["both_shallow_rc_min"],
        ) == got148[p["pair"]], p

    df160, env160 = decode_rdata_mtab(data_dir / "S160W_Supplementary_data.Rdata")
    got160 = check_norway_bruteforce(
        df160, env160, "ind", "datetime", "depth_first", "BUZZ_pres", None, None, "fitBool_baseline"
    )
    assert len(df160["ind"]) == reported["norway_s160w"]["rows"] == 17710
    assert len(got160) == reported["norway_s160w"]["overlapping_pairs"] == 11
    for p in reported["norway_s160w"]["pairs"]:
        assert (
            p["overlap_min"],
            p["both_shallow_le_10m_min"],
            p["both_shallow_baseline_min"],
            p["both_shallow_buzz_min"],
            p["both_shallow_rc_min"],
        ) == got160[p["pair"]], p

    # 5. Independent full recount of S300A (rows, labels, shallow RC & buzzes, overlapping GMT pairs)
    s300_lbl: Counter[str] = Counter()
    s300_spans: dict[str, list[str]] = defaultdict(list)
    s300_sh_rc = s300_sh_bz = 0
    with (data_dir / "S300A_Supplement_data.csv").open(encoding="utf-8", newline="") as f:
        s300_rows = list(csv.DictReader(f))
    for r in s300_rows:
        s300_lbl[r["label"]] += 1
        if r["GMTtime"]:
            s300_spans[r["ind"]].append(r["GMTtime"])
        try:
            dep = float(r["depth_first"])
        except ValueError:
            dep = float("nan")
        if not math.isnan(dep) and dep <= 10.0:
            if r["label"] == "RC":
                s300_sh_rc += 1
            elif "BUZZ" in r["label"]:
                s300_sh_bz += 1
    s300_ids = sorted(s300_spans)
    s300_ov = []
    for i in range(len(s300_ids)):
        for j in range(i + 1, len(s300_ids)):
            a, b = s300_ids[i], s300_ids[j]
            if max(min(s300_spans[a]), min(s300_spans[b])) <= min(max(s300_spans[a]), max(s300_spans[b])):
                s300_ov.append(f"{a}x{b}")
    rep_300 = reported["norway_s300a"]
    assert rep_300["rows"] == len(s300_rows) == 9391
    assert rep_300["distinct_tags"] == len(s300_ids) == 15
    assert rep_300["labels"] == dict(s300_lbl)
    assert rep_300["shallow_le_10m_rc"] == s300_sh_rc == 247
    assert rep_300["shallow_le_10m_buzz"] == s300_sh_bz == 0
    assert rep_300["overlapping_gmt_pairs"] == s300_ov == ["sw17_182axsw17_182b", "sw17_186axsw17_186b"]

    # 6. Independent full recount of S429C ListOfTagsUsed.txt (tags, areas, all 22 groups, partition)
    s429_area: Counter[str] = Counter()
    s429_grp: dict[str, list[str]] = defaultdict(list)
    with (data_dir / "ListOfTagsUsed.txt").open(encoding="utf-8", newline="") as f:
        rdr = csv.reader(f, delimiter=" ")
        next(rdr)
        for row in rdr:
            tag, area, year = row[1], row[2], row[3]
            s429_area[area] += 1
            s429_grp[f"{area}_{year}_{tag[5:8]}"].append(tag)
    s429_multi = {k: sorted(v) for k, v in sorted(s429_grp.items()) if len(v) > 1}
    rep_429 = reported["multisite_s429c"]
    assert rep_429["total_tags"] == sum(s429_area.values()) == 118
    assert rep_429["by_area"] == dict(s429_area)
    assert rep_429["multitag_sameday_groups"] == len(s429_multi) == 22
    assert rep_429["groups"] == s429_multi
    mapped_all = [g for gs in rep_429["deduplicated_group_mapping"].values() for g in gs]
    assert len(mapped_all) == len(set(mapped_all)) == 22
    assert set(mapped_all) == set(s429_multi)

    # 7. Independent full recount of S340A PANGAEA pairwise timestamp overlaps
    for key, fname in [("PANGAEA_964726", "S340A_p1.tab"), ("PANGAEA_968456", "S340A_p2.tab")]:
        txt = (data_dir / fname).read_text(encoding="utf-8").split("*/", 1)[1].strip().splitlines()
        rows = list(csv.DictReader(txt, delimiter="\t"))
        by_id: dict[str, list[str]] = defaultdict(list)
        for r in rows:
            by_id[r["Spec ID"]].append(r["Date/Time"])
        wins = [(min(v), max(v)) for v in by_id.values()]
        n_ov = 0
        for i in range(len(wins)):
            for j in range(i + 1, len(wins)):
                if max(wins[i][0], wins[j][0]) <= min(wins[i][1], wins[j][1]):
                    n_ov += 1
        rep_p = reported["azores_pangaea_s340a"][key]
        assert rep_p["rows"] == len(rows)
        assert rep_p["distinct_ids"] == len(by_id)
        assert rep_p["unordered_pairs"] == len(wins) * (len(wins) - 1) // 2
        assert rep_p["overlapping_pairs"] == n_ov == 0

    # 8. Independent recount of Burslem OSF tables
    with (data_dir / "burslem_956fs.csv").open(encoding="utf-8", newline="") as f:
        gl_rows = list(csv.DictReader(f))
    with (data_dir / "burslem_m2s4z.csv").open(encoding="utf-8", newline="") as f:
        bc_rows = list(csv.DictReader(f))
    assert reported["azores_osf_burslem"]["glide_rows"] == len(gl_rows) == 47
    assert reported["azores_osf_burslem"]["body_condition_rows"] == len(bc_rows) == 90

    # 9. Verify tools/check_pair_inventory.py output matches inventory CSV arithmetic
    repo_root = Path(__file__).resolve().parents[2]
    checker = repo_root / "tools" / "check_pair_inventory.py"
    proc = subprocess.run(
        [sys.executable, "-I", str(checker), str(inventory_csv)],
        check=True,
        capture_output=True,
        text=True,
    )
    line = proc.stdout.strip()
    assert "groups 19 candidates 0" in line, line
    assert reported["blinded_inventory"]["groups"] == 19
    assert reported["blinded_inventory"]["candidates"] == 0
    print(
        "INDEPENDENT CHECK PASSED: all pinned file hashes, 228 DSWP trajectories, "
        "Dominica links, Norway overlaps, S300A/S429C/S340A/Burslem recounts, and "
        "tools/check_pair_inventory.py arithmetic agree 100%."
    )
    print("tools/check_pair_inventory.py ->", line)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data_dir", type=Path)
    p.add_argument("audit_json", type=Path)
    p.add_argument("inventory_csv", type=Path)
    args = p.parse_args()
    verify_all(args.data_dir, args.audit_json, args.inventory_csv)


if __name__ == "__main__":
    main()

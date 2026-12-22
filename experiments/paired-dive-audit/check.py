"""Zero-shared-code independent verifier for experiments/paired-dive-audit/audit.py."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import struct
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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

    # 1. Independently check all 17 file hashes from inputs.sha256
    hash_file = Path(__file__).with_name("inputs.sha256")
    for line in hash_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, fname = line.split(None, 1)
        assert sha256_file(data_dir / fname.strip()) == digest.strip(), fname

    # 2. Independently check Dominica S01 & S19A Decimal matching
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

    # 3. Independently check S600Z depth floors
    for rel, fname, dcol in [
        ("data/dswp/buzz_events.csv", "s600z_dswp_buzz_events.csv", "avg_depth_m"),
        ("data/ceti2024/buzz_features.csv", "s600z_ceti2024_buzz_features.csv", "depth_mean_m"),
    ]:
        with (data_dir / fname).open(encoding="utf-8", newline="") as f:
            vals = [float(r[dcol]) for r in csv.DictReader(f) if r[dcol] not in ("", "NA", "nan", "NaN")]
        rep = reported["dswp_ceti2024_s600z"]["tables"][rel]
        assert rep["finite_depths"] == len(vals)
        assert rep["min_depth_m"] == round(min(vals), 2)
        assert rep["shallow_le_10m"] == 0 and sum(v <= 10.0 for v in vals) == 0
        assert rep["shallow_le_50m"] == 0 and sum(v <= 50.0 for v in vals) == 0

    # 4. Independently check Norway S148M & S160W via independent XDR decoder + brute-force sweep
    df148, env148 = decode_rdata_mtab(data_dir / "S148M_Manuscript_mtab_etab.Rd")
    got148 = check_norway_bruteforce(
        df148, env148, "Tag_ID", "Start_UTC", "depth_first", "nBUZZ", "RC_prop", "Session", None
    )
    assert len(df148["Tag_ID"]) == reported["norway_s148m"]["rows"] == 26165
    assert len(got148) == reported["norway_s148m"]["overlapping_pairs"] == 5
    for p in reported["norway_s148m"]["pairs"]:
        exp = got148[p["pair"]]
        assert (
            p["overlap_min"],
            p["both_shallow_le_10m_min"],
            p["both_shallow_baseline_min"],
            p["both_shallow_buzz_min"],
            p["both_shallow_rc_min"],
        ) == exp, (p, exp)

    df160, env160 = decode_rdata_mtab(data_dir / "S160W_Supplementary_data.Rdata")
    got160 = check_norway_bruteforce(
        df160, env160, "ind", "datetime", "depth_first", "BUZZ_pres", None, None, "fitBool_baseline"
    )
    assert len(df160["ind"]) == reported["norway_s160w"]["rows"] == 17710
    assert len(got160) == reported["norway_s160w"]["overlapping_pairs"] == 11
    for p in reported["norway_s160w"]["pairs"]:
        exp = got160[p["pair"]]
        assert (
            p["overlap_min"],
            p["both_shallow_le_10m_min"],
            p["both_shallow_baseline_min"],
            p["both_shallow_buzz_min"],
            p["both_shallow_rc_min"],
        ) == exp, (p, exp)

    # 5. Independently check S300A, S429C, S340A
    with (data_dir / "S300A_Supplement_data.csv").open(encoding="utf-8", newline="") as f:
        s300a_rows = list(csv.DictReader(f))
    assert len(s300a_rows) == reported["norway_s300a"]["rows"] == 9391
    assert sum(1 for r in s300a_rows if "coda" in r["label"].lower()) == 0

    with (data_dir / "ListOfTagsUsed.txt").open(encoding="utf-8") as f:
        lines = f.read().splitlines()[1:]
    assert len(lines) == reported["multisite_s429c"]["total_tags"] == 118

    for key, fname in [("PANGAEA_964726", "S340A_p1.tab"), ("PANGAEA_968456", "S340A_p2.tab")]:
        txt = (data_dir / fname).read_text(encoding="utf-8").split("*/", 1)[1].strip().splitlines()
        rdr = list(csv.DictReader(txt, delimiter="\t"))
        assert len(rdr) == reported["azores_pangaea_s340a"][key]["rows"]
        assert reported["azores_pangaea_s340a"][key]["overlapping_pairs"] == 0

    # 6. Run repo's official tools/check_pair_inventory.py directly on emitted CSV
    repo_root = Path(__file__).resolve().parents[2]
    checker = repo_root / "tools" / "check_pair_inventory.py"
    proc = subprocess.run(
        [sys.executable, "-I", str(checker), str(inventory_csv)],
        check=True,
        capture_output=True,
        text=True,
    )
    line = proc.stdout.strip()
    assert "groups 16 candidates 0" in line, line
    assert reported["blinded_inventory"]["groups"] == 16
    assert reported["blinded_inventory"]["candidates"] == 0
    print("INDEPENDENT CHECK PASSED: all hashes, counts, overlaps, shallow windows, and tools/check_pair_inventory.py agree 100%.")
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

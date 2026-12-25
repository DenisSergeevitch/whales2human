"""T01 public multi-tag archive feasibility audit (pure stdlib, no outcomes scored)."""

from __future__ import annotations

import argparse
import ast
import bisect
import csv
import gzip
import hashlib
import json
import math
import re
import struct
import zipfile
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

S06_MANIFEST_SHA256 = (
    "769e16d8c193a5ab82d3004b9a880777e56e1402488bd10e760ad606040b0c6d"
)
DOMINICA_MULTI_DAYS = (
    "106ab",
    "114ab",
    "119ab",
    "078abc",
    "090ab",
    "091ab",
    "100ab",
    "133ab",
)
INVENTORY_FIELDS = [
    "group",
    "fresh",
    "split_checked",
    "source_verified",
    "clock_bounded",
    "both_tempos",
    "motion_a",
    "motion_b",
    "prior_coverage",
    "followup_coverage",
]
NORWAY_DOUBLE_TAGS = {("sw19_248a", "sw19_248b"), ("sw19_250a", "sw19_250b")}
S429C_GROUP_PARTITION = {
    "Dominica_2014_106": "grp_01_dom1416",
    "Dominica_2014_114": "grp_01_dom1416",
    "Dominica_2014_119": "grp_01_dom1416",
    "Dominica_2015_061": "grp_01_dom1416",
    "Dominica_2015_078": "grp_01_dom1416",
    "Dominica_2015_090": "grp_01_dom1416",
    "Dominica_2015_091": "grp_01_dom1416",
    "Dominica_2015_100": "grp_01_dom1416",
    "Dominica_2018_140": "grp_03_dom18_140",
    "Azores_2010_222": "grp_08_az2010",
    "Azores_2010_228": "grp_08_az2010",
    "Azores_2021_215": "grp_10_az21_215",
    "Mediterranean_2003_249": "grp_12_med03",
    "Mediterranean_2003_253": "grp_12_med03",
    "GoM_2002_238": "grp_13_gom0203",
    "GoM_2002_239": "grp_13_gom0203",
    "GoM_2002_240": "grp_13_gom0203",
    "GoM_2002_254": "grp_13_gom0203",
    "GoM_2003_165": "grp_13_gom0203",
    "Delaware_2003_197": "grp_14_del2003",
    "Delaware_2003_206": "grp_14_del2003",
    "Kaikoura_2013_061": "grp_15_nz2013",
}


def load_expected_hashes(path: Path) -> dict[str, str]:
    hashes = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, name = line.split(None, 1)
        hashes[name.strip()] = digest.strip()
    return hashes


def verify_file(path: Path, expected: str) -> Path:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {actual} != {expected}")
    return path


def read_npz_xyz_depths(npz_path: Path) -> tuple[int, list[float]]:
    """Read float64 (n, 3) xyz_m array from a compressed .npz without NumPy."""
    with zipfile.ZipFile(npz_path) as zf:
        raw = zf.read("xyz_m.npy")
    if raw[:6] != b"\x93NUMPY":
        raise ValueError(f"Invalid NPY magic in {npz_path.name}")
    major = raw[6]
    if major == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]
        off = 10
    elif major in (2, 3):
        hlen = struct.unpack("<I", raw[8:12])[0]
        off = 12
    else:
        raise ValueError(f"Unsupported NPY version {major} in {npz_path.name}")
    hdr = ast.literal_eval(raw[off : off + hlen].decode("latin1").strip())
    if (
        hdr.get("descr") != "<f8"
        or hdr.get("fortran_order") is not False
        or len(hdr.get("shape", ())) != 2
        or hdr["shape"][1] != 3
    ):
        raise ValueError(f"Unexpected array layout in {npz_path.name}: {hdr}")
    n = int(hdr["shape"][0])
    body = raw[off + hlen :]
    if len(body) != n * 24:
        raise ValueError(f"Byte length mismatch in {npz_path.name}")
    depths = [z for _, _, z in struct.iter_unpack("<ddd", body)]
    return n, depths


class XdrRDataReader:
    """Minimal pure-stdlib RData (RDX2/RDX3 XDR) decoder for mtab data.frames."""

    def __init__(self, payload: bytes):
        self.payload = payload
        self.pos = 0
        self.refs: list[object] = []

    def _take(self, n: int) -> bytes:
        chunk = self.payload[self.pos : self.pos + n]
        if len(chunk) != n:
            raise EOFError("Truncated RData stream")
        self.pos += n
        return chunk

    def _u32(self) -> int:
        return struct.unpack(">I", self._take(4))[0]

    def _i32(self) -> int:
        return struct.unpack(">i", self._take(4))[0]

    def read_workspace(self) -> dict[str, object]:
        magic = self._take(5)
        if magic not in (b"RDX2\n", b"RDX3\n"):
            raise ValueError(f"Unsupported RData magic: {magic!r}")
        if self._take(2) != b"X\n":
            raise ValueError("Expected XDR encoding")
        fmt_ver, _, _ = self._u32(), self._u32(), self._u32()
        if fmt_ver >= 3:
            self._take(self._u32())
        pairs = self._read_obj()
        return dict(pairs)

    def _read_obj(self):
        flags = self._u32()
        rtype = flags & 0xFF
        has_attr = (flags >> 9) & 1
        has_tag = (flags >> 10) & 1

        if rtype == 255:
            idx = (flags >> 8) or self._u32()
            return self.refs[idx - 1]
        if rtype == 254:
            return None
        if rtype in (241, 242, 250, 251, 252, 253):
            return ("SPECIAL", rtype)
        if rtype == 238:
            return ("ALTREP", self._read_obj(), self._read_obj(), self._read_obj())
        if rtype == 1:
            sym = self._read_obj()
            self.refs.append(sym)
            return sym
        if rtype == 9:
            n = self._i32()
            return None if n == -1 else self._take(n).decode("utf-8", errors="replace")
        if rtype in (2, 6, 17):
            if has_attr:
                self._read_obj()
            tag = self._read_obj() if has_tag else None
            car = self._read_obj()
            cdr = self._read_obj()
            out = [(tag, car)]
            if isinstance(cdr, list):
                out.extend(cdr)
            elif cdr is not None:
                out.append((None, cdr))
            return out
        if rtype == 10:
            n = self._i32()
            vals = [
                None if v == -2147483648 else bool(v)
                for v in struct.unpack(f">{n}i", self._take(4 * n))
            ]
            return (vals, self._read_obj()) if has_attr else vals
        if rtype == 13:
            n = self._i32()
            vals = [
                None if v == -2147483648 else v
                for v in struct.unpack(f">{n}i", self._take(4 * n))
            ]
            return (vals, self._read_obj()) if has_attr else vals
        if rtype == 14:
            n = self._i32()
            vals = list(struct.unpack(f">{n}d", self._take(8 * n)))
            return (vals, self._read_obj()) if has_attr else vals
        if rtype == 16:
            n = self._i32()
            vals = [self._read_obj() for _ in range(n)]
            return (vals, self._read_obj()) if has_attr else vals
        if rtype == 19:
            n = self._i32()
            vals = [self._read_obj() for _ in range(n)]
            return (vals, self._read_obj()) if has_attr else vals
        if rtype == 24:
            n = self._i32()
            vals = self._take(n)
            return (vals, self._read_obj()) if has_attr else vals
        raise ValueError(f"Unsupported SEXP type {rtype}")


def unpack_dataframe(obj) -> dict[str, list]:
    cols_raw, attr_list = obj
    attrs = dict(attr_list)
    names = attrs["names"]
    if isinstance(names, tuple):
        names = names[0]
    table = {}
    for col_name, col in zip(names, cols_raw):
        if isinstance(col, tuple) and len(col) == 2 and isinstance(col[1], list):
            values, cattrs = col
            ca = dict(cattrs)
            if "levels" in ca:
                levels = ca["levels"]
                if isinstance(levels, tuple):
                    levels = levels[0]
                values = [None if v is None else levels[v - 1] for v in values]
            table[col_name] = values
        else:
            table[col_name] = col
    return table


def audit_dominica_codas(data_dir: Path, hashes: dict[str, str]) -> dict:
    s06_path = data_dir / "s06_files.json"
    files = json.loads(s06_path.read_text(encoding="utf-8"))
    canon_lines = sorted(
        f"{r['filename']} {r['content_details']['sha256_hash']}\n" for r in files
    )
    canon_sha = hashlib.sha256("".join(canon_lines).encode("utf-8")).hexdigest()
    if canon_sha != S06_MANIFEST_SHA256:
        raise ValueError(f"S06 inventory digest mismatch: {canon_sha}")

    mats = sorted(r["filename"] for r in files if r["filename"].endswith(".mat"))
    wavs = sorted(r["filename"] for r in files if r["filename"].endswith(".wav"))
    wav_dates = Counter(re.search(r"__(\d{8})_", w)[1] for w in wavs)

    s06_by_day: dict[str, list[str]] = defaultdict(list)
    for m in mats:
        stem = m.split("prh")[0]
        s06_by_day[stem[:8]].append(stem)

    def link_table(csv_name: str, role_col: str, role_val: str) -> dict:
        path = verify_file(data_dir / csv_name, hashes[csv_name])
        calls: dict[str, list] = defaultdict(list)
        tag_counts: Counter[str] = Counter()
        total_rows = 0
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row_idx, row in enumerate(csv.DictReader(f), 2):
                total_rows += 1
                tag = row["REC"][2:6]
                tag_counts[tag] += 1
                try:
                    n_clicks = int(row["nClicks"])
                    gaps = tuple(float(row[f"ICI{k}"]) for k in range(1, n_clicks))
                    t0 = float(row["TsTo"])
                except (KeyError, ValueError):
                    continue
                if len(gaps) >= 4 and min(gaps[:4]) > 0:
                    calls[tag].append(
                        (row_idx, row.get(role_col) == role_val, gaps[:4], t0, sum(gaps[:4]) < 0.5)
                    )
        pair_results = {}
        anchored_pairs = 0
        for day in DOMINICA_MULTI_DAYS:
            tags = [day[:3] + suffix for suffix in day[3:]]
            for a, b in combinations(tags, 2):
                bins: dict[int, list] = defaultdict(list)
                for x, y in product(calls[a], calls[b]):
                    if all(abs(u - v) < 0.002 for u, v in zip(x[2], y[2])):
                        bins[round(y[3] - x[3])].append((x, y))
                top = Counter({k: len(v) for k, v in bins.items()}).most_common(2)
                anchored = bool(
                    top
                    and top[0][1] >= 5
                    and (len(top) == 1 or top[0][1] > top[1][1])
                )
                if anchored:
                    anchored_pairs += 1
                pair_results[f"{a}-{b}"] = {
                    "n_a": len(calls[a]),
                    "n_b": len(calls[b]),
                    "modal_offset_s": top[0][0] if top else None,
                    "modal_links": top[0][1] if top else 0,
                    "runner_up_links": top[1][1] if len(top) > 1 else 0,
                    "anchored": anchored,
                }
        unannotated_s06 = sorted(
            stem for stem in (m.split("prh")[0] for m in mats) if stem[5:] not in tag_counts
        )
        return {
            "total_rows": total_rows,
            "distinct_tags": len(tag_counts),
            "anchored_pairs": anchored_pairs,
            "unannotated_s06_tags": unannotated_s06,
            "pairs": pair_results,
        }

    return {
        "s06_manifest_sha256": canon_sha,
        "s06_mat_count": len(mats),
        "s06_wav_count": len(wavs),
        "s06_wav_dates": dict(wav_dates),
        "s06_dates_total": len(s06_by_day),
        "s06_multitag_dates": sum(len(v) > 1 for v in s06_by_day.values()),
        "s01": link_table("S01.csv", "Whale", "1"),
        "s19a": link_table("S19A.csv", "Focal", "1.0"),
    }


def _resolve_s600z_file(data_dir: Path, repo_rel: str, flat_name: str) -> Path:
    repo_candidate = data_dir / "s600z_repo" / repo_rel
    if repo_candidate.exists():
        return repo_candidate
    return data_dir / flat_name


def audit_s600z(data_dir: Path, hashes: dict[str, str]) -> dict:
    policy_path = _resolve_s600z_file(data_dir, "DATA_POLICY.md", "s600z_DATA_POLICY.md")
    verify_file(policy_path, hashes["s600z_DATA_POLICY.md"])
    mpath = _resolve_s600z_file(data_dir, "data/manifest.csv", "s600z_manifest.csv")
    verify_file(mpath, hashes["s600z_manifest.csv"])
    with mpath.open(encoding="utf-8", newline="") as f:
        mrows = {r["path"]: r["sha256"] for r in csv.DictReader(f)}

    checks = [
        ("data/dswp/buzz_events.csv", "s600z_dswp_buzz_events.csv", "deployment_id", "avg_depth_m"),
        ("data/dswp/trajectory_index.csv", "s600z_dswp_trajectory_index.csv", "deployment_id", "max_depth_m"),
        ("data/ceti2024/buzz_features.csv", "s600z_ceti2024_buzz_features.csv", "unit_id", "depth_mean_m"),
    ]
    out: dict[str, object] = {"manifest_entries": len(mrows), "tables": {}}
    for rel, fname, id_col, depth_col in checks:
        expected = mrows[rel]
        if expected != hashes[fname]:
            raise ValueError(f"Manifest vs pinned hash mismatch for {fname}")
        path = verify_file(_resolve_s600z_file(data_dir, rel, fname), expected)
        with path.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            cols = list(reader.fieldnames or [])
            rows = list(reader)
        depths = [
            float(r[depth_col])
            for r in rows
            if r[depth_col] not in ("", "NA", "nan", "NaN")
        ]
        coda_cols = [c for c in cols if "coda" in c.lower()]
        utc_cols = [c for c in cols if any(tok in c.lower() for tok in ("utc", "gmt", "datetime", "date"))]
        out["tables"][rel] = {
            "rows": len(rows),
            "distinct_ids": len({r[id_col] for r in rows}),
            "depth_col": depth_col,
            "finite_depths": len(depths),
            "missing_depths": len(rows) - len(depths),
            "min_depth_m": round(min(depths), 2),
            "max_depth_m": round(max(depths), 2),
            "shallow_le_10m": sum(d <= 10.0 for d in depths),
            "shallow_le_50m": sum(d <= 50.0 for d in depths),
            "coda_columns": coda_cols,
            "utc_columns": utc_cols,
        }

    # Audit all 228 reconstructed 25 Hz DSWP dive trajectories listed in trajectory_index.csv
    repo_dir = data_dir / "s600z_repo"
    tidx_path = _resolve_s600z_file(
        data_dir, "data/dswp/trajectory_index.csv", "s600z_dswp_trajectory_index.csv"
    )
    with tidx_path.open(encoding="utf-8", newline="") as f:
        trows = list(csv.DictReader(f))
    if not (repo_dir / "data" / "dswp" / trows[0]["file"]).exists():
        raise FileNotFoundError(
            "Missing extracted S600Z trajectories under <data_dir>/s600z_repo/data/dswp/trajectories/"
        )

    total_samples = 0
    total_sec = 0.0
    shallow_samples = 0
    shallow_sec = 0.0
    traj_with_shallow = 0
    traj_starts_shallow = 0
    traj_ends_shallow = 0
    rates: Counter[float] = Counter()
    deps: set[str] = set()
    min_z = float("inf")
    max_z = float("-inf")
    verified_hashes = 0

    for row in trows:
        rel = "data/dswp/" + row["file"]
        tpath = verify_file(repo_dir / rel, mrows[rel])
        verified_hashes += 1
        fs = float(row["sampling_rate_hz"])
        rates[fs] += 1
        deps.add(row["deployment_id"])
        n, zs = read_npz_xyz_depths(tpath)
        if n != int(row["n_samples"]):
            raise ValueError(f"Sample count mismatch for {rel}: {n} != {row['n_samples']}")
        total_samples += n
        total_sec += n / fs
        le10 = sum(1 for z in zs if not math.isnan(z) and z <= 10.0)
        shallow_samples += le10
        shallow_sec += le10 / fs
        if le10 > 0:
            traj_with_shallow += 1
        if zs[0] <= 10.0:
            traj_starts_shallow += 1
        if zs[-1] <= 10.0:
            traj_ends_shallow += 1
        mz, xz = min(zs), max(zs)
        if mz < min_z:
            min_z = mz
        if xz > max_z:
            max_z = xz

    out["dswp_trajectories"] = {
        "files_verified_against_manifest": verified_hashes,
        "distinct_deployments": len(deps),
        "sampling_rates_hz": {str(k): v for k, v in sorted(rates.items())},
        "total_samples": total_samples,
        "total_minutes": round(total_sec / 60.0, 2),
        "shallow_le_10m_samples": shallow_samples,
        "shallow_le_10m_seconds": round(shallow_sec, 2),
        "shallow_le_10m_minutes": round(shallow_sec / 60.0, 2),
        "trajectories_with_shallow_le_10m": traj_with_shallow,
        "trajectories_starting_le_10m": traj_starts_shallow,
        "trajectories_ending_le_10m": traj_ends_shallow,
        "min_depth_m": round(min_z, 4),
        "max_depth_m": round(max_z, 4),
    }
    return out


def audit_norway_minute_table(
    path: Path,
    id_col: str,
    time_col: str,
    depth_col: str,
    buzz_col: str,
    rc_col: str | None,
    session_col: str | None,
    baseline_vec_name: str | None,
) -> dict:
    payload = gzip.decompress(path.read_bytes())
    ws = XdrRDataReader(payload).read_workspace()
    mtab = unpack_dataframe(ws["mtab"])
    base_vec = ws[baseline_vec_name] if baseline_vec_name else None
    n = len(mtab[id_col])
    cols = list(mtab.keys())
    coda_cols = [c for c in cols if "coda" in c.lower()]

    by_tag: dict[str, list[tuple]] = defaultdict(list)
    for i in range(n):
        tid = mtab[id_col][i]
        t = float(mtab[time_col][i])
        dep = mtab[depth_col][i]
        bz = mtab[buzz_col][i]
        rc = mtab[rc_col][i] if rc_col else None
        is_base = (
            mtab[session_col][i] == "Baseline"
            if session_col
            else bool(base_vec[i])
        )
        by_tag[tid].append((t, dep, bz, rc, is_base))

    for tid, rows in by_tag.items():
        rows.sort(key=lambda x: x[0])
        for u, v in zip(rows, rows[1:]):
            if not math.isclose(v[0] - u[0], 60.0, rel_tol=0.0, abs_tol=1e-4):
                raise ValueError(f"Non-60s grid step on {tid}: {v[0] - u[0]}")

    overlaps = []
    for a, b in combinations(sorted(by_tag), 2):
        sa, sb = by_tag[a], by_tag[b]
        ov_s = min(sa[-1][0] + 60.0, sb[-1][0] + 60.0) - max(sa[0][0], sb[0][0])
        if ov_s <= 0:
            continue
        tb_starts = [x[0] for x in sb]
        both_sh = both_sh_base = both_sh_buzz = both_sh_rc = 0
        for ta, da, bza, rca, ba in sa:
            idx = bisect.bisect_right(tb_starts, ta - 60.0)
            best = None
            while idx < len(sb) and sb[idx][0] < ta + 60.0:
                diff = abs(sb[idx][0] - ta)
                if best is None or diff < best[0]:
                    best = (diff, sb[idx])
                idx += 1
            if best is None:
                continue
            _, db, bzb, rcb, bb = best[1]
            if (
                da is not None
                and not math.isnan(da)
                and da <= 10.0
                and db is not None
                and not math.isnan(db)
                and db <= 10.0
            ):
                both_sh += 1
                if ba and bb:
                    both_sh_base += 1
                if (bza or 0) > 0 or (bzb or 0) > 0:
                    both_sh_buzz += 1
                if (rca or 0) > 0 or (rcb or 0) > 0:
                    both_sh_rc += 1
        note = "same_animal_double_tag" if (a, b) in NORWAY_DOUBLE_TAGS else (
            "depth_sensor_failure_255d" if "sw19_255d" in (a, b) else (
                "distant_experiment_254a" if "sw19_254a" in (a, b) else "spent_distinct_pair"
            )
        )
        overlaps.append(
            {
                "pair": f"{a}x{b}",
                "overlap_min": round(ov_s / 60.0, 2),
                "both_shallow_le_10m_min": both_sh,
                "both_shallow_baseline_min": both_sh_base,
                "both_shallow_buzz_min": both_sh_buzz,
                "both_shallow_rc_min": both_sh_rc,
                "status": note,
            }
        )
    return {
        "rows": n,
        "distinct_tags": len(by_tag),
        "coda_columns": coda_cols,
        "overlapping_pairs": len(overlaps),
        "pairs": overlaps,
    }


def audit_s300a(data_dir: Path, hashes: dict[str, str]) -> dict:
    path = verify_file(
        data_dir / "S300A_Supplement_data.csv", hashes["S300A_Supplement_data.csv"]
    )
    labels: Counter[str] = Counter()
    spans: dict[str, list[str]] = defaultdict(list)
    shallow_rc = shallow_buzz = 0
    total = 0
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            total += 1
            lbl = row["label"]
            labels[lbl] += 1
            if row["GMTtime"]:
                spans[row["ind"]].append(row["GMTtime"])
            try:
                d = float(row["depth_first"])
            except ValueError:
                continue
            if d <= 10.0:
                if lbl == "RC":
                    shallow_rc += 1
                elif "BUZZ" in lbl:
                    shallow_buzz += 1
    windows = {k: (min(v), max(v)) for k, v in spans.items()}
    overlapping = [
        f"{a}x{b}"
        for a, b in combinations(sorted(windows), 2)
        if max(windows[a][0], windows[b][0]) <= min(windows[a][1], windows[b][1])
    ]
    return {
        "rows": total,
        "distinct_tags": len(windows),
        "labels": dict(labels),
        "shallow_le_10m_rc": shallow_rc,
        "shallow_le_10m_buzz": shallow_buzz,
        "overlapping_gmt_pairs": overlapping,
    }


def audit_s429c(data_dir: Path, hashes: dict[str, str]) -> dict:
    path = verify_file(data_dir / "ListOfTagsUsed.txt", hashes["ListOfTagsUsed.txt"])
    by_area: Counter[str] = Counter()
    groups: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter=" ")
        next(reader)
        for row in reader:
            tag, area, year = row[1], row[2], row[3]
            by_area[area] += 1
            groups[(area, year, tag[5:8])].append(tag)
    multi = {
        f"{area}_{year}_{day}": sorted(tags)
        for (area, year, day), tags in sorted(groups.items())
        if len(tags) > 1
    }
    if set(multi) != set(S429C_GROUP_PARTITION):
        raise ValueError("S429C group partition out of sync with ListOfTagsUsed.txt")
    by_target: dict[str, list[str]] = defaultdict(list)
    for gname, target in S429C_GROUP_PARTITION.items():
        by_target[target].append(gname)
    return {
        "total_tags": sum(by_area.values()),
        "by_area": dict(sorted(by_area.items())),
        "multitag_sameday_groups": len(multi),
        "groups": multi,
        "deduplicated_group_mapping": {k: sorted(v) for k, v in sorted(by_target.items())},
    }


def audit_s340a(data_dir: Path, hashes: dict[str, str]) -> dict:
    out = {}
    for key, fname in [("PANGAEA_964726", "S340A_p1.tab"), ("PANGAEA_968456", "S340A_p2.tab")]:
        path = verify_file(data_dir / fname, hashes[fname])
        body = path.read_text(encoding="utf-8").split("*/", 1)[1].strip()
        rows = list(csv.DictReader(body.splitlines(), delimiter="\t"))
        stamps: dict[str, set[str]] = defaultdict(set)
        for r in rows:
            stamps[r["Spec ID"]].add(r["Date/Time"])
        windows = [(min(ts), max(ts)) for ts in stamps.values()]
        shared = sum(
            max(a, c) <= min(b, d) for (a, b), (c, d) in combinations(windows, 2)
        )
        out[key] = {
            "rows": len(rows),
            "distinct_ids": len(stamps),
            "unordered_pairs": len(windows) * (len(windows) - 1) // 2,
            "overlapping_pairs": shared,
        }
    return out


def audit_burslem(data_dir: Path, hashes: dict[str, str]) -> dict:
    p_gl = verify_file(data_dir / "burslem_956fs.csv", hashes["burslem_956fs.csv"])
    p_bc = verify_file(data_dir / "burslem_m2s4z.csv", hashes["burslem_m2s4z.csv"])
    with p_gl.open(encoding="utf-8", newline="") as f:
        gl_rows = list(csv.DictReader(f))
    with p_bc.open(encoding="utf-8", newline="") as f:
        bc_rows = list(csv.DictReader(f))
    gl_ids = {r["ID"] for r in gl_rows}
    bc_ids = {r["ind"] for r in bc_rows}
    stems = ["sw21_230", "sw21_232", "sw22_201", "sw22_234"]
    pair_flags = {
        s: {
            "in_glides": [t for t in (s + "a", s + "b") if t in gl_ids],
            "in_body_condition": [t for t in (s + "a", s + "b") if t in bc_ids],
        }
        for s in stems
    }
    return {
        "glide_rows": len(gl_rows),
        "body_condition_rows": len(bc_rows),
        "sameday_label_pairs": pair_flags,
    }


def build_blinded_inventory() -> list[dict[str, str]]:
    """Build analyst-coded, deduplicated opaque-key rows for tools/check_pair_inventory.py.

    Every multi-tag deployment across S429C's 22 same-day groups is assigned to
    exactly one physical archive group (no double-counting). These flags are
    analyst judgments grounded in the machine-audited counts and repository ledger.
    """
    rows = [
        # Repository-wide freshness rule (applied uniformly to all 19 groups as of 2026-12-22):
        # fresh = "no" if any encounter or release in the group was scored in any repository PR;
        # fresh = "yes" only when zero encounters in the group were scored in any repository PR.
        # grp_01: Dominica 2014-2016 DTAGs (S01 + S19A + S06 v2 + 8 overlapping S429C groups; spent in #1/#14/#30/#502/#1227/#1272)
        ("grp_01_dom1416", "no", "yes", "unknown", "unknown", "no", "yes", "yes", "no", "yes"),
        # grp_02: Dominica 2018-04-13 vertical cable array (S06 v2 30 WAVs; spent in #43/#361/#750/#1218)
        ("grp_02_dom18arr", "no", "yes", "unknown", "yes", "unknown", "no", "no", "no", "no"),
        # grp_03: Dominica 2018-05-20 sw18_140a/b (S429C + S04; spent in #493/#516/#749/#1229; no public continuous pressure/pitch)
        ("grp_03_dom18_140", "no", "yes", "unknown", "unknown", "unknown", "no", "no", "no", "no"),
        # grp_04: DSWP 2014-2018 foraging release (S590Z/S600Z/S601Z: 3,686 deep buzzes >=323.5m + 228 25 Hz 3D paths with 73.29 min <=10m; spent in #590/#600/#601/#1176)
        ("grp_04_dswp_s600z", "no", "no", "no", "no", "no", "unknown", "no", "unknown", "unknown"),
        # grp_05: Project CETI 2024 foraging table (S590Z/S704C: 336 buzz rows, 231 finite depths >=414.72m + 105 missing; spent in #704/#1176)
        ("grp_05_ceti2024", "no", "no", "no", "no", "no", "no", "no", "no", "no"),
        # grp_06: Norway 2005 & 2017 (S148M + S300A; spent in #100/#102/#121/#300/#373; 1-min grid; 0 codas; no cross-tag arrival)
        ("grp_06_nor0517", "no", "yes", "no", "no", "no", "yes", "yes", "no", "yes"),
        # grp_07: Norway 2019 (S160W; spent in #373/#1582; 1-min grid; 0 codas/RC; 0 shallow buzzes)
        ("grp_07_nor2019", "no", "yes", "no", "no", "no", "yes", "yes", "no", "yes"),
        # grp_08: Azores 2010 pm10_222a/b & pm10_228a/b (S300Z + S365O + 2 overlapping S429C groups; spent in #365/#630/#958/#1229)
        ("grp_08_az2010", "no", "yes", "unknown", "no", "unknown", "no", "no", "unknown", "unknown"),
        # grp_09: Azores 2017-2020 PANGAEA (S340A: 0 overlapping pairs across 66/55 pairs; spent in #340/#621; binned dive metrics; 0 codas)
        ("grp_09_azpang", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_10: Azores 2021-08-03 sw21_215a/b (S429C non-overlapping group; spent in #300/#429/#1229/#1420; click-at-depth only)
        ("grp_10_az21_215", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_11: Azores 2021-2022 OSF body-condition & glide (S-PAIR-RECORDS Burslem 2025 BUH2X; 4 same-day label pairs; spent in #1420 via sw21_230a [2021-08-18, 40 windows in caller-ascent-rows.tsv]; sw21_232, sw22_201, sw22_234 remain unspent)
        ("grp_11_azburs", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_12: Mediterranean 2003 sw03_249a/b/c & sw03_253a/b/c (S429C non-overlapping groups; spent in #1420/#1445; click-at-depth only; 0 codas/pitch)
        ("grp_12_med03", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_13: Gulf of Mexico SWSS 2002-2003 (S174G/S344L/S344J/S1020D + 5 overlapping S429C groups; spent in #351/#400/#996/#1362/#1420)
        ("grp_13_gom0203", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_14: North Atlantic R/V Delaware 2003 (S300C/S300D + 2 overlapping S429C groups 197a/b & 206a/c; spent in #1420/#1552/#1585)
        ("grp_14_del2003", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_15: Kaikoura 2013 pm13_061a/b (S-PAIR-RECORDS Guerra 2017 + 1 overlapping S429C group; spent in #1420; foraging males; click-at-depth only)
        ("grp_15_nz2013", "no", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_16: Alaska SEASWAP 2007 (S1230A; availability audit only in #1230, 0 encounters scored; dissertation PDF plots only; no public tag files/codas)
        ("grp_16_ak2007", "yes", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_17: Nemuro Strait 2013-2014 (S1230J; availability audit only in #1230, 0 encounters scored; 3 single tags on separate dates; 0 overlapping pairs)
        ("grp_17_jp1314", "yes", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_18: Virginia VACAPES 2025 (S300E; candidate note only in #300, 0 encounters scored; report PDF only; no public tag files, missing depth calibration)
        ("grp_18_va2025", "yes", "yes", "no", "no", "no", "no", "no", "no", "no"),
        # grp_19: Video & passive/towed arrays (Mauritius S147M/S130/S-MAU-APP, Bahamas S185B, ADEON SAON, Avatars S987A; spent in #130/#137/#185/#195/#678/#987/#1060/#1254/#1255/#1256/#1570)
        ("grp_19_vidarr", "no", "yes", "unknown", "unknown", "unknown", "no", "no", "no", "no"),
    ]
    return [dict(zip(INVENTORY_FIELDS, row)) for row in rows]


def classify_inventory(rows: list[dict[str, str]]) -> dict:
    counts: Counter[str] = Counter()
    for row in rows:
        missing = [k for k in INVENTORY_FIELDS[1:] if row[k] != "yes"]
        counts.update(missing or ["candidate"])
    return {
        "groups": len(rows),
        "candidates": counts["candidate"],
        "overlapping_reasons": dict(sorted(counts.items())),
    }


def _pack_synthetic_rdx2() -> bytes:
    """Build a minimal valid RDX2 XDR stream with a 4-row, 2-tag mtab data.frame."""
    def charsxp(s: str) -> bytes:
        b = s.encode("utf-8")
        return struct.pack(">Ii", 9, len(b)) + b

    def strsxp(items: list[str]) -> bytes:
        return struct.pack(">Ii", 16, len(items)) + b"".join(charsxp(x) for x in items)

    def realsxp(vals: list[float]) -> bytes:
        return struct.pack(">Ii", 14, len(vals)) + struct.pack(f">{len(vals)}d", *vals)

    def symsxp(name: str) -> bytes:
        return struct.pack(">I", 1) + charsxp(name)

    def pairlist(tag_bytes: bytes, car_bytes: bytes, cdr_bytes: bytes) -> bytes:
        return struct.pack(">I", 2 | 1024) + tag_bytes + car_bytes + cdr_bytes

    nil = struct.pack(">I", 254)
    col_names = ["Tag_ID", "Start_UTC", "depth_first", "nBUZZ", "RC_prop", "Session"]
    cols = [
        strsxp(["t1", "t1", "t2", "t2"]),
        realsxp([1000.0, 1060.0, 1020.0, 1080.0]),
        realsxp([5.0, 25.0, 8.0, 9.0]),
        realsxp([0.0, 1.0, 0.0, 0.0]),
        realsxp([0.2, 0.5, 0.0, 0.0]),
        strsxp(["Baseline", "Baseline", "Baseline", "Baseline"]),
    ]
    attr = pairlist(symsxp("names"), strsxp(col_names), nil)
    df = struct.pack(">Ii", 19 | 512, len(cols)) + b"".join(cols) + attr
    top = pairlist(symsxp("mtab"), df, nil)
    header = b"RDX2\nX\n" + struct.pack(">III", 2, 0x030501, 0x020300)
    return gzip.compress(header + top)


def _write_synthetic_npz(path: Path, points: list[tuple[float, float, float]]) -> None:
    hdr_dict = f"{{'descr': '<f8', 'fortran_order': False, 'shape': ({len(points)}, 3), }}"
    pad = (16 - ((10 + len(hdr_dict) + 1) % 16)) % 16
    hdr = (hdr_dict + " " * pad + "\n").encode("latin1")
    npy = b"\x93NUMPY\x01\x00" + struct.pack("<H", len(hdr)) + hdr
    npy += b"".join(struct.pack("<ddd", *pt) for pt in points)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("xyz_m.npy", npy)


def run_selftest() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        rd_path = td / "synth.Rd"
        rd_path.write_bytes(_pack_synthetic_rdx2())
        res = audit_norway_minute_table(
            rd_path, "Tag_ID", "Start_UTC", "depth_first", "nBUZZ", "RC_prop", "Session", None
        )
        assert res["rows"] == 4
        assert res["distinct_tags"] == 2
        assert res["overlapping_pairs"] == 1
        p0 = res["pairs"][0]
        assert p0["overlap_min"] == 1.67
        assert p0["both_shallow_le_10m_min"] == 1
        assert p0["both_shallow_baseline_min"] == 1
        assert p0["both_shallow_buzz_min"] == 0
        assert p0["both_shallow_rc_min"] == 1

        npz_path = td / "T001.npz"
        _write_synthetic_npz(npz_path, [(0.0, 0.0, 2.5), (1.0, 0.0, 10.0), (2.0, 0.0, 15.0)])
        n_pts, zs = read_npz_xyz_depths(npz_path)
        assert n_pts == 3 and zs == [2.5, 10.0, 15.0]
        assert sum(z <= 10.0 for z in zs) == 2

    inv = build_blinded_inventory()
    summary = classify_inventory(inv)
    assert summary["groups"] == 19
    assert summary["candidates"] == 0
    candidate_row = dict.fromkeys(INVENTORY_FIELDS, "yes")
    candidate_row["group"] = "synthetic_pass"
    assert classify_inventory([candidate_row])["candidates"] == 1
    print("SELFTEST OK: synthetic RDX2 parser, NPZ trajectory parser, overlap logic, and 9-gate inventory passed.")


def run_audit(data_dir: Path, write_inventory: Path | None, json_out: Path | None) -> dict:
    hashes = load_expected_hashes(Path(__file__).with_name("inputs.sha256"))
    verify_file(data_dir / "S148M_README.txt", hashes["S148M_README.txt"])
    verify_file(data_dir / "S160W_Supplementary_code.R", hashes["S160W_Supplementary_code.R"])

    s148m_path = verify_file(
        data_dir / "S148M_Manuscript_mtab_etab.Rd", hashes["S148M_Manuscript_mtab_etab.Rd"]
    )
    s160w_path = verify_file(
        data_dir / "S160W_Supplementary_data.Rdata", hashes["S160W_Supplementary_data.Rdata"]
    )

    inventory_rows = build_blinded_inventory()
    if write_inventory is not None:
        with write_inventory.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=INVENTORY_FIELDS)
            writer.writeheader()
            writer.writerows(inventory_rows)

    result = {
        "dominica_s01_s19a_s06": audit_dominica_codas(data_dir, hashes),
        "dswp_ceti2024_s600z": audit_s600z(data_dir, hashes),
        "norway_s148m": audit_norway_minute_table(
            s148m_path, "Tag_ID", "Start_UTC", "depth_first", "nBUZZ", "RC_prop", "Session", None
        ),
        "norway_s160w": audit_norway_minute_table(
            s160w_path, "ind", "datetime", "depth_first", "BUZZ_pres", None, None, "fitBool_baseline"
        ),
        "norway_s300a": audit_s300a(data_dir, hashes),
        "multisite_s429c": audit_s429c(data_dir, hashes),
        "azores_pangaea_s340a": audit_s340a(data_dir, hashes),
        "azores_osf_burslem": audit_burslem(data_dir, hashes),
        "blinded_inventory": classify_inventory(inventory_rows),
    }
    if json_out is not None:
        json_out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true", help="Run built-in unit self-tests")
    parser.add_argument("data_dir", nargs="?", type=Path, help="External directory with pinned inputs")
    parser.add_argument("--write-inventory", type=Path, help="Optional output path for blinded CSV")
    parser.add_argument("--json-out", type=Path, help="Optional output path for JSON summary")
    args = parser.parse_args()

    if args.selftest:
        run_selftest()
    if args.data_dir is not None:
        res = run_audit(args.data_dir, args.write_inventory, args.json_out)
        print(json.dumps(res, indent=2, sort_keys=True))
    elif not args.selftest:
        parser.error("Provide --selftest and/or a data_dir")


if __name__ == "__main__":
    main()

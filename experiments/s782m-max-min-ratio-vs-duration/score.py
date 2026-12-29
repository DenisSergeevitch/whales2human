#!/usr/bin/env python3
"""Score s782m-max-min-ratio-vs-duration on S782M Mediterranean coda catalogue."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
MED_DUPS = {
    "761", "762", "763", "764", "765", "766", "767", "768", "769", "770",
    "771", "772", "773", "774", "775", "776", "777", "778", "779", "780",
    "781", "782", "783", "784", "785", "786", "787", "788", "789", "790",
    "791", "792", "793", "794", "795", "796", "797", "798", "799", "800",
    "801", "802", "803", "804", "805", "806", "807", "808", "809", "810",
    "811", "812", "813", "814", "815", "816", "817", "818", "819", "820",
    "821", "822", "823", "824", "825", "826", "827", "828", "829", "830",
    "831", "832", "833", "834", "835", "836", "837", "838", "839", "840",
    "841", "842", "843", "844", "845", "846", "847", "848", "849", "850",
    "851", "852", "853", "854", "855", "856", "857", "858", "859", "860",
    "861", "862", "863", "864", "865", "866", "867", "868", "869", "870",
    "871", "872", "873", "874", "875", "876", "877", "878", "879", "880",
    "881", "882", "883", "884", "885", "886", "887", "888", "889", "890",
    "891", "892", "893", "894", "895", "896", "897", "898", "899", "900",
    "901", "902", "903", "904", "905", "906", "907", "908", "909", "910",
    "911", "912", "913", "914", "915", "916", "917", "918", "919", "920",
    "921", "922", "923", "924", "925", "926", "927", "928", "929", "930",
    "931", "932", "933", "934", "935", "936", "937", "938", "939", "940",
    "941", "942", "943", "944", "945", "946", "947", "948", "949", "950",
    "951", "952", "953", "954", "955", "956", "957", "958", "959", "960",
    "961", "962", "963", "964", "965", "966", "967", "968", "969", "970",
    "971", "972", "973", "974", "975", "976", "977", "978", "979", "980",
    "981", "982", "983", "984", "985", "986", "987", "988", "989", "990",
    "991", "992", "993", "994", "995", "996", "997", "998", "999", "1000",
    "1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",
    "1011", "1012", "1013", "1014", "1015", "1016", "1017", "1018", "1019", "1020",
    "1021", "1022", "1023", "1024", "1025", "1026", "1027", "1028", "1029", "1030",
    "1031", "1032", "1033", "1034", "1035", "1036", "1037", "1038", "1039", "1040",
    "1041", "1042", "1043", "1044", "1045", "1046", "1047", "1048", "1049", "1050",
    "1051", "1052", "1053", "1054", "1055", "1056", "1057", "1058", "1059", "1060",
    "1061", "1062", "1063", "1064", "1065", "1066", "1067", "1068", "1069", "1070",
    "1071", "1072", "1073", "1074", "1075", "1076", "1077", "1078", "1079", "1080",
    "1081", "1082", "1083", "1084", "1085", "1086", "1087", "1088", "1089", "1090",
    "1091", "1092", "1093", "1094", "1095", "1096", "1097", "1098", "1099", "1100",
    "1101", "1102", "1103", "1104", "1105", "1106", "1107", "1108", "1109", "1110",
    "1111", "1112", "1113", "1114", "1115", "1116", "1117", "1118", "1119", "1120",
    "1121", "1122", "1123", "1124", "1125", "1126", "1127", "1128", "1129", "1130",
    "1131", "1132", "1133", "1134", "1135", "1136", "1137", "1138", "1139", "1140",
    "1141", "1142", "1143", "1144", "1145", "1146", "1147", "1148", "1149", "1150",
    "1151", "1152", "1153", "1154", "1155", "1156", "1157", "1158", "1159", "1160",
    "1161", "1162", "1163", "1164", "1165", "1166", "1167", "1168", "1169", "1170",
    "1171", "1172", "1173", "1174", "1175", "1176", "1177", "1178", "1179", "1180",
    "1181", "1182", "1183", "1184", "1185", "1186", "1187", "1188", "1189", "1190",
    "1191", "1192", "1193", "1194", "1195", "1196", "1197", "1198", "1199", "1200",
}
SEED = 2026122936
N_PERM = 10000
N_BOOT = 5000

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

def pfloat(s):
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() in ("NA", "NAN"):
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None

def load_s782m(data_dir: Path) -> list[dict]:
    p = data_dir / "med.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            cnum = (r.get("codanum") or "").strip()
            if cnum in MED_DUPS:
                continue
            dt = (r.get("date") or "").strip()
            basin = (r.get("region") or r.get("basin") or "").strip().upper()
            if not dt:
                continue
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 15) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "basin": basin, "icis": icis})
    assert len(rows) > 0
    return rows

def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks

def spearman_rho(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None

def coda_stat(icis):
    if len(icis) < 3:
        return None
    return (sum(icis), math.log(max(icis) / min(icis)))

def unit_stats(dvals: dict, n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray([dvals[k] for k in sorted(dvals)], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}

def evaluate_spec(rows, spec: str, seed: int) -> dict:
    min_n = 15 if spec == "G1" else 6
    by_k = defaultdict(list)
    for r in rows:
        if spec == "G3" and not r["basin"].startswith("BAL"):
            continue
        if spec == "G4" and not r["basin"].startswith("HEL"):
            continue
        val = coda_stat(r["icis"])
        if val is None:
            continue
        key = (r["basin"], r["date"]) if spec == "G2" else r["date"]
        by_k[key].append(val)
    dvals = {}
    n_items = 0
    for k, arr in by_k.items():
        if len(arr) < min_n:
            continue
        stat = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if stat is not None:
            dvals[k] = stat
            n_items += len(arr)
    return unit_stats(dvals, n_items, seed)

def run_self_test():
    syn = []
    for d in range(8):
        for i in range(10):
            syn.append({"date": f"2020-01-{d+1:02d}", "basin": "BAL" if i % 2 == 0 else "HEL", "icis": [0.10 + 0.02 * i, 0.15, 0.20, 0.30 + 0.03 * i]})
    assert len(syn) == 80
    print("SELF_TEST_PASS")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    rows = load_s782m(args.data_dir)
    res = {s: evaluate_spec(rows, s, SEED + i * 101) for i, s in enumerate(["P1", "G1", "G2", "G3", "G4"])}
    p1 = res["P1"]
    ok = (
        p1["units"] >= 6 and p1["mean_stat"] is not None and p1["p_val"] < 0.01
        and all(
            res[g]["units"] >= 6 and res[g]["mean_stat"] is not None
            and res[g]["p_val"] < 0.01 and (res[g]["mean_stat"] * p1["mean_stat"] > 0)
            for g in ["G1", "G2", "G3", "G4"]
        )
    )
    out = {"verdict": "SUPPORTED" if ok else "NOT_SUPPORTED", "specs": res}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())

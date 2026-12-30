"""Independent audit of T-28's fourth-click transfer score.

Plan: experiments/w04-peer-ceiling/plan.md
Reads the pinned S28V workbook and, for the implementation check only, S01
DominicaCodas.csv. Standard library only. Run with python3 -I.

  python3 -I experiments/w04-peer-ceiling/score.py S28V.xlsx [DominicaCodas.csv]
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

S28V_SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
S01_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
SPENT_DAYS = {(2018, 5, 20), (2018, 5, 23)}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
SURVEY_REC = re.compile(r"^\d{8}_.*_codas$")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def col_index(cell_ref: str) -> int:
    letters = re.match(r"[A-Z]+", cell_ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def xlsx_full(path: Path):
    with zipfile.ZipFile(path) as zf:
        shared = [
            "".join(node.text or "" for node in si.iter(NS + "t"))
            for si in ET.fromstring(zf.read("xl/sharedStrings.xml")).iter(NS + "si")
        ]
        rels = {
            rel.get("Id"): rel.get("Target")
            for rel in ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        }
        sheet = next(
            rels[s.get(REL)]
            for s in ET.fromstring(zf.read("xl/workbook.xml")).iter(NS + "sheet")
            if s.get("name") == "FULL"
        )
        header = None
        with zf.open("xl/" + sheet.lstrip("/").removeprefix("xl/")) as stream:
            for _, element in ET.iterparse(stream):
                if element.tag != NS + "row":
                    continue
                cells = {}
                for cell in element.iter(NS + "c"):
                    value = cell.find(NS + "v")
                    if value is None:
                        continue
                    idx = col_index(cell.get("r"))
                    cells[idx] = shared[int(value.text)] if cell.get("t") == "s" else value.text
                element.clear()
                if header is None:
                    header = [cells.get(i) for i in range(max(cells) + 1)]
                    continue
                yield {header[i]: cells.get(i) for i in range(len(header))}


def as_int(value) -> int:
    return int(float(value))


def as_float(value) -> float:
    if value in (None, ""):
        return 0.0
    return float(value)


def date_key(year, month, day, loc) -> tuple[str, str]:
    label = (loc or "").strip() or "(blank)"
    return (f"{year:04d}-{month:02d}-{day:02d}", label)


def opening(gaps, round7=False):
    if len(gaps) < 3:
        return None
    g1, g2, g3 = gaps[:3]
    if round7:
        g1, g2, g3 = (round(g, 7) for g in (g1, g2, g3))
    if g1 < 0.220 or g2 < 0.220 or not (0.015 <= g3 < 0.160):
        return None
    ratio = g3 / ((g1 + g2) / 2.0)
    return "sharp" if ratio < 1.0 / 3.0 else "mild"


def similar_gaps(a, b) -> bool:
    return all(max(x, y) / min(x, y) <= 1.15 for x, y in zip(a[:2], b[:2]))


def rank_distance(a, b) -> float:
    return sum((math.log(x) - math.log(y)) ** 2 for x, y in zip(a[:2], b[:2]))


def eligible_peers(case, mild):
    cand = []
    for j, peer in enumerate(mild):
        if similar_gaps(case["gaps"], peer["gaps"]):
            cand.append((rank_distance(case["gaps"], peer["gaps"]), j))
    cand.sort(key=lambda item: item[0])
    return [mild[j] for _, j in cand]


def duplicate_of(gaps, rec, kept, tol, strict):
    for old_rec, old_gaps in kept:
        if old_rec == rec:
            continue
        delta = max(abs(a - b) for a, b in zip(gaps, old_gaps))
        if delta < tol if strict else delta <= tol:
            return True
    return False


def load_s28v(path: Path, dup_strict=False, round7=False):
    n = Counter()
    kept_for_dup = defaultdict(list)
    groups = defaultdict(list)
    for row in xlsx_full(path):
        n["rows"] += 1
        year, month, day = as_int(row["Year"]), as_int(row["Month"]), as_int(row["Day"])
        if 2005 <= year <= 2016:
            n["drop_2005_2016"] += 1
            continue
        if (year, month, day) in SPENT_DAYS or year == 2023:
            n["drop_s04_s05"] += 1
            continue
        n["outside"] += 1
        clicks = as_int(row["NumClicks"])
        ici = [as_float(row.get(f"ICI{i}")) for i in range(1, 41)]
        gaps = ici[: clicks - 1] if clicks >= 1 else []
        if sum(v != 0 for v in ici) != clicks - 1 or any(v <= 0 for v in gaps):
            n["bad_interval"] += 1
            continue
        key = date_key(year, month, day, row.get("LocName"))
        kind = opening(gaps, round7=round7)
        bucket = kept_for_dup[key, clicks]
        if clicks >= 2 and duplicate_of(gaps, row["REC"], bucket, 0.002, dup_strict):
            n["duplicate"] += 1
            if kind:
                n[f"duplicate_{kind}"] += 1
            continue
        bucket.append((row["REC"], gaps))
        n["kept"] += 1
        rec = str(row.get("REC") or "")
        coda = {
            "gaps": gaps,
            "kind": kind,
            "seven": clicks >= 7,
            "six": clicks >= 6,
            "clicks": clicks,
            "id": row.get("coda#"),
            "rec": rec,
            "sg": (row.get("SGUnit") or "").strip(),
            "fv": (row.get("FVUnit") or "").strip(),
            "key": key,
            "year": year,
            "span": sum(gaps[:3]) if len(gaps) >= 3 else None,
            "survey": bool(SURVEY_REC.match(rec)),
        }
        groups[key].append(coda)
        if kind is None:
            n["abstain"] += 1
        else:
            n[kind] += 1
    return groups, n


def score_match(groups, peer_mode="top3", subset=None):
    per = {}
    cases = []
    for key, codas in groups.items():
        if subset is not None:
            pool = [c for c in codas if subset(c)]
        else:
            pool = list(codas)
        sharp = [c for c in pool if c["kind"] == "sharp"]
        mild = [c for c in pool if c["kind"] == "mild"]
        o = e = 0.0
        matched = 0
        for case in sharp:
            peers = eligible_peers(case, mild)
            used = peers[:3] if peer_mode == "top3" else peers
            record = dict(case)
            record["peers"] = used
            record["n_eligible"] = len(peers)
            cases.append(record)
            if not used:
                continue
            matched += 1
            o += case["seven"]
            e += sum(p["seven"] for p in used) / len(used)
        per[key] = {
            "sharp": len(sharp),
            "sharp_seven": sum(c["seven"] for c in sharp),
            "mild": len(mild),
            "mild_seven": sum(c["seven"] for c in mild),
            "matched": matched,
            "matched_seven": o,
            "expected": e,
        }
    return per, cases


def totals(per, keys=None):
    keys = list(per) if keys is None else keys
    t = Counter()
    for key in keys:
        for field in (
            "sharp",
            "sharp_seven",
            "mild",
            "mild_seven",
            "matched",
            "matched_seven",
            "expected",
        ):
            t[field] += per[key][field]
    return t


def t28_gates(per):
    mk = [k for k, v in per.items() if v["matched"]]
    t = totals(per)
    o, e, m = t["matched_seven"], t["expected"], t["matched"]
    diffs = {k: per[k]["matched_seven"] - per[k]["expected"] for k in mk}
    up = sum(d > 1e-12 for d in diffs.values())
    down = sum(d < -1e-12 for d in diffs.values())
    drop = max(mk, key=lambda k: diffs[k]) if mk else None
    o_drop = (o - e - diffs[drop]) if drop else 0.0
    under = m < 10 or len(mk) < 4
    holds = (not under) and o >= 2 * e and o - e >= 3 and o_drop > 0 and up > down
    fails = o - e <= 1 or (e > 0 and o <= 1.25 * e) or (e == 0 and o == 0)
    if under:
        verdict = "INCONCLUSIVE (underpowered)"
    elif holds:
        verdict = "TRANSFER HOLDS"
    elif o - e <= 1 or o <= 1.25 * e:
        verdict = "TRANSFER FAILS"
    else:
        verdict = "INCONCLUSIVE"
    return {
        "o": o,
        "e": e,
        "m": m,
        "keys": len(mk),
        "up": up,
        "down": down,
        "equal": len(mk) - up - down,
        "drop": drop,
        "o_drop": o_drop,
        "holds": holds,
        "fails": fails,
        "verdict": verdict,
        "diffs": diffs,
        "mk": mk,
    }


def leave_one_out(gates):
    o, e = gates["o"], gates["e"]
    return {k: o - e - gates["diffs"][k] for k in gates["mk"]}


def unmatched_contrast(groups):
    keys = [k for k, cs in groups.items() if any(c["kind"] == "sharp" for c in cs)]
    sharp_n = sharp7 = mild_n = mild7 = 0
    rows = []
    for key in sorted(keys):
        sharp = [c for c in groups[key] if c["kind"] == "sharp"]
        mild = [c for c in groups[key] if c["kind"] == "mild"]
        s7, m7 = sum(c["seven"] for c in sharp), sum(c["seven"] for c in mild)
        sharp_n += len(sharp)
        sharp7 += s7
        mild_n += len(mild)
        mild7 += m7
        rows.append((key, s7, len(sharp), m7, len(mild)))
    return {
        "keys": keys,
        "sharp": (sharp7, sharp_n),
        "mild": (mild7, mild_n),
        "rows": rows,
    }


def ceiling(groups):
    openings = [c for cs in groups.values() for c in cs if c["kind"] in ("sharp", "mild")]
    mild = [c for c in openings if c["kind"] == "mild"]
    sharp = [c for c in openings if c["kind"] == "sharp"]
    mild5 = sum(c["clicks"] == 5 for c in mild)
    cont = [c for c in openings if c["clicks"] >= 6]
    sharp_c = [c for c in cont if c["kind"] == "sharp"]
    mild_c = [c for c in cont if c["kind"] == "mild"]
    return {
        "mild_five": mild5,
        "mild": len(mild),
        "sharp_ge6": (sum(c["seven"] for c in sharp_c), len(sharp_c)),
        "mild_ge6": (sum(c["seven"] for c in mild_c), len(mild_c)),
        "sharp_clicks": Counter(c["clicks"] for c in sharp),
        "mild_clicks": Counter(c["clicks"] for c in mild),
    }


def span_summary(groups):
    openings = [c for cs in groups.values() for c in cs if c["kind"] in ("sharp", "mild")]
    seven = sorted(c["span"] for c in openings if c["seven"])
    stop = sorted(c["span"] for c in openings if not c["seven"])

    def median(xs):
        if not xs:
            return None
        mid = len(xs) // 2
        return xs[mid] if len(xs) % 2 else 0.5 * (xs[mid - 1] + xs[mid])

    return {"seven_n": len(seven), "seven_median": median(seven), "stop_n": len(stop), "stop_median": median(stop)}


def s01_check(path: Path):
    groups = defaultdict(list)
    n = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            day, month, year = map(int, re.split(r"[/-]", row["Date"]))
            if not 2005 <= year <= 2012:
                continue
            n += 1
            clicks = int(row["nClicks"])
            gaps = [float(row[f"ICI{i}"]) for i in range(1, clicks)]
            kind = opening(gaps)
            if kind:
                key = (f"{year:04d}-{month:02d}-{day:02d}", "DOM")
                groups[key].append(
                    {
                        "gaps": gaps,
                        "kind": kind,
                        "seven": clicks >= 7,
                        "clicks": clicks,
                        "id": row["codaNUM2018"],
                    }
                )
    per, _ = score_match(groups, "top3")
    t = totals(per)
    return n, t


def print_gates(label, gates):
    print(
        f"{label}: matched {int(gates['o'])}/{int(gates['m'])} vs {gates['e']:.4f} "
        f"on {gates['keys']} date keys; up {gates['up']} down {gates['down']} equal {gates['equal']}; "
        f"drop {gates['drop']} leaves {gates['o_drop']:+.4f}; {gates['verdict']}"
    )


def main(argv):
    if len(argv) < 2:
        sys.exit("usage: score.py S28V.xlsx [DominicaCodas.csv]")
    s28v = Path(argv[1])
    if sha256(s28v) != S28V_SHA:
        sys.exit(f"{s28v.name} differs from the pinned S28V release")
    groups, n = load_s28v(s28v, dup_strict=False, round7=False)
    groups_strict, n_strict = load_s28v(s28v, dup_strict=True, round7=False)
    groups_round, n_round = load_s28v(s28v, dup_strict=True, round7=True)

    print("HASH S28V", S28V_SHA)
    print(
        "ELIGIBILITY",
        f"rows {n['rows']}",
        f"drop_2005_2016 {n['drop_2005_2016']}",
        f"drop_s04_s05 {n['drop_s04_s05']}",
        f"outside {n['outside']}",
        f"bad {n['bad_interval']}",
        f"dup {n['duplicate']}",
        f"kept {n['kept']}",
        f"mild {n['mild']}",
        f"sharp {n['sharp']}",
    )
    print(
        "SENSITIVITY duplicate<2ms",
        f"dup {n_strict['duplicate']} kept {n_strict['kept']} mild {n_strict['mild']} sharp {n_strict['sharp']}",
    )
    print(
        "SENSITIVITY round7+<2ms",
        f"dup {n_round['duplicate']} kept {n_round['kept']} mild {n_round['mild']} sharp {n_round['sharp']}",
    )

    per3, cases3 = score_match(groups, "top3")
    per_all, cases_all = score_match(groups, "all")
    g3 = t28_gates(per3)
    gall = t28_gates(per_all)
    raw = totals(per3)
    print(f"RAW sharp {int(raw['sharp_seven'])}/{int(raw['sharp'])} mild {int(raw['mild_seven'])}/{int(raw['mild'])}")
    print_gates("TOP3", g3)
    print_gates("FULL_LIST", gall)

    unmatched_top = [c for c in cases3 if c["kind"] == "sharp" and not c["peers"]]
    print(
        "UNMATCHED sharp",
        len(unmatched_top),
        "reached seven",
        sum(c["seven"] for c in unmatched_top),
    )
    slots = Counter(p["clicks"] for c in cases3 if c["kind"] == "sharp" for p in c["peers"])
    distinct = {(p["key"], p["id"]) for c in cases3 if c["kind"] == "sharp" for p in c["peers"]}
    seven_peers = {(p["key"], p["id"]) for c in cases3 if c["kind"] == "sharp" for p in c["peers"] if p["seven"]}
    print("TOP3 peer slots", sum(slots.values()), dict(sorted(slots.items())), "distinct", len(distinct), "seven", len(seven_peers))
    full_distinct = {(p["key"], p["id"]) for c in cases_all if c["kind"] == "sharp" for p in c["peers"]}
    full_seven = {(p["key"], p["id"]) for c in cases_all if c["kind"] == "sharp" for p in c["peers"] if p["seven"]}
    print("FULL_LIST distinct", len(full_distinct), "seven", len(full_seven), sorted(x[1] for x in full_seven))

    print("DATE KEYS with a sharp opening:")
    for key in sorted(k for k, v in per3.items() if v["sharp"]):
        a, b = per3[key], per_all[key]
        print(
            f"  {key[0]} {key[1]:8s} sharp {int(a['sharp_seven'])}/{int(a['sharp'])} "
            f"mild {int(a['mild_seven'])}/{int(a['mild'])} "
            f"top3 {int(a['matched_seven'])}/{int(a['matched'])} vs {a['expected']:.4f} "
            f"full {int(b['matched_seven'])}/{int(b['matched'])} vs {b['expected']:.4f}"
        )

    print("LEAVE-ONE-OUT top3 O-E:")
    for key, value in leave_one_out(g3).items():
        print(f"  without {key[0]} {key[1]}: {value:+.4f}")
    print("LEAVE-ONE-OUT full-list O-E:")
    for key, value in leave_one_out(gall).items():
        print(f"  without {key[0]} {key[1]}: {value:+.4f}")

    rng = random.Random(20261220)
    mk = g3["mk"]
    if mk:
        boot = sorted(sum(g3["diffs"][rng.choice(mk)] for _ in mk) for _ in range(10000))
        print(f"BOOTSTRAP top3 O-E [{boot[250]:.2f}, {boot[9749]:.2f}] seed 20261220")

    contrast = unmatched_contrast(groups)
    s7, sn = contrast["sharp"]
    m7, mn = contrast["mild"]
    print(f"UNMATCHED same-key sharp {s7}/{sn} mild {m7}/{mn} keys {len(contrast['keys'])}")
    print("UNMATCHED by date key:")
    for key, ks7, ksn, km7, kmn in contrast["rows"]:
        print(f"  {key[0]} {key[1]:8s} sharp {ks7}/{ksn} mild {km7}/{kmn}")
    ceil = ceiling(groups)
    print(
        f"CEILING mild five-click {ceil['mild_five']}/{ceil['mild']}; "
        f"among >=6 clicks sharp seven {ceil['sharp_ge6'][0]}/{ceil['sharp_ge6'][1]} "
        f"mild seven {ceil['mild_ge6'][0]}/{ceil['mild_ge6'][1]}"
    )
    print("CEILING >=6 clicks by date key:")
    for key in sorted(groups):
        sharp_c = [c for c in groups[key] if c["kind"] == "sharp" and c["clicks"] >= 6]
        mild_c = [c for c in groups[key] if c["kind"] == "mild" and c["clicks"] >= 6]
        if sharp_c or mild_c:
            print(
                f"  {key[0]} {key[1]:8s} sharp {sum(c['seven'] for c in sharp_c)}/{len(sharp_c)} "
                f"mild {sum(c['seven'] for c in mild_c)}/{len(mild_c)}"
            )
    print("CLICK HIST sharp", dict(sorted(ceil["sharp_clicks"].items())))
    print("CLICK HIST mild", dict(sorted(ceil["mild_clicks"].items())))
    span = span_summary(groups)
    print(
        f"SPAN at click 4: seven n={span['seven_n']} median={span['seven_median']}; "
        f"stop n={span['stop_n']} median={span['stop_median']}"
    )

    def era_groups(lo, hi):
        return {k: [c for c in cs if lo <= c["year"] <= hi] for k, cs in groups.items()}

    for label, lo, hi in (("1981-1995", 1981, 1995), ("2018-2020", 2018, 2020)):
        sub = era_groups(lo, hi)
        p3, _ = score_match(sub, "top3")
        pa, _ = score_match(sub, "all")
        t = totals(p3)
        print(
            f"ERA {label} raw sharp {int(t['sharp_seven'])}/{int(t['sharp'])} "
            f"mild {int(t['mild_seven'])}/{int(t['mild'])}"
        )
        print_gates(f"ERA {label} TOP3", t28_gates(p3))
        print_gates(f"ERA {label} FULL", t28_gates(pa))

    survey = {k: [c for c in cs if c["survey"]] for k, cs in groups.items()}
    p3, _ = score_match(survey, "top3")
    pa, _ = score_match(survey, "all")
    t = totals(p3)
    print(
        f"SURVEY 2019-2020 raw sharp {int(t['sharp_seven'])}/{int(t['sharp'])} "
        f"mild {int(t['mild_seven'])}/{int(t['mild'])} files-only REC YYYYMMDD_*_codas"
    )
    print_gates("SURVEY TOP3", t28_gates(p3))
    print_gates("SURVEY FULL", t28_gates(pa))

    def source(c):
        if c["year"] <= 1995:
            return "watkins"
        if str(c["rec"]).startswith("DSWP18"):
            return "dswp18"
        if c["survey"]:
            return "survey"
        return "other2018"

    split = defaultdict(list)
    for cs in groups.values():
        for c in cs:
            if c["kind"] == "sharp":
                split[source(c)].append(c)
    print("SOURCE sharp seven/n:")
    for name in sorted(split):
        rows = split[name]
        print(f"  {name}: {sum(c['seven'] for c in rows)}/{len(rows)}")

    print("SHARP CASES:")
    for c in cases3:
        if c["kind"] != "sharp":
            continue
        g = c["gaps"]
        ratio = g[2] / ((g[0] + g[1]) / 2)
        peers = " ".join(str(p["id"]) for p in c["peers"]) or "-"
        print(
            f"  {c['key'][0]} {c['key'][1]} coda {c['id']} rec {c['rec']} clicks {c['clicks']} "
            f"ratio {ratio:.3f} seven {int(c['seven'])} peers [{peers}] eligible {c['n_eligible']}"
        )

    # Published-program sensitivities, still from this scorer.
    p3s, _ = score_match(groups_strict, "top3")
    p3r, _ = score_match(groups_round, "top3")
    print_gates("TOP3 dup<2ms", t28_gates(p3s))
    print_gates("TOP3 round7+<2ms", t28_gates(p3r))

    if len(argv) >= 3:
        s01 = Path(argv[2])
        if sha256(s01) != S01_SHA:
            sys.exit(f"{s01.name} differs from the pinned S01 release")
        n01, t01 = s01_check(s01)
        print(
            f"S01 CHECK rows {n01} sharp {int(t01['sharp_seven'])}/{int(t01['sharp'])} "
            f"mild {int(t01['mild_seven'])}/{int(t01['mild'])} "
            f"matched {int(t01['matched_seven'])}/{int(t01['matched'])} vs {t01['expected']:.4f}"
        )

    reproduced = (
        n["rows"] == 18063
        and n["drop_2005_2016"] == 8625
        and n["bad_interval"] == 3
        and n["duplicate"] in (11,)
        and n["kept"] == 9424
        and n["mild"] == 712
        and n["sharp"] == 24
        and int(raw["sharp_seven"]) == 8
        and int(g3["o"]) == 7
        and int(g3["m"]) == 19
        and abs(g3["e"] - 1.0 / 3.0) < 1e-9
        and g3["keys"] == 9
    )
    print("REPRODUCTION", "MATCHES published T-28 counts" if reproduced else "DIFFERS from published T-28 counts")
    holds_full = gall["holds"]
    weakened_ceiling = ceil["sharp_ge6"][1] and ceil["mild_ge6"][1] and (
        ceil["sharp_ge6"][0] / ceil["sharp_ge6"][1] <= ceil["mild_ge6"][0] / ceil["mild_ge6"][1]
    )
    if not reproduced:
        audit = "REPRODUCTION FAILED or counts differ; see tables"
    elif holds_full and not weakened_ceiling:
        audit = "HOLDS ON THIS TABLE"
    elif (not holds_full) or weakened_ceiling:
        audit = "WEAKENED"
    else:
        audit = "INCONCLUSIVE"
    print("AUDIT", audit)


if __name__ == "__main__":
    main(sys.argv)

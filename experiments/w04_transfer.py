"""W04 transfer (track T-28). Score the frozen fourth-click rule on recordings outside the published W04 launch comparison.

Plan: experiments/w04-transfer-plan.md (frozen before scoring).
Pass the original files; checksums are checked before reading. Times are in seconds.
The spreadsheet is read as zipped XML with the standard library. Nothing from the
sources is executed. Run with python3 -I.

  --vachon    S28V rsos211737_si_002.xlsx (sheet FULL): the scored test
  --dominica  S01 DominicaCodas.csv: implementation check on the published
              "Older Dominica 2005-2012" W04 subset (does not gate the result)
  --med       S28M data_MedSpermWhales_RawCodas.csv: structural counts only
  --cases / --by-date  optional CSV outputs (derived from S28V, CC BY 4.0)
  --units     unit labels per matched date key, as recorded (added in review)

Implementation choices the plan text leaves open. The independent recount (T-28)
tested each and none changes any count: (1) opening() rounds gaps to 7 decimals
before comparing with the cut-offs; (2) a duplicate view needs every gap within
strictly < 2 ms (<= 2 ms, 2.1 ms and 5 ms give the same 11 duplicates and score);
(3) the S01 implementation check applies no row checks (with them it is still
4/11, 6/271, 4/7 vs 1).
"""
import argparse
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

HASHES = {
    "vachon": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
    "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "med": "6e8ddf2e64ec3082e7075de11d49690a6c6d62af62cdb3d1e6dac6ecd94437b7",
}
SEED, BOOT = 20261220, 10_000
SPENT_DAYS = {(2018, 5, 20), (2018, 5, 23)}  # S04, used by W04


def check(name, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"{path.name} differs from the release named in the plan")


# ---------------------------------------------------------------- the frozen rule
def opening(gaps):
    """W04 at click four. Returns 'sharp', 'mild' or None (abstain)."""
    if len(gaps) < 3:
        return None
    g1, g2, g3 = (round(g, 7) for g in gaps[:3])
    if g1 < .220 or g2 < .220 or not (.015 <= g3 < .160):
        return None
    return "sharp" if g3 / ((g1 + g2) / 2) < 1 / 3 else "mild"


def match(cases, peers):
    """Up to three mild peers per sharp case, same group, both first gaps within x1.15.

    Ranking uses only the first two gaps; ties keep file order (stable sort).
    Returns {case index: [peer indices]}.
    """
    out = {}
    for i, c in enumerate(cases):
        cand = []
        for j, p in enumerate(peers):
            if all(max(a, b) / min(a, b) <= 1.15 for a, b in zip(c["gaps"][:2], p["gaps"][:2])):
                d = sum((math.log(a) - math.log(b)) ** 2 for a, b in zip(c["gaps"][:2], p["gaps"][:2]))
                cand.append((d, j))
        cand.sort(key=lambda x: x[0])
        if cand:
            out[i] = [j for _, j in cand[:3]]
    return out


def score_groups(groups):
    """groups: {key: list of eligible codas}. Each coda has gaps, kind, seven."""
    per = {}
    for key, codas in groups.items():
        sharp = [c for c in codas if c["kind"] == "sharp"]
        mild = [c for c in codas if c["kind"] == "mild"]
        pairs = match(sharp, mild)
        o = sum(sharp[i]["seven"] for i in pairs)
        e = sum(sum(mild[j]["seven"] for j in js) / len(js) for i, js in pairs.items())
        sixths = sum(6 * sum(mild[j]["seven"] for j in js) // len(js) for js in pairs.values())
        for i, c in enumerate(sharp):
            c["peers"] = [mild[j] for j in pairs.get(i, [])]
        per[key] = dict(sharp=len(sharp), sharp_seven=sum(c["seven"] for c in sharp),
                        mild=len(mild), mild_seven=sum(c["seven"] for c in mild),
                        matched=len(pairs), matched_seven=o, expected=e,
                        expected_sixths=sixths, probs=[sum(mild[j]["seven"] for j in js) / len(js)
                                                       for js in pairs.values()])
    return per


def totals(per, keys=None):
    keys = per.keys() if keys is None else keys
    t = Counter()
    for k in keys:
        for f in ("sharp", "sharp_seven", "mild", "mild_seven", "matched", "matched_seven", "expected"):
            t[f] += per[k][f]
    return t


def poisson_binomial_tail(probs, o):
    dist = [1.0]
    for p in probs:
        new = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            new[k] += v * (1 - p)
            new[k + 1] += v * p
        dist = new
    return sum(dist[o:])


# ------------------------------------------------------------------ readers
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def xlsx_rows(path, sheet):
    with zipfile.ZipFile(path) as z:
        strings = ["".join(t.text or "" for t in si.iter(NS + "t"))
                   for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si")]
        targets = {r.get("Id"): r.get("Target")
                   for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        name = next(targets[s.get(REL)] for s in ET.fromstring(z.read("xl/workbook.xml")).iter(NS + "sheet")
                    if s.get("name") == sheet)
        header = None
        with z.open("xl/" + name.lstrip("/").removeprefix("xl/")) as stream:
            for _, el in ET.iterparse(stream):
                if el.tag != NS + "row":
                    continue
                row = {}
                for c in el.iter(NS + "c"):
                    v = c.find(NS + "v")
                    if v is None:
                        continue
                    col = 0
                    for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                        col = col * 26 + ord(ch) - 64
                    row[col - 1] = strings[int(v.text)] if c.get("t") == "s" else v.text
                el.clear()
                if header is None:
                    header = [row.get(i) for i in range(max(row) + 1)]
                    continue
                yield {h: row.get(i) for i, h in enumerate(header)}


def vachon(path, day_only=False):
    """S28V FULL. Returns eligible codas grouped by date key, plus a count table.

    The frozen date key is (date, location label). day_only=True is a follow-up
    that merges location labels recorded on the same day.
    Also returns the click counts of every kept coda per key (for a follow-up null).
    """
    n = Counter()
    kept = defaultdict(list)       # (date key, clicks) -> [(REC, gaps)] for duplicate views
    groups = defaultdict(list)
    everyone = defaultdict(list)
    for row in xlsx_rows(path, "FULL"):
        n["rows"] += 1
        y, m, d = int(row["Year"]), int(row["Month"]), int(row["Day"])
        if 2005 <= y <= 2016:
            n["drop 2005-2016 (S01 overlap)"] += 1
            continue
        if (y, m, d) in SPENT_DAYS or y == 2023:
            n["drop S04/S05 days"] += 1
            continue
        n["outside W04 launch comparison"] += 1
        clicks = int(float(row["NumClicks"]))
        ici = [float(row.get(f"ICI{i}") or 0) for i in range(1, 41)]
        gaps = ici[:clicks - 1] if clicks >= 1 else []
        if sum(v != 0 for v in ici) != clicks - 1 or any(v <= 0 for v in gaps):
            n["bad interval count"] += 1
            continue
        key = (f"{y:04d}-{m:02d}-{d:02d}",
               "any" if day_only else (row.get("LocName") or "").strip() or "(blank)")
        prev = kept[key, clicks]
        kind = opening(gaps)
        if clicks >= 2 and any(rec != row["REC"] and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                               for rec, old in prev):
            n["duplicate view"] += 1
            if kind:
                n[f"duplicate view with {kind} opening"] += 1
            continue
        prev.append((row["REC"], gaps))
        n["after checks"] += 1
        everyone[key].append(clicks)
        if kind is None:
            n["abstain (no W04 opening)"] += 1
            continue
        n[kind] += 1
        groups[key].append(dict(gaps=gaps, kind=kind, seven=clicks >= 7, clicks=clicks,
                                id=row["coda#"], rec=row["REC"], unit=row.get("SGUnit") or row.get("FVUnit") or "",
                                sg=(row.get("SGUnit") or "").strip(), fv=(row.get("FVUnit") or "").strip(),
                                key=key))
    return groups, n, everyone


def dominica_older(path):
    """S01 DominicaCodas, 2005-2012 only. One collection, so the group is the date."""
    groups, n = defaultdict(list), Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            d, m, y = map(int, re.split(r"[/-]", row["Date"]))
            if not 2005 <= y <= 2012:
                continue
            n["rows"] += 1
            clicks = int(row["nClicks"])
            gaps = [float(row[f"ICI{i}"]) for i in range(1, clicks)]
            kind = opening(gaps)
            if kind:
                groups[f"{y:04d}-{m:02d}-{d:02d}"].append(dict(gaps=gaps, kind=kind, seven=clicks >= 7,
                                                               clicks=clicks, id=row["codaNUM2018"]))
    return groups, n


def med_structure(path):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from closing import opening as w01_opening  # our own W01 rule, not source code
    n = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            clicks = int(row["nclicks"])
            gaps = [float(row[f"ICI{i}"]) for i in range(1, clicks)]
            n["codas", row["loc"]] += 1
            n["min clicks"] = min(n["min clicks"] or 99, clicks)
            n["max clicks"] = max(n["max clicks"], clicks)
            if clicks >= 9:
                n[">=9 clicks", row["loc"]] += 1
                if w01_opening(gaps + [0] * (8 - len(gaps))) is not None and len(gaps) >= 8:
                    n["W01 opening", row["loc"]] += 1
            kind = opening(gaps)
            if kind:
                n["W04 " + kind, row["loc"]] += 1
    return n


# ------------------------------------------------------------------ reports
def era(key):
    return "1981-1995" if int(key[0][:4]) <= 1995 else "2018-2020"


def report_vachon(path, cases_out=None, by_date_out=None):
    groups, n, _ = vachon(path)
    print("S28V rows:", ", ".join(f"{k} {v}" for k, v in n.items()))
    per = score_groups(groups)
    t = totals(per)
    o, e, m = t["matched_seven"], t["expected"], t["matched"]
    print(f"Sharp reaching seven {t['sharp_seven']}/{t['sharp']}, mild {t['mild_seven']}/{t['mild']}")
    print(f"Matched sharp {o}/{m} vs {e:.2f} expected (O - E = {o - e:+.2f}); "
          f"{sum(1 for v in per.values() if v['sharp'])} date keys with a sharp case, "
          f"{sum(1 for v in per.values() if v['matched'])} with a matched case")
    unmatched = [c for cs in groups.values() for c in cs if c["kind"] == "sharp" and not c["peers"]]
    print(f"Sharp cases without a peer (abstain from matched score): {len(unmatched)}")

    print("\nPer date key (sharp seven/n, mild seven/n, matched seven/n vs E):")
    keys = sorted(k for k, v in per.items() if v["sharp"])
    for k in keys:
        v = per[k]
        print(f"  {k[0]} {k[1]:8s} sharp {v['sharp_seven']}/{v['sharp']}  mild {v['mild_seven']}/{v['mild']}"
              f"  matched {v['matched_seven']}/{v['matched']} vs {v['expected']:.2f}")
    mk = [k for k in keys if per[k]["matched"]]
    diffs = {k: per[k]["matched_seven"] - per[k]["expected"] for k in mk}
    up, down = sum(d > 1e-12 for d in diffs.values()), sum(d < -1e-12 for d in diffs.values())
    print(f"Date keys with O > E: {up}, O < E: {down}, equal: {len(mk) - up - down}")

    rng = random.Random(SEED)
    boot = sorted(sum(diffs[rng.choice(mk)] for _ in mk) for _ in range(BOOT)) if mk else [0]
    print(f"Bootstrap over {len(mk)} date keys (seed {SEED}, {BOOT}): 95% interval for O - E "
          f"[{boot[int(.025 * BOOT)]:.2f}, {boot[int(.975 * BOOT) - 1]:.2f}]")
    print("Leave one date key out, O - E:")
    for k in mk:
        print(f"  without {k[0]} {k[1]}: {o - e - diffs[k]:+.2f}")
    probs = [p for v in per.values() for p in v["probs"]]
    nonzero = sum(p > 0 for p in probs)
    print(f"Poisson-binomial P(X >= {o}) from peer fractions: {poisson_binomial_tail(probs, o):.4f} "
          f"(degenerate: only {nonzero} of {len(probs)} cases have a nonzero peer fraction, "
          f"so X can be at most {nonzero}; not evidence)")
    slots = Counter(p["clicks"] for cs in groups.values() for c in cs if c["kind"] == "sharp" for p in c["peers"])
    print("Peer slots by click count:", ", ".join(f"{k} clicks {v}" for k, v in sorted(slots.items())))

    for label, f in (("era", era), ("location", lambda k: k[1])):
        print(f"\nBy {label}:")
        split = defaultdict(list)
        for k in per:
            split[f(k)].append(k)
        for name, ks in sorted(split.items()):
            s = totals(per, ks)
            if s["sharp"]:
                print(f"  {name:10s} sharp {s['sharp_seven']}/{s['sharp']}  mild {s['mild_seven']}/{s['mild']}"
                      f"  matched {s['matched_seven']}/{s['matched']} vs {s['expected']:.2f}")

    # Frozen decision, in the plan's order.
    drop = max(mk, key=lambda k: diffs[k]) if mk else None
    o_drop = o - e - (diffs[drop] if drop else 0)
    if m < 10 or len(mk) < 4:
        verdict = "INCONCLUSIVE (underpowered: < 10 matched cases or < 4 date keys)"
    elif o >= 2 * e and o - e >= 3 and o_drop > 0 and up > down:
        verdict = "TRANSFER HOLDS"
    elif o - e <= 1 or o <= 1.25 * e:
        verdict = "TRANSFER FAILS"
    else:
        verdict = "INCONCLUSIVE"
    print(f"\nChecks: O >= 2E {o >= 2 * e}; O - E >= 3 {o - e >= 3}; "
          f"O > E without {drop[0] if drop else '-'} {drop[1] if drop else ''} ({o_drop:+.2f}) {o_drop > 0}; "
          f"more dates up than down {up > down}; O - E <= 1 {o - e <= 1}; O <= 1.25E {o <= 1.25 * e}")
    print("VERDICT:", verdict)

    if cases_out:
        with open(cases_out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["date", "location", "coda", "rec", "unit", "clicks", "gap1_ms", "gap2_ms", "gap3_ms",
                        "ratio", "seven", "peer_codas", "peer_clicks", "peer_fraction_seven"])
            for k in keys:
                for c in groups[k]:
                    if c["kind"] != "sharp":
                        continue
                    g = c["gaps"]
                    peers = c["peers"]
                    w.writerow([k[0], k[1], c["id"], c["rec"], c["unit"], c["clicks"],
                                *(round(1000 * x, 1) for x in g[:3]), round(g[2] / ((g[0] + g[1]) / 2), 3),
                                int(c["seven"]), " ".join(p["id"] for p in peers),
                                " ".join(str(p["clicks"]) for p in peers),
                                round(sum(p["seven"] for p in peers) / len(peers), 4) if peers else ""])
    if by_date_out:
        with open(by_date_out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["date", "location", "era", "sharp", "sharp_seven", "mild", "mild_seven",
                        "matched", "matched_seven", "expected_sixths"])
            for k in sorted(per):
                v = per[k]
                w.writerow([k[0], k[1], era(k), v["sharp"], v["sharp_seven"], v["mild"], v["mild_seven"],
                            v["matched"], v["matched_seven"], v["expected_sixths"]])


def report_followups(path):
    """Exploratory, chosen after the planned verdict was printed. Never replaces it."""
    print("\nFOLLOW-UPS (exploratory, chosen after seeing the planned result)")
    # A. Same-day grouping: blank-location 2018 rows are DSWP files from days that also
    #    have DOM-labelled rows, so the frozen key split two days in two.
    groups, n, _ = vachon(path, day_only=True)
    per = score_groups(groups)
    t = totals(per)
    mk = [k for k, v in per.items() if v["matched"]]
    up = sum(per[k]["matched_seven"] > per[k]["expected"] + 1e-12 for k in mk)
    down = sum(per[k]["matched_seven"] < per[k]["expected"] - 1e-12 for k in mk)
    print(f"A. Group by day only: sharp {t['sharp_seven']}/{t['sharp']}, mild {t['mild_seven']}/{t['mild']}, "
          f"matched {t['matched_seven']}/{t['matched']} vs {t['expected']:.2f} on {len(mk)} days "
          f"(up {up}, down {down}); duplicates removed {n['duplicate view']}")
    # B. Weaker-structure null: every other kept coda with >= 4 clicks on the same date key,
    #    whatever its opening. Asks whether sharp openings merely mark days with long codas.
    groups, n, everyone = vachon(path)
    o = e = 0.0
    cases = 0
    for key, codas in groups.items():
        for c in codas:
            if c["kind"] != "sharp":
                continue
            pool = list(everyone[key])
            pool.remove(c["clicks"])
            pool = [x for x in pool if x >= 4]
            if pool:
                cases += 1
                o += c["seven"]
                e += sum(x >= 7 for x in pool) / len(pool)
    print(f"B. Sharp vs all other same-date-key codas with >= 4 clicks: {int(o)}/{cases} vs {e:.2f} expected")
    # C. Equal weight per date key (each matched date counts once).
    per = score_groups(groups)
    mk = [k for k, v in per.items() if v["matched"]]
    obs = sum(per[k]["matched_seven"] / per[k]["matched"] for k in mk) / len(mk)
    ref = sum(per[k]["expected"] / per[k]["matched"] for k in mk) / len(mk)
    print(f"C. Equal weight per matched date key ({len(mk)}): {obs:.1%} vs {ref:.1%}")
    # D. Recording source, read from the REC file name (added at the finalizing stage
    #    after the independent check flagged that all 2018-2020 hits are DSWP18 files).
    def source(c):
        if era(c["key"]) == "1981-1995":
            return "1981-1995 numeric REC"
        return "DSWP18 files" if c["rec"].startswith("DSWP18") else "other 2018-2020 (survey, ST_, DSWP19)"
    split = defaultdict(Counter)
    for codas in groups.values():
        for c in codas:
            if c["kind"] != "sharp":
                continue
            s = split[source(c)]
            s["sharp"] += 1
            s["sharp_seven"] += c["seven"]
            if c["peers"]:
                s["matched"] += 1
                s["matched_seven"] += c["seven"]
                s["expected"] += sum(p["seven"] for p in c["peers"]) / len(c["peers"])
    print("D. By recording source (sharp seven/n, matched seven/n vs E):")
    for name, s in sorted(split.items()):
        print(f"  {name:38s} {s['sharp_seven']}/{s['sharp']}  {s['matched_seven']}/{s['matched']} vs {s['expected']:.2f}")


def report_units(path):
    """Descriptive, added in review after the outcome was known. Lists the unit labels as
    recorded in sheet FULL (SGUnit and FVUnit separately, no fallback, blanks shown as
    blank) for each matched date key. The labels do not enter the score and cannot show
    how many independent groups of whales are involved."""
    def show(values):
        c = Counter(v or "(blank)" for v in values)
        return ", ".join(f"{k} x{v}" for k, v in sorted(c.items()))
    groups, _, _ = vachon(path)
    per = score_groups(groups)
    mk = sorted(k for k, v in per.items() if v["matched"])
    hits = sum(per[k]["matched_seven"] > 0 for k in mk)
    print(f"\nUNIT LABELS (descriptive, added in review): {len(mk)} matched date keys, {hits} with a hit")
    for k in mk:
        sharp = [c for c in groups[k] if c["kind"] == "sharp" and c["peers"]]
        hit = [c for c in sharp if c["seven"]]
        peers = {id(p): p for c in sharp for p in c["peers"]}.values()
        print(f"  {k[0]} {k[1]:8s} matched {per[k]['matched_seven']}/{per[k]['matched']}")
        print(f"    matched sharp  SGUnit: {show(c['sg'] for c in sharp)}; FVUnit: {show(c['fv'] for c in sharp)}")
        if hit:
            print(f"    hits           SGUnit: {show(c['sg'] for c in hit)}; FVUnit: {show(c['fv'] for c in hit)}")
        print(f"    distinct peers SGUnit: {show(p['sg'] for p in peers)}; FVUnit: {show(p['fv'] for p in peers)}")


def report_dominica(path):
    groups, n = dominica_older(path)
    per = score_groups(groups)
    t = totals(per)
    print(f"S01 older Dominica 2005-2012 ({n['rows']} rows): sharp {t['sharp_seven']}/{t['sharp']}, "
          f"mild {t['mild_seven']}/{t['mild']}, matched {t['matched_seven']}/{t['matched']} "
          f"vs {t['expected']:.2f}  (published: 4/11, 6/271, 4/7 vs 1)")


def report_med(path):
    n = med_structure(path)
    locs = sorted({k[1] for k in n if isinstance(k, tuple)})
    print(f"S28M Mediterranean: clicks {n['min clicks']}-{n['max clicks']}")
    for loc in locs:
        print(f"  {loc}: codas {n['codas', loc]}, >=9 clicks {n['>=9 clicks', loc]}, "
              f"W01 opening {n['W01 opening', loc]}, W04 mild {n['W04 mild', loc]}, W04 sharp {n['W04 sharp', loc]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in HASHES:
        ap.add_argument("--" + name, type=Path)
    ap.add_argument("--cases", type=Path)
    ap.add_argument("--by-date", type=Path)
    ap.add_argument("--followups", action="store_true", help="exploratory checks after the verdict")
    ap.add_argument("--units", action="store_true", help="unit labels per matched date (added in review)")
    a = ap.parse_args()
    if not (a.vachon or a.dominica or a.med):
        ap.error("Provide at least one source. See experiments/README.md")
    for name in HASHES:
        if getattr(a, name):
            check(name, getattr(a, name))
    if a.med:
        report_med(a.med)
    if a.dominica:
        report_dominica(a.dominica)
    if a.vachon:
        report_vachon(a.vachon, a.cases, a.by_date)
        if a.followups:
            report_followups(a.vachon)
        if a.units:
            report_units(a.vachon)

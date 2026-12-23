"""POST HOC, after a second independent review (written after the frozen verdict was seen).

Usage:
  python3 -I experiments/s62r_seven_ceiling_review2.py XLS_DIR WAV_DIR DOMINICA_CODAS_CSV

Not in the plan; the plan, the scorer and its recorded output are unchanged. Imports
w04_remote, remote_shortage, s62r_seven_merge and s62r_seven_ceiling unchanged, takes
eligibility and counts from the scorer's row_record(), and prints:

  A. sheet facts: rows by click count, sheet widths, untested shares;
  B. S01 DominicaCodas.csv sevens and eights by year range, and the expected
     after-minus-decoy excess if sevens were cut longer codas (arithmetic);
  C. window lengths and matches at the row's own rhythm on both sides;
  D. the decoy at the same length as the after window;
  E. resampling groups that follow the documented recording day;
  F. rows annotated twice (shared clicks) and the counts without the later row.

Replaced post hoc after a third review: E's third grouping ("203..205, 213 and 221..225")
puts 203, 203b and 203c on 13 March against their file numbers (S120 dates their
neighbours 202 and 204 to 11 March). s62r_seven_ceiling_review3.py, section H, gives the
grouping by file number (205, 213 and 221..225). This script is left as it was run.

The DOMINICA_CODAS_CSV is S01's DominicaCodas.csv (checked by SHA-256).
"""
import csv
import hashlib
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import xlrd  # noqa: E402

import remote_shortage as rs  # noqa: E402
import s62r_seven_ceiling as sc  # noqa: E402
import s62r_seven_merge as sm  # noqa: E402
import w04_remote as w4  # noqa: E402

DOMINICA_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BAND = (0.85, 1.15)      # "at the row's rhythm": match distance / gap
EXACT = 0.0005           # within half of the sheets' 1 ms time step
SHARE_TOL = 0.002        # a click is shared if two rows list it within 2 ms (#1058's tolerance)
SHARE_MIN = 4            # rows sharing this many clicks are treated as one coda annotated twice
DAY = "CETI23-203..205"  # file-number group holding CETI23-205


def tag(r):
    return f"{r['file'].replace('CETI23-', '')}:{r['row']}"


# ---------------------------------------------------------------- A. sheets

def sheet_facts(xls_dir, recs):
    raw = list(w4.read_rows(xls_dir))  # hash-checked against paired-opening.sha256
    by_n = Counter(len(t) for _, _, t in raw)
    print(f"A. rows in the 33 sheets: {len(raw)}; by click count {dict(sorted(by_n.items()))}; "
          f"rows with >= 9 clicks {sum(v for k, v in by_n.items() if k >= 9)}")
    widths = {name: xlrd.open_workbook(str(Path(xls_dir) / f"{name}.xls")).sheet_by_index(0).ncols
              for name in sorted({f for f, _, _ in raw})}
    w = list(widths.values())
    print(f"   sheet width (columns): <= 7 in {sum(x <= 7 for x in w)} of {len(w)} "
          f"(exactly 7: {sum(x == 7 for x in w)}, narrower: {sum(x < 7 for x in w)}); "
          f"wider: {', '.join(f'{k} ({v})' for k, v in widths.items() if v > 7)}")
    for n in (5, 6, 7):
        s = [r["status"] for r in recs if r["n"] == n]
        out = len(s) - s.count("ok")
        print(f"   n={n}: kept {len(s)}, untested {out} ({out / len(s):.1%}: ipi {s.count('ipi')}, "
              f"edge {s.count('edge')}, window {s.count('window')})")
    return raw


# ---------------------------------------------------------------- B. catalogue arithmetic

def catalogue(path, recs, sevens):
    p = Path(path)
    if hashlib.sha256(p.read_bytes()).hexdigest() != DOMINICA_SHA256:
        raise SystemExit("DominicaCodas.csv differs from the SHA-256 in SOURCES.md")
    with p.open(newline="", encoding="utf-8-sig") as f:
        rows = [(int(r["Date"][-4:]), int(float(r["nClicks"]))) for r in csv.DictReader(f)]
    ok7 = [r for r in recs if r["n"] == 7 and r["status"] == "ok"]
    rec7 = [r["recall"] for r in ok7]
    recall = sum(x is True for x in rec7) / sum(x in (True, False) for x in rec7)
    d7 = sum(r["before"] > 0 for r in ok7) / len(ok7)
    print(f"\nB. S01 DominicaCodas.csv: {len(rows)} codas, years {min(y for y, _ in rows)}-{max(y for y, _ in rows)} "
          f"({', '.join(str(y) for y in sorted({y for y, _ in rows}))})")
    for label, lo, hi in (("all rows", 0, 9999), ("2005-2012 rows", 2005, 2012)):
        c = Counter(n for y, n in rows if lo <= y <= hi)
        long_ = sum(v for k, v in c.items() if k >= 8)
        share = long_ / (c[7] + long_)
        print(f"   {label}: sevens {c[7]}, eights {c[8]}, >= 8 clicks {long_}; eights expected for "
              f"{sevens} S62R sevens {sevens * c[8] / c[7]:.1f}; share >= 8 among >= 7 {share:.3f}")
        print(f"      expected after-minus-decoy excess if sevens were cut: share x recall7 x (1 - d7) = "
              f"{share:.3f} x {recall:.3f} x (1 - {d7:.3f}) = {share * recall * (1 - d7):+.3f} "
              f"(without the decoy term {share * recall:+.3f})")


# ---------------------------------------------------------------- C, D. windows and rhythm

def band_p(gap, w0, w1):
    a, b = max(w0, BAND[0] * gap), min(w1, BAND[1] * gap)
    return max(0.0, b - a) / (w1 - w0)


def rhythm(ok):
    print("\nC. Window length L (after window 20 ms to L; decoy 20 ms to L + 20 ms) and matches at "
          f"{BAND[0]}-{BAND[1]} x the adjacent gap (last gap after the end, first gap before the start)")
    for n in (5, 6, 7):
        e = [r for r in ok if r["n"] == n]
        print(f"  n={n}: eligible {len(e)}, median L {statistics.median(r['L'] for r in e) * 1000:.0f} ms")
        for side in ("after", "before"):
            rows = hit = 0
            exp = 0.0
            files, exact = Counter(), []
            for r in e:
                t = r["t"]
                if side == "after":
                    gap, d, w0, w1 = t[-1] - t[-2], [x - t[-1] for x in r["am"]], 0.020, r["L"]
                else:
                    gap, d, w0, w1 = t[1] - t[0], [t[0] - x for x in r["bm"]], 0.020, 0.020 + r["L"]
                if not d:
                    continue
                rows += 1
                if any(BAND[0] <= x / gap <= BAND[1] for x in d):
                    hit += 1
                    files[r["file"]] += 1
                if any(abs(x - gap) <= EXACT for x in d):
                    exact.append(tag(r))
                exp += 1 - (1 - band_p(gap, w0, w1)) ** len(d)
            print(f"    {side:6}: rows with a match {rows}; with one at the rhythm {hit} "
                  f"(if spread evenly over the window {exp:.1f}); files {len(files)}; "
                  f"within 0.5 ms of the gap {len(exact)} {exact}")
    print("\nD. Decoy at the after window's length (20 ms to L before the first click)")
    for n in (5, 6, 7):
        e = [r for r in ok if r["n"] == n]
        a = sum(r["after"] > 0 for r in e)
        b = sum(r["before"] > 0 for r in e)
        b_eq = sum(any(r["t"][0] - x <= r["L"] for x in r["bm"]) for r in e)
        print(f"  n={n}: after {a}, decoy {b}, equal-length decoy {b_eq}; r-d {(a - b) / len(e):+.4f} "
              f"-> {(a - b_eq) / len(e):+.4f}")


# ---------------------------------------------------------------- E, F. resampling

def resample(recs, label):
    """Scorer's bootstrap, leave-one-group-out, per-group rule and verdict on recs['group']."""
    gl = sorted({r["group"] for r in recs})
    gr = {g: [r for r in recs if r["group"] == g] for g in gl}
    out, D, did, _ = sc.stats(recs)
    rng = random.Random(sc.SEED)
    boots = []
    for _ in range(sc.DRAWS):
        pick = [x for _ in gl for x in gr[rng.choice(gl)]]
        o, dd, _, _ = sc.stats(pick)
        if o[6][2] and o[7][2]:
            boots.append(dd)
    boots.sort()
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    logo = sorted((sc.stats([r for r in recs if r["group"] != g])[1], g) for g in gl)
    elig = pos = 0
    for g in gl:
        o, dd, _, _ = sc.stats(gr[g])
        if o[6][2] >= 3 and o[7][2] >= 3:
            elig += 1
            pos += dd > 0
    ok = [r for r in recs if r["status"] == "ok"]
    rec = {n: [r["recall"] for r in ok if r["n"] == n] for n in (6, 7)}
    gate = all(sum(x is True for x in v) / sum(x in (True, False) for x in v) >= sc.GATE for v in rec.values())
    if not gate:
        verdict = "NO VERDICT (instrument)"
    elif D >= sc.THRESH and lo > 0 and did > 0 and elig and pos * 3 >= 2 * elig:
        verdict = "TRUNCATION SUPPORTED"
    elif hi < sc.THRESH:
        verdict = "NOT SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"
    # after minus decoy for sevens, resampled as in s62r_seven_ceiling_posthoc.py
    gl7 = sorted({r["group"] for r in ok})
    g7 = defaultdict(list)
    for r in ok:
        if r["n"] == 7:
            g7[r["group"]].append(r)
    rng = random.Random(sc.SEED)
    b7 = []
    for _ in range(sc.DRAWS):
        pick = [x for _ in gl7 for x in g7.get(rng.choice(gl7), [])]
        if pick:
            b7.append((sum(x["after"] > 0 for x in pick) - sum(x["before"] > 0 for x in pick)) / len(pick))
    b7.sort()
    big = max(gl, key=lambda g: sum(1 for r in gr[g] if r["status"] == "ok" and r["n"] == 7))
    n_big = {n: sum(1 for r in gr[big] if r["status"] == "ok" and r["n"] == n) for n in (6, 7)}
    print(f"  {label}: groups {len(gl)}; sixes {out[6][0]}/{out[6][2]}, sevens {out[7][0]}/{out[7][2]}; "
          f"D {D:+.4f}, bootstrap 95% [{lo:+.4f}, {hi:+.4f}] ({len(boots)} draws); "
          f"leave one out {logo[0][0]:+.4f} (without {logo[0][1]}) to {logo[-1][0]:+.4f} (without {logo[-1][1]}); "
          f"DiD {did:+.4f}; groups D>0 {pos}/{elig}; VERDICT {verdict}")
    print(f"      most sevens: {big} with {n_big[7]} of {out[7][2]} sevens and {n_big[6]} of {out[6][2]} sixes; "
          f"sevens r-d {(sum(r['after'] > 0 for r in ok if r['n'] == 7) - sum(r['before'] > 0 for r in ok if r['n'] == 7)) / out[7][2]:+.4f} "
          f"[{b7[int(0.025 * len(b7))]:+.4f}, {b7[int(0.975 * len(b7)) - 1]:+.4f}]")


def groupings(recs):
    print("\nE. Resampling groups. T-1056's page dates CETI23-205 and 225 (unit R) to 13 March 2023 from S120;"
          " recording numbers put them in different groups.")
    base = rs.merged({r["enc"] for r in recs})
    variants = (
        ("as scored (recording numbers at most 5 apart)", lambda e: base[e]),
        ("CETI23-205 joined to 221..225 (documented day)",
         lambda e: "CETI23-205+221..225" if e == "CETI23-205" or base[e] == "CETI23-221..225" else base[e]),
        # Replaced (third review): see the docstring and s62r_seven_ceiling_review3.py, section H.
        ("203..205, 213 and 221..225 as one day (inferred dates)",
         lambda e: "CETI23-13-March" if base[e] in (DAY, "CETI23-213", "CETI23-221..225") else base[e]),
    )
    for label, f in variants:
        for r in recs:
            r["group"] = f(r["enc"])
        resample(recs, label)
    for r in recs:
        r["group"] = base[r["enc"]]
    g = [r for r in recs if r["group"] == "CETI23-221..225" and r["status"] == "ok"]
    print("  inside CETI23-221..225: " + "; ".join(
        f"n={n} after {sum(r['after'] > 0 for r in g if r['n'] == n)}/{sum(1 for r in g if r['n'] == n)}, "
        f"decoy {sum(r['before'] > 0 for r in g if r['n'] == n)}" for n in (5, 6, 7)))


def shared(a, b):
    return sum(1 for x in a if any(abs(x - y) < SHARE_TOL for y in b))


def duplicates(recs, raw):
    print("\nF. Rows annotated twice")
    sheet = defaultdict(list)
    for f, i, t in raw:
        sheet[f].append((i, t))
    for f, rows in sorted(sheet.items()):
        rep = sum(1 for k, (_, t) in enumerate(rows) if any(shared(t, u) == len(t) for _, u in rows[:k]))
        if rep >= 5:
            first = next(i for k, (i, t) in enumerate(rows) if any(shared(t, u) == len(t) for _, u in rows[:k]))
            print(f"  {f}: {len(rows)} rows; {rep} repeat every click of an earlier row (first at row {first}); "
                  f"rows 0-{first - 1} span {min(t[0] for i, t in rows if i < first):.1f}-"
                  f"{max(t[-1] for i, t in rows if i < first):.1f} s, rows {first}- span "
                  f"{min(t[0] for i, t in rows if i >= first):.1f}-{max(t[-1] for i, t in rows if i >= first):.1f} s")
    by = defaultdict(list)
    for r in recs:
        by[r["file"]].append(r)
    pairs = []
    for f, rs_ in by.items():
        for i, a in enumerate(rs_):
            for b in rs_[i + 1:]:
                k = shared(a["t"], b["t"])
                if k >= SHARE_MIN - 1:
                    pairs.append((k, a, b))
    pairs.sort(key=lambda p: (-p[0], p[1]["file"], p[1]["row"]))

    def show(r):
        c = "" if r["status"] != "ok" or r["n"] not in (5, 6, 7) else (" continued" if r["after"] else " not continued")
        return f"{tag(r)} (n={r['n']}, {r['status']}{c})"
    print(f"  kept-row pairs in one sheet sharing >= {SHARE_MIN - 1} clicks within 2 ms:")
    for k, a, b in pairs:
        print(f"    {k} shared: {show(a)} and {show(b)}")
    cont = [r for r in recs if r["status"] == "ok" and r["after"] > 0 and r["n"] in (6, 7)]
    firsts = [r for r in recs if r["status"] == "ok" and r["after"] > 0 and r["n"] in (5, 6, 7)]
    sh = [tag(r) for r in cont if any(o is not r and o["file"] == r["file"] and abs(o["first_after"] + o["t"][-1]
                                      - r["first_after"] - r["t"][-1]) < 0.001 for o in firsts)]
    print(f"  continued sixes and sevens whose earliest match is another row's earliest match: {sh}")
    print("  without the later row of each pair (same resampling as the scorer):")
    for k_min, elig_only, label in ((SHARE_MIN, False, f">= {SHARE_MIN} shared, any kept rows"),
                                    (SHARE_MIN, True, f">= {SHARE_MIN} shared, both rows eligible (any click count)"),
                                    (SHARE_MIN - 1, False, f">= {SHARE_MIN - 1} shared, any kept rows")):
        drop = set()
        for k, a, b in pairs:
            if k >= k_min and (not elig_only or (a["status"] == "ok" and b["status"] == "ok")):
                drop.add(id(b) if b["row"] > a["row"] else id(a))
        kept = [r for r in recs if id(r) not in drop]
        five = sc.stats(kept)[0][5]
        print(f"   {label}: dropped {sorted(tag(r) for r in recs if id(r) in drop)}; fives {five[0]}/{five[2]}")
        resample(kept, "     ")


def main(xls_dir, wav_dir, dominica):
    rows, _, _ = w4.build(xls_dir)
    times = sm.times_of(xls_dir)
    raw_clicks = sm.raw_clicks_by_file(xls_dir)
    want = sm.wav_manifest()
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    recs = []
    for f in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, f, want)
        for r in by_file[f]:
            t = times[f"{f}:{r['row']}"]
            rec = sc.row_record(y, rate, t, raw_clicks[f], f, r["row"])
            rec.update(t=list(t), enc=rs.encounter(f), overlap=r["overlap"])
            if rec["status"] == "ok":
                ms = [sm.click_measure(y, rate, x) for x in t]
                _, a = sc.search(y, rate, t, ms, raw_clicks[f])
                _, b = sc.search(y, rate, t, ms, raw_clicks[f], before=True)
                rec["am"], rec["bm"] = sc.matches(a, rec["ipi"]), sc.matches(b, rec["ipi"])
                assert (len(rec["am"]), len(rec["bm"])) == (rec["after"], rec["before"])
            recs.append(rec)
    ok = [r for r in recs if r["status"] == "ok" and r["n"] in (5, 6, 7)]
    raw = sheet_facts(xls_dir, recs)
    catalogue(dominica, recs, sum(1 for _, _, t in raw if len(t) == 7))
    rhythm(ok)
    groupings(recs)
    duplicates(recs, raw)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])

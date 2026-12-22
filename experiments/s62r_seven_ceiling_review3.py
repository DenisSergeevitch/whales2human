"""POST HOC, after a third independent review (written after the frozen verdict and both
earlier reviews were seen).

Usage:
  python3 -I experiments/s62r_seven_ceiling_review3.py XLS_DIR WAV_DIR

Not in the plan; the plan, the scorer and the earlier recorded outputs are unchanged.
Imports w04_remote, remote_shortage, s62r_seven_merge, s62r_seven_ceiling and
s62r_seven_ceiling_review2 unchanged, takes eligibility and counts from the scorer's
row_record() (5-, 6- and 7-click rows only; every resampling group holds such rows), and
prints:

  G. seven-click rows in the sheets: exact repeats, the two annotation passes of
     CETI23-037 and CETI23-224, re-annotations, and the count without them;
  H. the scorer's bootstrap with the recording day that the file numbers give:
     CETI23-205 and 225 (13 March 2023 in S120, as quoted on T-1056's page) with the
     recordings numbered between them (213, 213b, 221..224) as one group; 203, 203b and
     203c stay apart (S120 dates their neighbours 202 and 204 to 11 March);
  I. rows with a match at the row's rhythm, marked when the row belongs to a pair of
     kept rows that share four or more clicks, and a check that no match lies within
     5 ms of any annotated click of the 1,184 raw rows.

Files are measured in parallel worker processes; results do not depend on their order.
"""
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import remote_shortage as rs  # noqa: E402
import s62r_seven_ceiling as sc  # noqa: E402
import s62r_seven_ceiling_review2 as r2  # noqa: E402
import s62r_seven_merge as sm  # noqa: E402
import w04_remote as w4  # noqa: E402

# S01 counts used for expected eights: DominicaCodas.csv as printed by review2 section B
# (2005-2016 and 2005-2012 rows) and the dialogue table as quoted on the result page.
RATIOS = (("DominicaCodas.csv 2005-2016", 405, 275), ("DominicaCodas.csv 2005-2012", 321, 180),
          ("dialogue table", 88, 91))
DAY_LABEL = "CETI23-205+213+221..225"


def file_records(job):
    """Scorer records, plus match times, for the 5-, 6- and 7-click kept rows of one file."""
    wav_dir, f, rows, raw = job
    want = sm.wav_manifest()
    y, rate = sm.load_wav(wav_dir, f, want)
    out = []
    for row, t in rows:
        rec = sc.row_record(y, rate, t, raw, f, row)
        rec.update(t=list(t), enc=rs.encounter(f))
        if rec["status"] == "ok":
            ms = [sm.click_measure(y, rate, x) for x in t]
            _, a = sc.search(y, rate, t, ms, raw)
            _, b = sc.search(y, rate, t, ms, raw, before=True)
            rec["am"], rec["bm"] = sc.matches(a, rec["ipi"]), sc.matches(b, rec["ipi"])
            assert (len(rec["am"]), len(rec["bm"])) == (rec["after"], rec["before"])
        out.append(rec)
    return f, out


# ---------------------------------------------------------------- G. sevens in the sheets

def passes(raw):
    """Sheets in which five or more rows repeat every click of an earlier row: first such row."""
    sheet = defaultdict(list)
    for f, i, t in raw:
        sheet[f].append((i, t))
    out = {}
    for f, rows in sheet.items():
        rep = [i for k, (i, t) in enumerate(rows) if any(r2.shared(t, u) == len(t) for _, u in rows[:k])]
        if len(rep) >= 5:
            out[f] = rep[0]
    return sheet, out


def sevens(raw, kept_rows, dropped, recs):
    sheet, second = passes(raw)
    n_raw = Counter(len(t) for _, _, t in raw)
    print(f"G. raw rows by click count: sevens {n_raw[7]}, eights {n_raw[8]}")
    rep7 = [f"{f.replace('CETI23-', '')}:{i}" for f, rows in sorted(sheet.items()) for k, (i, t) in enumerate(rows)
            if len(t) == 7 and any(r2.shared(t, u) == 7 for _, u in rows[:k])]
    n_of = {f"{f}:{i}": len(t) for f, i, t in raw}
    drop7 = [a.replace("CETI23-", "") for a, _ in dropped if n_of[a] == 7]
    print(f"   sevens repeating every click of an earlier row in their sheet: {len(rep7)} {rep7}")
    print(f"   sevens dropped by #1058's duplicate rule: {len(drop7)} {drop7}; same rows: {sorted(rep7) == sorted(drop7)}")
    status = {(r["file"], r["row"]): r["status"] for r in recs}
    for f, first in sorted(second.items()):
        rows = sheet[f]
        early, late = [(i, t) for i, t in rows if i < first], [(i, t) for i, t in rows if i >= first]
        rep = [i for i, t in late if any(r2.shared(t, u) == len(t) for _, u in early)]
        unrep = [i for i, t in early if not any(r2.shared(u, t) == len(t) for _, u in late)]
        new = [f"{i} (n={len(t)}, {t[0]:.1f} s)" for i, t in late if i not in rep]
        print(f"   {f}: second pass from row {first}; rows 0-{first - 1}: {len(early)} "
              f"({dict(sorted(Counter(len(t) for _, t in early).items()))}), rows {first}-: {len(late)} "
              f"({dict(sorted(Counter(len(t) for _, t in late).items()))}); {len(rep)} repeat every click of a "
              f"first-pass row; not repeating one: {new}; first-pass rows not repeated in full: {len(unrep)}")
        s7 = [f"{i} ({status.get((f, i), 'dropped')})" for i, t in rows if len(t) == 7]
        print(f"      sevens and their status: {s7}")
    kept = {(r["file"], r["row"]) for r in kept_rows}
    re7, other = defaultdict(list), defaultdict(list)
    for f, rows in sorted(sheet.items()):
        for k, (i, t) in enumerate(rows):
            if len(t) != 7 or (f, i) not in kept:
                continue
            for j, u in rows[:k]:
                s = r2.shared(t, u)
                if (f, j) in kept and s >= r2.SHARE_MIN:
                    tag = f"{f.replace('CETI23-', '')}:{i}"
                    to = re7 if f in second and i >= second[f] and j < second[f] else other
                    to[tag].append(f"{j} (n={len(u)}, {s} shared)")
    print(f"   kept sevens in a second pass sharing >= {r2.SHARE_MIN} clicks with a first-pass kept row: {dict(re7)}")
    print(f"   other kept sevens sharing >= {r2.SHARE_MIN} clicks with an earlier kept row: {dict(other)}")
    distinct = n_raw[7] - len(rep7) - len(re7)
    print(f"   sevens without the second passes' repeats: {n_raw[7]} - {len(rep7)} - {len(re7)} = {distinct}")
    for label, a, b in RATIOS:
        print(f"      eights expected at the {label} ratio ({a} sevens, {b} eights): "
              f"{n_raw[7]} sevens {n_raw[7] * b / a:.1f}, {distinct} sevens {distinct * b / a:.1f}")


# ---------------------------------------------------------------- H. day grouping

def day_grouping(recs):
    base = rs.merged({r["enc"] for r in recs})
    print("\nH. Resampling groups (scorer's bootstrap, seed and draws; other labels give other draws)")
    for r in recs:
        r["group"] = base[r["enc"]]
    r2.resample(recs, "as scored (recording numbers at most 5 apart)")

    def day(e):
        if e == "CETI23-205" or base[e] in ("CETI23-213", "CETI23-221..225"):
            return DAY_LABEL
        return e if base[e] == "CETI23-203..205" else base[e]
    for r in recs:
        r["group"] = day(r["enc"])
    r2.resample(recs, "13 March by file numbers: 205, 213, 213b and 221..225 together; 203, 203b, 203c apart")
    ok = [r for r in recs if r["status"] == "ok"]
    per = defaultdict(Counter)
    for r in ok:
        if r["group"] == DAY_LABEL and r["n"] in (6, 7):
            per[r["file"].replace("CETI23-", "")][r["n"]] += 1
    print("      eligible sixes and sevens per file in that group: "
          + "; ".join(f"{f} {c[6]}/{c[7]}" for f, c in sorted(per.items())))
    for r in recs:
        r["group"] = base[r["enc"]]


# ---------------------------------------------------------------- I. rhythm and duplicates

def rhythm(recs, kept_rows, times, raw_clicks):
    by = defaultdict(list)
    for r in kept_rows:
        by[r["file"]].append(r["row"])
    partner = defaultdict(list)
    for f, rows in by.items():
        for k, i in enumerate(rows):
            for j in rows[k + 1:]:
                s = r2.shared(times[f"{f}:{i}"], times[f"{f}:{j}"])
                if s >= r2.SHARE_MIN:
                    a, b = f"{f.replace('CETI23-', '')}:{i}", f"{f.replace('CETI23-', '')}:{j}"
                    partner[a].append(f"{b} ({s})")
                    partner[b].append(f"{a} ({s})")
    print(f"\nI. Rows with a match at {r2.BAND[0]}-{r2.BAND[1]} x the adjacent gap; * = in a pair of kept rows "
          f"sharing >= {r2.SHARE_MIN} clicks (partner, shared clicks)")
    for n in (6, 7):
        for side in ("after", "before"):
            hit, exp, exp_rest, star = [], 0.0, 0.0, []
            for r in recs:
                if r["status"] != "ok" or r["n"] != n:
                    continue
                t = r["t"]
                if side == "after":
                    gap, d, w0, w1 = t[-1] - t[-2], [x - t[-1] for x in r["am"]], 0.020, r["L"]
                else:
                    gap, d, w0, w1 = t[1] - t[0], [t[0] - x for x in r["bm"]], 0.020, 0.020 + r["L"]
                if not d:
                    continue
                tag = r2.tag(r)
                e = 1 - (1 - r2.band_p(gap, w0, w1)) ** len(d)
                exp += e
                exp_rest += 0 if tag in partner else e
                if any(r2.BAND[0] <= x / gap <= r2.BAND[1] for x in d):
                    hit.append(tag + ("*" if tag in partner else ""))
                    if tag in partner:
                        star.append(f"{tag} with {', '.join(partner[tag])}")
            rest = [h for h in hit if not h.endswith("*")]
            print(f"  n={n} {side:6}: {len(hit)} (if spread evenly {exp:.1f}) {hit}")
            print(f"      in a pair: {star}; without them {len(rest)} (if spread evenly {exp_rest:.1f})")
    near = []
    for r in recs:
        if r["status"] == "ok" and r["n"] in (6, 7):
            for x in r["am"] + r["bm"]:
                near.append(float(np.min(np.abs(raw_clicks[r["file"]] - x))))
    n_clicks = sum(len(v) for v in raw_clicks.values())
    print(f"  matches of eligible sixes and sevens: {len(near)}; closest annotated click (any of the {n_clicks} "
          f"click times of the raw rows in the same sheet) {min(near) * 1000:.1f} ms; all >= 5 ms: "
          f"{min(near) >= sc.NEAR}")


def main(xls_dir, wav_dir):
    kept_rows, dropped, _ = w4.build(xls_dir)
    raw = list(w4.read_rows(xls_dir))
    times = sm.times_of(xls_dir)
    raw_clicks = sm.raw_clicks_by_file(xls_dir)
    by_file = defaultdict(list)
    for r in kept_rows:
        if r["n"] in (5, 6, 7):
            by_file[r["file"]].append((r["row"], times[f"{r['file']}:{r['row']}"]))
    jobs = [(wav_dir, f, by_file[f], raw_clicks[f]) for f in sorted(by_file)]
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        done = dict(pool.map(file_records, jobs))
    recs = [x for f in sorted(done) for x in done[f]]
    print(f"rows measured: {len(recs)} (kept 5-, 6- and 7-click rows); eligible "
          + ", ".join(f"n={n} {sum(1 for r in recs if r['n'] == n and r['status'] == 'ok')}" for n in (5, 6, 7)) + "\n")
    sevens(raw, kept_rows, dropped, recs)
    day_grouping(recs)
    rhythm(recs, kept_rows, times, raw_clicks)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])

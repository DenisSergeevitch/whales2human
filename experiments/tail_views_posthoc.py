"""POST HOC checks on tail_views.py, written 2026-12-26 after an independent review.

Nothing here is part of the frozen plan or changes its verdict. The frozen
program is loaded unchanged for its links and its scoring. New here:

1. the caller-label join. The frozen join uses (REC, TsTo) and loses rows
   whose S01 clock or excerpt name differs from S19A. The repaired join keeps
   every row the frozen join finds. It looks for the others by tag, click
   count, every gap within GAP, and start within START after subtracting the
   clock shift recorded for sw133a in experiments/README.md, without REC.
2. the frozen counts and scoring again with the repaired labels.
3. the largest number of calls these dates could link, whatever the clock.
4. held rows that were not linked, outside and inside the accepted sound-file
   pairs: does the other tag have a marked click at that time, or how far away?
5. what the frozen pass rule would print without its sample minimum, and
   exact bounds that treat the calls as independent.
6. how close the two sets of marks are.

python3 -I experiments/tail_views_posthoc.py --s01 S01.csv --s19a S19A.csv
"""
import argparse
import csv
import importlib.util
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate
from math import comb
from pathlib import Path
from statistics import median

GAP, START = 0.001, 0.002          # s, repaired label join
SHIFT = {"sw133a": 7446.3355}      # s, S01 clock minus S19A clock (#79, #295, #6)
NEAR_TIME = 0.2                    # s, margin of the frozen coverage() check
PAIRS = [("sw091a", "sw091b"), ("sw100a", "sw100b"), ("sw133a", "sw133b")]

spec = importlib.util.spec_from_file_location(
    "tail_views", Path(__file__).resolve().parent / "tail_views.py")
tv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tv)


def read_labels(path):
    by_tag = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(float(r["nClicks"]))
            by_tag[r["Tag"]].append(dict(
                line=line, n=n, t0=float(r["TsTo"]), focal=r["Focal"], on=r["TagOnTime"],
                key=(r["REC"], round(float(r["TsTo"]), 3)),
                gaps=[float(r[f"ICI{i}"]) for i in range(1, min(n, 41))]))  # table ends at ICI40
    return by_tag


def fits(r, labels, shift):
    """S19A rows of the same tag with the same clicks; start checked unless shift is None."""
    gaps = [q - p for p, q in zip(r["times"], r["times"][1:])]
    return [q for q in labels[r["tag"]] if q["n"] == r["n"]
            and all(abs(a - b) <= GAP for a, b in zip(gaps, q["gaps"]))
            and (shift is None or abs(r["times"][0] - shift - q["t0"]) <= START)]


def repaired_join(rows, labels, joined):
    """Labels by line: frozen where the frozen join found a row, else by click times."""
    out, missing, doubt, checked, differ = {}, [], 0, 0, {}
    for r in rows:
        fit = fits(r, labels, SHIFT.get(r["tag"], 0.0))
        if joined[r["line"]]:
            out[r["line"]] = r["focal"]
            if fit:
                checked += 1
                if all(q["focal"] != r["focal"] for q in fit):
                    differ[r["line"]] = fit[0]["focal"]
        elif fit:
            out[r["line"]] = fit[0]["focal"]
            doubt += len(fit) > 1
        else:
            missing.append(r)
    return out, missing, doubt, checked, differ


def credited(value):
    return value.startswith("1")


def quiet(fn, *args):
    buf = StringIO()
    with redirect_stdout(buf):
        fn(*args)
    return buf.getvalue()


def upper(x, n, a=0.05):
    """One-sided exact (Clopper-Pearson) upper bound, calls taken as independent."""
    lo, hi = x / n, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        cdf = sum(comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(x + 1))
        lo, hi = (mid, hi) if cdf > a else (lo, mid)
    return hi


def near_far(links, blank_is_unknown):
    recs = tv.summarize(links)
    if blank_is_unknown:
        for r, c in zip(recs, links):
            if not c[0]["focal"] or not c[1]["focal"]:
                r["near"] = None
    return recs


def label_section(name, rows, links, offsets, labels):
    print(f"\n== {name}: caller labels ==")
    old = {r["line"]: r["focal"] for r in rows}
    by_line = {r["line"]: r for r in rows}
    # Focal can itself be blank, so count frozen joins on the key, not on the value
    keys = {q["key"] for qs in labels.values() for q in qs}
    joined = {r["line"]: (r["rec"], round(r["times"][0], 3)) in keys for r in rows}
    fixed, missing, doubt, checked, differ = repaired_join(rows, labels, joined)
    print("tag      rows  no S19A row, frozen join  no S19A row, repaired join")
    for tag in sorted({r["tag"] for r in rows}):
        rs = [r for r in rows if r["tag"] == tag]
        print(f"{tag}  {len(rs):>5}  {sum(not joined[r['line']] for r in rs):>24}"
              f"  {sum(r['tag'] == tag for r in missing):>26}")
    print(f"all     {len(rows):>5}  {sum(not v for v in joined.values()):>24}  {len(missing):>26}")
    print(f"rows the repair adds: {len(fixed) - sum(joined.values())}, with more than one fit: {doubt}")
    print(f"the repair rule tried on rows the frozen join finds: {checked} fit, {checked - len(differ)} with the same Focal")
    if name == "held":
        d = [r["times"][0] - q["t0"] for r in rows if r["tag"] in SHIFT for q in fits(r, labels, None)]
        print(f"sw133a, S01 start minus S19A start of equal calls, no shift assumed: "
              f"{len(d)} matches, {min(d):.4f} to {max(d):.4f} s")

    files = {o[1] for o in offsets if o[7]} | {o[2] for o in offsets if o[7]}
    for title, table in (("frozen join", old), ("repaired join", fixed)):
        for r in rows:
            r["focal"] = table.get(r["line"], "")
        outside = Counter(r["tag"] for r in rows if credited(r["focal"]) and r["rec"][:9] not in files)
        print(f"\n-- {name}, {title} --")
        print(f"rows credited to the wearer: {sum(credited(r['focal']) for r in rows)}; "
              f"outside every accepted file pair: {sum(outside.values())} {dict(sorted(outside.items()))}")
        print(quiet(tv.coverage, rows, links, offsets), end="")
        for unknown in (False, True):
            recs = near_far(links, unknown)
            k = tv.tallies(recs)
            dates = Counter(r["date"] for r in recs if r["near"])
            u2, _ = tv.boot_upper(recs, lambda t: (t["F"] - t["Nr"]) / t["NF"] if t["NF"] else None)
            print(f"near/far calls, blank label read as {'unknown     ' if unknown else 'not credited'}: "
                  f"NF {k['NF']} {dict(sorted(dates.items()))}, far ends first {k['F']}, near ends first {k['Nr']}, "
                  f"frozen bootstrap upper {u2:+.4f}")
        out = quiet(tv.report, links, False).strip().splitlines()
        print(out[-1])
    if differ:
        # REC and TsTo fit two S19A rows; the frozen join keeps the later one
        for r in rows:
            r["focal"] = differ.get(r["line"], fixed.get(r["line"], ""))
        recs = near_far(links, False)
        k = tv.tallies(recs)
        u2, _ = tv.boot_upper(recs, lambda t: (t["F"] - t["Nr"]) / t["NF"] if t["NF"] else None)
        print(f"\n-- {name}, labels taken by clicks where the two joins differ --")
        for x, focal in sorted(differ.items()):
            r = by_line[x]
            n = sum(q["key"] == (r["rec"], round(r["times"][0], 3)) for q in labels[r["tag"]])
            print(f"row {x} ({r['tag']}): {n} S19A rows with its REC and TsTo, Focal {old[x]} by the frozen join, {focal} by clicks")
        print(f"near/far calls: NF {k['NF']}, far ends first {k['F']}, near ends first {k['Nr']}, "
              f"frozen bootstrap upper {u2:+.4f}")
    for r in rows:
        r["focal"] = old[r["line"]]


def all_shifts(A, B):
    """Every shift that puts at least MIN_MATCH clicks of a row pair within TOL."""
    out = []
    for a in A:
        for b in B:
            for p in a["times"]:
                for q in b["times"]:
                    s = p - q
                    hit = sum(min(abs(t - (u + s)) for u in b["times"]) <= tv.TOL for t in a["times"])
                    if hit >= tv.MIN_MATCH:
                        out.append((s, a["line"], b["line"]))
    return sorted(out)


def ceiling_section(rows, links, offsets, labels):
    print("\n== held: how many calls could be linked at all ==")
    print("For each tag pair, all clock offsets are tried. At the best one (WINDOW either side) count")
    print("rows with a partner sharing MIN_MATCH clicks within TOL. The smaller side bounds the links.")
    linked = Counter((c[0]["tag"], c[1]["tag"]) for c in links)
    total, clocks = 0, {}
    for x, y in PAIRS:
        A, B = [r for r in rows if r["tag"] == x], [r for r in rows if r["tag"] == y]
        sh = all_shifts(A, B)
        starts, ranked = [s[0] for s in sh], []
        for i, (s, _, _) in enumerate(sh):
            part = sh[i:bisect_right(starts, s + 2 * tv.WINDOW)]
            ranked.append((min(len({p[1] for p in part}), len({p[2] for p in part})), s))
        n, s = max(ranked, key=lambda v: (v[0], -v[1]))
        other = max(v[0] for v in ranked if abs(v[1] - s) > 4 * tv.WINDOW)
        total += n
        part = sh[bisect_right(starts, s) - 1:bisect_right(starts, s + 2 * tv.WINDOW)]
        s = clocks[x, y] = median(p[0] for p in part)
        print(f"{x}/{y}: rows {len(A)} and {len(B)}, at most {n} calls near {s:.1f} s "
              f"(best window more than {4 * tv.WINDOW:g} s away: {other}); linked by the frozen program {linked[x, y]}")
    print(f"sum over the three dates: {total}, frozen minimum 100")
    x, y = PAIRS[1]
    on = {t: labels[t][0]["on"] for t in (x, y)}
    sec = {t: sum(int(v) * w for v, w in zip(on[t].split(":"), (3600, 60, 1))) for t in on}
    nominal = sec[y] - sec[x]
    A = [r["times"] for r in rows if r["tag"] == x]
    B = [r["times"] for r in rows if r["tag"] == y]
    gap = min(max(a[0] - (b[-1] + nominal), (b[0] + nominal) - a[-1]) for a in A for b in B)
    print(f"{x}/{y}: TagOnTime {on[x]} and {on[y]}, so {nominal} s apart; "
          f"closest marked calls of the two tags on that clock are {gap:.0f} s apart")

    print("\n== held: rows outside every accepted sound-file pair ==")
    files = {o[1] for o in offsets if o[7]} | {o[2] for o in offsets if o[7]}
    clocks[x, y] = float(nominal)
    for x, y in PAIRS:
        off = clocks[x, y]
        for mine, other, sgn in ((x, y, 1), (y, x, -1)):
            rs = [r for r in rows if r["tag"] == mine and r["rec"][:9] not in files]
            hit = 0
            for r in rs:
                lo, hi = r["times"][0] - NEAR_TIME, r["times"][-1] + NEAR_TIME
                hit += any(lo <= t + sgn * off <= hi for q in rows if q["tag"] == other for t in q["times"])
            print(f"{mine}: {len(rs):>3} rows, {hit} with a marked click of {other} at the same time")
    print("\n== held: rows inside the accepted sound-file pairs that were not linked ==")
    done = {c[i]["line"] for c in links for i in (0, 1)}
    for x, y in PAIRS:
        for mine, other, sgn in ((x, y, 1), (y, x, -1)):
            rs = [r for r in rows if r["tag"] == mine and r["rec"][:9] in files and r["line"] not in done]
            if not rs:
                continue
            marks = [t + sgn * clocks[x, y] for q in rows if q["tag"] == other for t in q["times"]]
            far = sorted(min(max(r["times"][0] - t, t - r["times"][-1], 0.0) for t in marks) for r in rs)
            print(f"{mine}: {len(rs)} rows, {sum(d <= NEAR_TIME for d in far)} with a marked click of {other} "
                  f"at the same time; nearest marked click of {other}: {far[0]:.1f} s to {far[-1]:.0f} s away, "
                  f"median {median(far):.0f} s")
    by_line = {r["line"]: r for r in rows}
    have = {c[0]["line"] for c in links}
    x, y = PAIRS[2]
    lost = {}
    for s, a, b in all_shifts([r for r in rows if r["tag"] == x], [r for r in rows if r["tag"] == y]):
        if abs(s - clocks[x, y]) <= tv.WINDOW and a not in have:
            lost[a] = b
    for a, b in sorted(lost.items()):
        ra, rb = by_line[a], by_line[b]
        m, _, s = tv.best_shift(ra["times"], rb["times"])
        print(f"on the {x}/{y} clock but not linked: rows {a}/{b}, clicks {ra['n']}/{rb['n']}, shared {m}, shift {s:.3f} s")


def rule_section(links):
    print("\n== held: the frozen pass rule without its sample minimum ==")
    recs = tv.summarize(links)
    k = tv.tallies(recs)
    p1 = tv.sign_p(k["T_only"], k["T_only"] + k["H_only"])
    p2 = tv.sign_p(k["F"], k["F"] + k["Nr"])
    u1, _ = tv.boot_upper(recs, lambda t: (t["T"] - t["H"]) / t["pairs"] if t["pairs"] else None)
    u2, _ = tv.boot_upper(recs, lambda t: (t["F"] - t["Nr"]) / t["NF"] if t["NF"] else None)
    ok = not (p1 < 0.05 or p2 < 0.05) and u1 < 0.03 and u2 < 0.05
    print(f"p1 {p1:.2f}, p2 {p2:.2f}, bootstrap upper {u1:.4f} (limit 0.03) and {u2:.4f} (limit 0.05): "
          f"{'would print PASS' if ok else 'would not print PASS'}")
    ex = Counter(r["cluster"] for r in recs if r["near"])
    print(f"near/far calls come from {len(ex)} excerpt pairs of tag pairs "
          f"{sorted({(a[:6], b[:6]) for a, b in ex})}")
    print("exact one-sided 95% upper bound, calls taken as independent:")
    for x, n in ((k["F"], k["NF"]), (0, k["NF"])):
        print(f"  {x} of {n}: {upper(x, n):.4f}")
    for x in (0, 1):
        n = next(n for n in range(x + 1, 1000) if upper(x, n) < 0.05)
        print(f"  {x} events fall below 0.05 from n = {n}: {upper(x, n):.5f}")
    jit = [r["jit"] for r in recs]
    print("\n== held: largest difference between the two sets of marks, per linked call ==")
    print(", ".join(f"within {ms:g} ms: {sum(j < ms / 1000 for j in jit)}" for ms in (0.1, 0.02, 0.01))
          + f", of {len(jit)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True)
    ap.add_argument("--s19a", required=True)
    a = ap.parse_args()
    for k, p in (("s01", a.s01), ("s19a", a.s19a)):
        if tv.sha(p) != tv.SHA[k]:
            raise SystemExit(f"checksum mismatch for {k}")
    print("POST HOC, not part of the frozen plan. The verdict stays NO VERDICT.")
    labels = read_labels(a.s19a)
    for name, dates in (("held", tv.HELD), ("development", tv.DEV)):
        rows = tv.load(a.s01, a.s19a, dates)
        links, offsets = tv.link(rows)
        label_section(name, rows, links, offsets, labels)
        if name == "held":
            held = (rows, links, offsets)
    ceiling_section(*held, labels)
    rule_section(held[1])


if __name__ == "__main__":
    main()

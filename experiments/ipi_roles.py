"""Audit the tag-wearer role label with each coda's inter-pulse interval (IPI).

Implements the frozen plan in ipi-roles-plan.md. Standard library only.

    python3 -I experiments/ipi_roles.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
        [--dialogues "$D/S01/sperm-whale-dialogues.csv"] [--rows]
"""
import argparse
import csv
import hashlib
import math
import statistics as st
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

TABLE_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
MONTHS = {"מרץ": "03", "מאי": "05"}
MIN_FOCAL = 10
SENTINEL = 65535.0  # missing-value code found in 342 click IPIs after the plan was frozen
LITERAL = False


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def iso(date):
    day, month, year = date.split("-")
    return f"{year}-{MONTHS.get(month, month)}-{day}"


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):  # header is line 1
            ipis = [float(r[f"IPI{k}"]) for k in range(1, 41) if r[f"IPI{k}"] not in ("", "0", "0.0")]
            ipis = [x for x in ipis if x > 0 and (LITERAL or x != SENTINEL)]
            k = int(r["nClicks"])
            rows.append({
                "line": n, "tag": r["Tag"], "date": iso(r["Date"]), "rec": r["REC"],
                "t": float(r["TsTo"]), "n": k, "focal": r["Focal"] == "1.0",
                "whale": r["Whale"], "name": r["Name"], "idn": r["IDN"],
                "gaps": [float(r[f"ICI{j}"]) for j in range(1, min(k, 41))],
                "clicks": ipis, "ipi": st.median(ipis) if ipis else None,
            })
    return rows


def wilson(k, n, z=1.959964):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def tolerance(rows):
    mads = [st.median(abs(x - r["ipi"]) for x in r["clicks"]) for r in rows if len(r["clicks"]) >= 2]
    return max(0.05, 3 * st.median(mads)), st.median(mads)


def signatures(rows):
    by = defaultdict(list)
    for r in rows:
        if r["focal"] and r["ipi"] is not None:
            by[r["tag"]].append(r["ipi"])
    return {t: (st.median(v), len(v)) for t, v in by.items() if len(v) >= MIN_FOCAL}


def link(rows):
    """Role- and IPI-blind links between tags recorded on the same date."""
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["n"] >= 3:
            by[r["date"]][r["tag"]].append(r)
    links, pairs = [], []
    for date in sorted(by):
        for ta, tb in combinations(sorted(by[date]), 2):
            cands = []
            for a in by[date][ta]:
                for b in by[date][tb]:
                    if a["n"] == b["n"]:
                        diff = max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"]))
                        if diff < 0.002:
                            cands.append((b["t"] - a["t"], diff, a, b))
            offs = sorted(c[0] for c in cands)
            best = []
            for i, o in enumerate(offs):
                win = [x for x in offs[i:] if x <= o + 2.0]
                if len(win) > len(best):
                    best = win
            if len(best) < 5:
                pairs.append((date, ta, tb, len(cands), None, 0))
                continue
            off = st.median(best)
            ok = sorted((c for c in cands if abs(c[0] - off) <= 1.0), key=lambda c: (c[1], abs(c[0] - off)))
            used_a, used_b, kept = set(), set(), []
            for d, diff, a, b in ok:
                if a["line"] in used_a or b["line"] in used_b:
                    continue
                used_a.add(a["line"]); used_b.add(b["line"])
                kept.append((date, a, b, d - off))
            pairs.append((date, ta, tb, len(cands), off, len(kept)))
            links += kept
    return links, pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    ap.add_argument("--dialogues")
    ap.add_argument("--rows", action="store_true", help="print every scored link")
    ap.add_argument("--explore", action="store_true", help="also print the exploratory checks (needs --dialogues)")
    ap.add_argument("--literal", action="store_true", help="keep 65535 values, as the frozen plan literally reads")
    args = ap.parse_args()
    global LITERAL
    LITERAL = args.literal
    if sha(args.table) != TABLE_SHA:
        raise SystemExit("Unexpected table checksum")
    rows = load(args.table)
    with_ipi = [r for r in rows if r["ipi"] is not None]
    delta, mad = tolerance(with_ipi)
    print(f"Rows {len(rows)}, with an IPI {len(with_ipi)}. Within-coda median deviation {mad:.4f} ms, delta {delta:.4f} ms")

    if args.dialogues:
        if sha(args.dialogues) != S01_SHA:
            raise SystemExit("Unexpected S01 checksum")
        with open(args.dialogues, newline="", encoding="utf-8") as f:
            s01 = defaultdict(list)
            for i, r in enumerate(csv.DictReader(f), start=2):
                s01[(r["REC"], round(float(r["TsTo"]), 3))].append((i, r["Whale"]))
        for r in rows:
            r["s01"] = s01.get((r["rec"], round(r["t"], 3)), [])
        joined = [r for r in rows if len(r["s01"]) == 1]
        agree = sum((r["s01"][0][1] == "1") == r["focal"] for r in joined)
        print(f"Joined to one S01 row: {len(joined)}/{len(rows)} ({sum(len(r['s01']) > 1 for r in rows)} ambiguous); "
              f"S01 role 1 agrees with Focal on {agree}/{len(joined)}")

    sig = signatures(rows)
    print(f"\nP1 within-tag purity (descriptive). Signatures on {len(sig)} tags with >= {MIN_FOCAL} focal IPIs")
    print("tag     date        name      focal  F_t(ms)  focal<=2d  other<=2d")
    for t in sorted(sig, key=lambda t: next(r["date"] for r in rows if r["tag"] == t)):
        F, n = sig[t]
        mine = [r for r in with_ipi if r["tag"] == t]
        foc = [abs(r["ipi"] - F) <= 2 * delta for r in mine if r["focal"]]
        oth = [abs(r["ipi"] - F) <= 2 * delta for r in mine if not r["focal"]]
        info = next(r for r in rows if r["tag"] == t)
        print(f"{t}  {info['date']}  {info['name']:<8} {n:5d}  {F:7.4f}  {sum(foc):4d}/{len(foc):<4d}  {sum(oth):4d}/{len(oth)}")
    nosig = sorted({r["tag"] for r in rows} - set(sig))
    print(f"No signature: {', '.join(nosig)}")

    links, pairs = link(rows)
    print("\nP2 links between tags (role- and IPI-blind)")
    for date, ta, tb, nc, off, nk in pairs:
        o = f"{off:+.2f} s" if off is not None else "abstain (<5 in window)"
        print(f"{date} {ta}-{tb}: {nc} candidates, offset {o}, {nk} links")
    pattern = Counter((a["focal"], b["focal"]) for _, a, b, _ in links)
    print(f"Links {len(links)}: one focal {pattern[(True, False)] + pattern[(False, True)]}, "
          f"both focal {pattern[(True, True)]}, neither {pattern[(False, False)]}")

    scored, geometry = [], []
    for date, a, b, _ in links:
        if a["ipi"] is not None and b["ipi"] is not None and a["focal"] != b["focal"]:
            own, far = (a, b) if a["focal"] else (b, a)
            geometry.append(own["ipi"] - far["ipi"])
        if a["focal"] == b["focal"] or a["tag"] not in sig or b["tag"] not in sig:
            continue
        own, far = (a, b) if a["focal"] else (b, a)
        fa, fb = sig[own["tag"]][0], sig[far["tag"]][0]
        if far["ipi"] is None or abs(fa - fb) <= 4 * delta:
            continue
        scored.append((date, own, far, fa, fb))

    def tally(shift=0.0):
        res = [(d, abs(f["ipi"] + shift - fa) < abs(f["ipi"] + shift - fb)) for d, o, f, fa, fb in scored]
        return res

    def report(res, label):
        k, n = sum(x for _, x in res), len(res)
        if n == 0:
            print(f"{label}: no links")
            return 0, 0, math.nan
        lo, hi = wilson(k, n)
        print(f"{label}: {k}/{n} agree ({100 * k / n:.1f}%), Wilson 95% {100 * lo:.1f}-{100 * hi:.1f}%")
        return k, n, lo

    res = tally()
    print("\nDiscriminable single-focal links: far-view IPI closer to the labelled wearer?")
    k, n, lo = report(res, "Pooled")
    per = defaultdict(lambda: [0, 0])
    for d, ok in res:
        per[d][0] += ok; per[d][1] += 1
    for d in sorted(per):
        print(f"  {d}: {per[d][0]}/{per[d][1]}")
    top = max(per, key=lambda d: per[d][1])
    report([x for x in res if x[0] != top], f"Without {top}")
    bad_date = [d for d in per if per[d][1] >= 10 and per[d][0] / per[d][1] < 0.5]
    if n < 20:
        verdict = "INCONCLUSIVE (fewer than 20 discriminable links)"
    elif k / n >= 0.8 and lo > 0.5 and not bad_date:
        verdict = "PASS"
    else:
        verdict = "FAIL" + (f" (dates below 50%: {', '.join(bad_date)})" if bad_date else "")
    print(f"P2 verdict: {verdict}")

    if geometry:
        g = st.median(geometry)
        print(f"Geometry: own-view minus far-view IPI, median {g:+.4f} ms over {len(geometry)} single-focal links "
              f"(IQR {st.quantiles(geometry, n=4)[0]:+.4f} to {st.quantiles(geometry, n=4)[2]:+.4f})")
        if abs(g) > 2 * delta:
            report(tally(g), "Sensitivity, far view shifted by the median")

    print("\nDisagreeing links" if any(not ok for _, ok in res) else "\nNo disagreeing links")
    for (d, o, f, fa, fb), (_, ok) in zip(scored, res):
        if not ok or args.rows:
            print(f"  {'agree   ' if ok else 'DISAGREE'} {d} {o['tag']}(focal, line {o['line']}, {o['rec']} {o['t']:.3f}s, IPI {o['ipi']:.4f})"
                  f" -> {f['tag']}(role {f['whale']}, line {f['line']}, IPI {f['ipi']:.4f}); F_A {fa:.4f} F_B {fb:.4f}, n={o['n']}")

    print("\nDoubly credited links (both views focal)")
    for d, a, b, _ in links:
        if a["focal"] and b["focal"]:
            fa, fb = sig.get(a["tag"], (None,))[0], sig.get(b["tag"], (None,))[0]
            def near(x):
                if x is None or fa is None or fb is None:
                    return "n/a"
                return a["tag"] if abs(x - fa) < abs(x - fb) else b["tag"]
            ia = f"{a['ipi']:.4f}" if a["ipi"] is not None else "-"
            ib = f"{b['ipi']:.4f}" if b["ipi"] is not None else "-"
            print(f"  {d} lines {a['line']}/{b['line']} n={a['n']}: IPI {a['tag']} {ia} -> {near(a['ipi'])}, "
                  f"{b['tag']} {ib} -> {near(b['ipi'])}")

    neither = [(d, a, b) for d, a, b, _ in links if not a["focal"] and not b["focal"]]
    match = Counter()
    for d, a, b in neither:
        for v in (a, b):
            if v["ipi"] is None:
                match["no IPI"] += 1
            elif any(abs(v["ipi"] - sig[t][0]) <= 2 * delta for t in (a["tag"], b["tag"]) if t in sig):
                match["within 2d of a wearer"] += 1
            else:
                match["matches neither wearer"] += 1
    print(f"\nNeither-focal links {len(neither)}, views: {dict(match)}")

    print("\nP3 same whale on different deployments")
    # IDN is 0 on the non-focal rows of a tag; take the wearer's ID from its focal rows
    named = {t: next(r for r in rows if r["tag"] == t and r["focal"]) for t in sig}
    named = {t: r for t, r in named.items() if r["idn"] not in ("0", "9999")}
    same, diff = [], []
    for ta, tb in combinations(sorted(named), 2):
        d = abs(sig[ta][0] - sig[tb][0])
        if named[ta]["name"] == named[tb]["name"]:
            same.append((named[ta]["name"], ta, tb, named[ta]["date"], named[tb]["date"], d))
        else:
            diff.append(d)
    p10, med = st.quantiles(diff, n=10)[0], st.median(diff)
    p10i = st.quantiles(diff, n=10, method="inclusive")[0]
    print(f"Different-whale signature differences: {len(diff)} pairs, 10th percentile {p10:.4f} "
          f"(inclusive convention {p10i:.4f}), median {med:.4f} ms")
    for s in same:
        print(f"  {s[0]:<8} {s[1]} {s[3]} vs {s[2]} {s[4]}: {s[5]:.4f} ms")
    print(f"Same-whale pairs strictly below the 10th percentile: {sum(x[5] < p10 for x in same)}/{len(same)} "
          f"(inclusive convention {sum(x[5] < p10i for x in same)}/{len(same)}); above the median: {sum(x[5] > med for x in same)}")
    if not same:
        print("P3 verdict: INCONCLUSIVE (no repeated whale)")
    elif all(s[5] < p10 for s in same):
        print("P3 verdict: PASS")
    elif any(s[5] > med for s in same):
        print("P3 verdict: FAIL")
    else:
        print("P3 verdict: INCONCLUSIVE")

    if args.explore and args.dialogues:
        explore(rows, sig, links, delta)
        launch_rows(rows, explore_single(rows, links, delta), links, "E5 launch rows again, single-credit signatures")


def explore(rows, sig, links, delta):
    """Exploratory checks added after the planned results were seen."""
    day_sigs = defaultdict(dict)
    for r in rows:
        if r["tag"] in sig:
            day_sigs[r["date"]][r["tag"]] = sig[r["tag"]][0]

    print("\nEXPLORATORY (chosen after seeing the planned results)")
    print("E1 single-focal links at weaker discrimination thresholds")
    for k in (2, 0):
        per = defaultdict(lambda: [0, 0])
        for date, a, b, _ in links:
            if a["focal"] == b["focal"] or a["tag"] not in sig or b["tag"] not in sig:
                continue
            own, far = (a, b) if a["focal"] else (b, a)
            fa, fb = sig[own["tag"]][0], sig[far["tag"]][0]
            if far["ipi"] is None or abs(fa - fb) <= k * delta:
                continue
            per[f"{date} {own['tag']}->{far['tag']}"][0] += abs(far["ipi"] - fa) < abs(far["ipi"] - fb)
            per[f"{date} {own['tag']}->{far['tag']}"][1] += 1
        tot = [sum(v[0] for v in per.values()), sum(v[1] for v in per.values())]
        print(f"  |F_A-F_B| > {k}*delta: {tot[0]}/{tot[1]} agree; " + "; ".join(f"{d} {v[0]}/{v[1]}" for d, v in sorted(per.items())))

    print("E2 focal codas far from their own tag's signature")
    for cut in (0.10, 0.15, 0.20):
        far = [r for r in rows if r["focal"] and r["tag"] in sig and r["ipi"] is not None and abs(r["ipi"] - sig[r["tag"]][0]) > cut]
        tags = Counter(r["tag"] for r in far)
        print(f"  > {cut:.2f} ms: {len(far)}/{sum(n for _, n in sig.values())} focal codas; " + ", ".join(f"{t} {c}" for t, c in tags.most_common()))
    print("  Runs of >= 3 consecutive focal codas on one tag, each > 0.15 ms from the signature")
    for t in sorted(sig):
        foc = sorted((r for r in rows if r["tag"] == t and r["focal"] and r["ipi"] is not None), key=lambda r: r["t"])
        run = []
        for r in foc + [None]:
            if r is not None and abs(r["ipi"] - sig[t][0]) > 0.15:
                run.append(r)
                continue
            if len(run) >= 3:
                others = {u: round(f, 4) for u, f in day_sigs[run[0]["date"]].items() if u != t}
                rws = [x["s01"][0][0] for x in run if len(x["s01"]) == 1]
                print(f"    {t} {run[0]['date']} {run[0]['name']} F {sig[t][0]:.4f}: {len(run)} codas, "
                      f"{run[0]['t']:.0f}-{run[-1]['t']:.0f} s, median IPI {st.median(x['ipi'] for x in run):.4f}, "
                      f"S01 rows {min(rws) if rws else '-'}-{max(rws) if rws else '-'}, other wearers that day {others or 'none'}")
            run = []

    launch_rows(rows, sig, links, "E3 launch rows: caller IPI against the wearer's signature")


def launch_rows(rows, sig, links, title):
    here = Path(__file__).parent
    row_of = {r["s01"][0][0]: r for r in rows if len(r["s01"]) == 1}
    linked = {}
    for _, a, b, _ in links:
        linked[a["line"]], linked[b["line"]] = b, a
    day_sigs = defaultdict(dict)
    for r in rows:
        if r["tag"] in sig:
            day_sigs[r["date"]][r["tag"]] = sig[r["tag"]][0]
    print(title + " (flag > 0.10 ms)")
    for name, path, cols in (("W02", "dive-events.csv", ["dialogue_row"]), ("W03", "paired-starts.csv", ["earlier", "later"])):
        with (here / path).open(newline="", encoding="utf-8") as f:
            items = [(row, int(row[c])) for row in csv.DictReader(f) for c in cols if row[c].isdigit()]
        found = [(row, n, row_of.get(n)) for row, n in items]
        print(f"  {name}: {sum(r is not None for _, _, r in found)}/{len(found)} rows found in the IPI table")
        for row, n, r in found:
            if r is None or not r["focal"]:
                continue
            F = sig.get(r["tag"], (None,))[0]
            if F is None or abs(r["ipi"] - F) > 0.10:
                L = linked.get(r["line"])
                view = f"{L['tag']} {L['ipi']:.4f}" if L and L["ipi"] is not None else "not linked"
                others = {u: round(x, 4) for u, x in day_sigs[r["date"]].items() if u != r["tag"]}
                print(f"    row {n} {r['date']} {r['tag']} {r['name']}: IPI {r['ipi']:.4f}, own signature "
                      f"{'none' if F is None else f'{F:.4f}'}, other wearers {others or 'none'}, "
                      f"far view {view}"
                      + (f", W02 fast={row['fast']} away={row['away']}" if name == "W02" else ""))


def explore_single(rows, links, delta):
    """E4: signatures from singly credited focal codas only (exploratory)."""
    dbl = {v["line"] for _, a, b, _ in links if a["focal"] and b["focal"] for v in (a, b)}
    sig = signatures([r for r in rows if r["line"] not in dbl])
    print("E4 signatures from focal codas without a competing focal credit on another tag")
    for t in sorted(sig):
        old = statistics_of(rows, t)
        if old is not None and abs(old - sig[t][0]) > 0.005:
            print(f"  {t}: {old:.4f} -> {sig[t][0]:.4f} ms ({sig[t][1]} codas)")
    per = defaultdict(lambda: [0, 0])
    for date, a, b, _ in links:
        if a["focal"] == b["focal"] or a["tag"] not in sig or b["tag"] not in sig:
            continue
        own, far = (a, b) if a["focal"] else (b, a)
        fa, fb = sig[own["tag"]][0], sig[far["tag"]][0]
        if far["ipi"] is None or abs(fa - fb) <= 4 * delta:
            continue
        per[date][0] += abs(far["ipi"] - fa) < abs(far["ipi"] - fb)
        per[date][1] += 1
    k, n = sum(v[0] for v in per.values()), sum(v[1] for v in per.values())
    lo, hi = wilson(k, n) if n else (math.nan, math.nan)
    print(f"  Planned P2 rule with these signatures: {k}/{n} agree, Wilson 95% {100 * lo:.1f}-{100 * hi:.1f}%; "
          + "; ".join(f"{d} {v[0]}/{v[1]}" for d, v in sorted(per.items())))
    res = Counter()
    for date, a, b, _ in links:
        if not (a["focal"] and b["focal"]) or a["tag"] not in sig or b["tag"] not in sig:
            continue
        fa, fb = sig[a["tag"]][0], sig[b["tag"]][0]
        votes = {a["tag"] if abs(v["ipi"] - fa) < abs(v["ipi"] - fb) else b["tag"] for v in (a, b)}
        res[(date, "both views: " + "/".join(sorted(votes)))] += 1
    print("  Doubly credited calls, nearer single-credit signature in each view:")
    for (d, v), c in sorted(res.items()):
        print(f"    {d} {v}: {c}")
    return sig


def statistics_of(rows, tag):
    v = [r["ipi"] for r in rows if r["tag"] == tag and r["focal"] and r["ipi"] is not None]
    return st.median(v) if len(v) >= MIN_FOCAL else None


if __name__ == "__main__":
    main()

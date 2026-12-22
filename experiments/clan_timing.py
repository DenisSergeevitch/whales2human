"""T-46. Score the W01 ending forecast separately inside each vocal clan.

Plan: experiments/clan-timing-plan.md (frozen at 846d29c before any per-clan outcome).
Standard library only. Pass the original files; SHA-256 is checked before reading.
Nothing from the sources is executed. Run with python3 -I. Times are in seconds.

  --pacific   S02 pacific_coda_data.csv (Hersh et al. 2022): the scored test
  --dominica  S01 DominicaCodas.csv: EC1/EC2 structure and W04 for EC2 (descriptive)
  --by-date   optional CSV output: one row per (clan, date) with counts only

The W01 rule is closing.py unchanged: `opening` is imported from it, and the
trigger and peer search below copy closing.score line for line. The only change
is the grouping key (clan_name, date) instead of date. No S02 date carries two
clan labels, so this is an exact partition of the launch comparison.
"""
import argparse
import csv
import hashlib
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closing import opening  # noqa: E402  our own W01 eligibility rule

HASHES = {
    "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
SEED, RESAMPLES = 20261220, 10_000
MIN_MATCHED, MIN_DATES = 15, 4           # minimum support for a clan verdict
LAUNCH = dict(eligible=354, hits=268, issued=285, matched=129, o=123, e="105.17")


def check(name, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"{path.name} differs from the release named in the plan")


# ------------------------------------------------------------------ S02 reader
def pacific_rows(path):
    check("pacific", path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            gaps = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            if len(gaps) >= 8 and min(gaps) <= 0:
                raise ValueError("Nonpositive gap inside Pacific call")
            yield row, gaps


# ------------------------------------------------------------------ W01, as closing.score
def w01_forecasts(path):
    """Return (eligible counts per clan, list of forecast records)."""
    groups = defaultdict(list)
    eligible = Counter()
    corr = {}
    for row, gaps in pacific_rows(path):
        if len(gaps) < 8:
            continue
        pace = opening(gaps)
        if pace is None:
            continue
        clan = row["clan_name"]
        eligible[clan] += 1
        corr[clan, row["grpvar"]] = row["within_clan_correlation"]
        groups[clan, row["date"]].append(dict(gaps=gaps, pace=pace, loc=row["loc"], year=row["year"],
                                              type=row["coda_type"], grp=row["grpvar"],
                                              n=row["coda_number"]))
    out = []
    for (clan, day), group in sorted(groups.items()):
        for c in group:
            g, pace = c["gaps"], c["pace"]
            # First crossing is a stopping time. Use the suffix only for scoring.
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            elapsed = sum(g[:k])
            peers = []
            for o in group:
                h = o["gaps"]
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(o["pace"] - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            # The ranking never uses the outcome, even to break ties.
            near = sorted(peers, key=lambda x: x[0])[:3]
            out.append(dict(clan=clan, date=day, loc=c["loc"], year=c["year"], type=c["type"],
                            grp=c["grp"], coda=c["n"], clicks=len(g) + 1, left=len(g) - k,
                            hit=len(g) - k <= 2, peers=[left for _, left in near],
                            ref=Fraction(sum(left <= 2 for _, left in near), len(near)) if near else None))
    return eligible, out, corr


def date_table(forecasts):
    """Per (clan, date): issued, hits, matched n, O, E (exact fraction)."""
    t = defaultdict(lambda: dict(issued=0, hits=0, n=0, o=0, e=Fraction(0), loc=set(), year=set()))
    for f in forecasts:
        r = t[f["clan"], f["date"]]
        r["issued"] += 1
        r["hits"] += f["hit"]
        r["loc"].add(f["loc"])
        r["year"].add(f["year"])
        if f["ref"] is not None:
            r["n"] += 1
            r["o"] += f["hit"]
            r["e"] += f["ref"]
    return t


def verdict(dates):
    """dates: list of (n, O, E) with n > 0. Frozen rule from the plan."""
    n = sum(d[0] for d in dates)
    if n < MIN_MATCHED or len(dates) < MIN_DATES:
        return "no verdict (below minimum support)"
    ds = [o - e for _, o, e in dates]
    d = sum(ds)
    up = sum(x > 0 for x in ds)
    down = sum(x < 0 for x in ds)
    if d <= 0:
        return "FAILS"
    if d >= 2 and d - max(ds) > 0 and up > down:
        return "HOLDS"
    return "INCONCLUSIVE"


def bootstrap(ds, rng):
    stats = sorted(sum(rng.choice(ds) for _ in ds) for _ in range(RESAMPLES))
    return stats[int(.025 * RESAMPLES)], stats[int(.975 * RESAMPLES) - 1]


def heterogeneity(dates_by_clan, rng):
    """Sum_c D_c^2 / n_c; permute clan labels among whole dates."""
    items = [(c, n, float(o - e)) for c, ds in dates_by_clan.items() for n, o, e in ds]
    labels = [c for c, _, _ in items]

    def stat(lab):
        n, d = Counter(), Counter()
        for c, (_, ni, di) in zip(lab, items):
            n[c] += ni
            d[c] += di
        return sum(d[c] ** 2 / n[c] for c in n)

    observed = stat(labels)
    hits = 0
    for _ in range(RESAMPLES):
        perm = labels[:]
        rng.shuffle(perm)
        hits += stat(perm) >= observed - 1e-12
    return observed, (hits + 1) / (RESAMPLES + 1)


def fmt(x):
    return f"{float(x):.2f}"


# ------------------------------------------------------------------ W04 (descriptive)
def w04_kind(gaps):
    """Frozen W04 opening (fourth-click.md): sharp, mild or None."""
    if len(gaps) < 3:
        return None
    g1, g2, g3 = (round(g, 7) for g in gaps[:3])
    if g1 < .220 or g2 < .220 or not (.015 <= g3 < .160):
        return None
    return "sharp" if g3 / ((g1 + g2) / 2) < 1 / 3 else "mild"


def w04_score(groups):
    """groups: {key: [(gaps, seven)]}. Up to three mild peers, both first gaps within x1.15."""
    t = Counter()
    e = Fraction(0)
    for key, codas in groups.items():
        sharp = [c for c in codas if c[2] == "sharp"]
        mild = [c for c in codas if c[2] == "mild"]
        t["sharp"] += len(sharp)
        t["sharp7"] += sum(c[1] for c in sharp)
        t["mild"] += len(mild)
        t["mild7"] += sum(c[1] for c in mild)
        for s in sharp:
            cand = []
            for j, m in enumerate(mild):
                if all(max(a, b) / min(a, b) <= 1.15 for a, b in zip(s[0][:2], m[0][:2])):
                    cand.append((sum((math.log(a) - math.log(b)) ** 2 for a, b in zip(s[0][:2], m[0][:2])), j))
            cand.sort(key=lambda x: x[0])
            if cand:
                near = [mild[j][1] for _, j in cand[:3]]
                t["matched"] += 1
                t["o"] += s[1]
                e += Fraction(sum(near), len(near))
        if any(c[2] == "sharp" for c in codas):
            t["sharp dates"] += 1
    return t, e


def w04_pacific(path):
    by = defaultdict(lambda: defaultdict(list))
    for row, gaps in pacific_rows(path):
        kind = w04_kind(gaps)
        if kind:
            by[row["clan_name"]][row["date"]].append((gaps, len(gaps) + 1 >= 7, kind))
    return {clan: w04_score(groups) for clan, groups in by.items()}


def dominica(path):
    check("dominica", path)
    days = defaultdict(set)
    codas = Counter()
    w01 = Counter()
    w04 = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            d, m, y = map(int, re.split(r"[/-]", row["Date"]))
            day = f"{y:04d}-{m:02d}-{d:02d}"
            clan = row["Clan"]
            codas[clan] += 1
            days[clan].add(day)
            clicks = int(row["nClicks"])
            gaps = [float(row[f"ICI{i}"]) for i in range(1, clicks)]
            if len(gaps) >= 8 and opening(gaps) is not None:
                w01[clan] += 1
                if next((i for i in range(7, len(gaps)) if gaps[i] >= .100), None) is not None:
                    w01[clan, "issued"] += 1
            kind = w04_kind(gaps)
            if kind and (clan == "EC2" or 2005 <= y <= 2012):
                w04[clan][day].append((gaps, clicks >= 7, kind))
    return codas, days, w01, {c: w04_score(g) for c, g in w04.items()}


# ------------------------------------------------------------------ report
def report(args):
    eligible, fc, corr = w01_forecasts(args.pacific)
    table = date_table(fc)

    # Implementation check: the launch Pacific row.
    issued = len(fc)
    hits = sum(f["hit"] for f in fc)
    matched = [f for f in fc if f["ref"] is not None]
    o = sum(f["hit"] for f in matched)
    e = sum(f["ref"] for f in matched)
    dated = [r for r in table.values() if r["n"]]
    up = sum(r["o"] > r["e"] for r in dated)
    down = sum(r["o"] < r["e"] for r in dated)
    print("== Implementation check (must equal the launch Pacific row) ==")
    print(f"eligible {sum(eligible.values())}, within two {hits}/{issued}, "
          f"matched {o}/{len(matched)} vs {fmt(e)}; dates with a matched forecast {len(dated)} "
          f"({up} up, {len(dated) - up - down} tied, {down} down)")
    ok = (sum(eligible.values()), hits, issued, len(matched), o, fmt(e)) == \
        tuple(LAUNCH[k] for k in ("eligible", "hits", "issued", "matched", "o", "e"))
    print("PASS" if ok else "MISMATCH: stop and fix before reading per-clan numbers")
    if not ok:
        sys.exit(1)

    clans = sorted({f["clan"] for f in fc} | set(eligible), key=lambda c: -sum(
        1 for f in matched if f["clan"] == c))
    print("\n== W01 within each clan (frozen score) ==")
    print("clan        eligible issued within2  matched  O   E       D      E/n   dates up/tie/down  verdict")
    verdicts, dates_by_clan = {}, {}
    for c in clans:
        rows = [(d, r) for (cc, d), r in sorted(table.items()) if cc == c]
        ds = [(r["n"], r["o"], r["e"]) for _, r in rows if r["n"]]
        n = sum(x[0] for x in ds)
        oc = sum(x[1] for x in ds)
        ec = sum((x[2] for x in ds), Fraction(0))
        u = sum(x[1] > x[2] for x in ds)
        dn = sum(x[1] < x[2] for x in ds)
        v = verdict(ds) if ds else "no verdict (no matched forecast)"
        verdicts[c] = v
        if n >= MIN_MATCHED and len(ds) >= MIN_DATES:
            dates_by_clan[c] = ds
        iss = sum(r["issued"] for _, r in rows)
        hit = sum(r["hits"] for _, r in rows)
        print(f"{c:10s} {eligible[c]:8d} {iss:6d} {hit:4d}/{iss:<4d} {n:6d} {oc:4d} {fmt(ec):>7s} "
              f"{fmt(oc - ec):>6s} {(float(ec / n) if n else float('nan')):5.2f}   "
              f"{len(ds):2d}: {u}/{len(ds) - u - dn}/{dn}        {v}")

    print("\n== Cross-clan pattern (PALI, RI, SH) ==")
    core = [verdicts.get(c) for c in ("PALI", "RI", "SH")]
    if all(v == "HOLDS" for v in core):
        pattern = "SHARED within this archive (consistency check, not replication)"
    elif "HOLDS" in core and "FAILS" in core:
        pattern = "DIALECT-SPECIFIC"
    elif all(v == "FAILS" for v in core):
        pattern = "NO WITHIN-CLAN SUPPORT"
    else:
        pattern = "INCONCLUSIVE"
    print(f"PALI {core[0]} · RI {core[1]} · SH {core[2]}  ->  {pattern}")
    # Ceiling flag named in the plan (secondary check 1); it never changes the label.
    for c in ("PALI", "RI", "SH"):
        ds = dates_by_clan.get(c)
        if verdicts.get(c) == "FAILS" and ds:
            n_c = sum(x[0] for x in ds)
            e_c = sum((x[2] for x in ds), Fraction(0))
            if n_c and e_c / n_c > Fraction(9, 10):
                print(f"Ceiling flag: failing clan {c} has expected per forecast "
                      f"{float(e_c / n_c):.2f} > 0.90, so its comparator is near its ceiling "
                      f"and the label is not an established difference between clans.")

    print("\n== Uncertainty per qualifying clan (reported, does not gate) ==")
    for c, ds in dates_by_clan.items():
        diffs = [float(o_ - e_) for _, o_, e_ in ds]
        lo, hi = bootstrap(diffs, random.Random(SEED))
        loo = [sum(diffs) - x for x in diffs]
        print(f"{c}: D {sum(diffs):.2f}; date bootstrap 95% [{lo:.2f}, {hi:.2f}]; "
              f"leave-one-date-out D {min(loo):.2f} to {max(loo):.2f}; "
              f"without best date {sum(diffs) - max(diffs):.2f}")

    print("\n== Dates (clan, date, region, year, forecasts issued, matched, O, E, sign) ==")
    for (c, d), r in sorted(table.items()):
        sign = "" if not r["n"] else ("up" if r["o"] > r["e"] else "down" if r["o"] < r["e"] else "tie")
        print(f"{c:5s} {d:10s} {'/'.join(sorted(r['loc'])):7s} {'/'.join(sorted(r['year']))} "
              f"issued {r['issued']:3d} matched {r['n']:3d} O {r['o']:3d} E {fmt(r['e']):>6s} {sign}")

    print("\n== Rival 2 · field effort: O vs E per region-year inside each clan ==")
    eff = defaultdict(lambda: [0, 0, Fraction(0)])
    for f in matched:
        k = (f["clan"], f["loc"], f["year"])
        eff[k][0] += 1
        eff[k][1] += f["hit"]
        eff[k][2] += f["ref"]
    for (c, loc, yr), (n, o_, e_) in sorted(eff.items()):
        print(f"{c:5s} {loc:7s} {yr}: {o_}/{n} vs {fmt(e_)} (D {fmt(o_ - e_)})")

    print("\n== Rival 3 · clicks remaining after the trigger [0, 1, 2, 3+] and F03 exact-one ==")
    for c in clans:
        mine = [f for f in matched if f["clan"] == c]
        if not mine:
            continue
        rem = [0, 0, 0, 0]
        peer = [Fraction(0)] * 4
        ex_o = ex_e = 0
        for f in mine:
            rem[min(3, f["left"])] += 1
            for left in f["peers"]:
                peer[min(3, left)] += Fraction(1, len(f["peers"]))
            ex_o += f["left"] == 1
            ex_e += Fraction(sum(left == 1 for left in f["peers"]), len(f["peers"]))
        print(f"{c:5s} forecasts {rem}  peers {[fmt(x) for x in peer]}  "
              f"exactly one {ex_o}/{len(mine)} vs {fmt(ex_e)}")

    print("\n== Rival 1 · coda length and type of matched forecasts ==")
    for c in clans:
        mine = [f for f in matched if f["clan"] == c]
        if mine:
            print(f"{c:5s} clicks {dict(sorted(Counter(f['clicks'] for f in mine).items()))}  "
                  f"types {dict(Counter(f['type'] for f in mine).most_common(4))}")

    print("\n== Rival 4 · within_clan_correlation of contributing repertoires ==")
    for c in clans:
        reps = sorted({(f["grp"], corr[c, f["grp"]]) for f in matched if f["clan"] == c})
        if reps:
            print(f"{c:5s} " + ", ".join(f"rep {g}: {v}" for g, v in reps))

    print("\n== Rival 5 · heterogeneity across qualifying clans (descriptive) ==")
    if len(dates_by_clan) >= 2:
        stat, p = heterogeneity(dates_by_clan, random.Random(SEED))
        print(f"sum D_c^2/n_c = {stat:.3f}; whole-date label permutation p = {p:.4f} "
              f"({RESAMPLES} permutations)")

    print("\n== Counterexamples: matched forecasts with 3+ clicks left ==")
    for f in matched:
        if not f["hit"]:
            print(f"{f['clan']:5s} {f['date']} {f['loc']} coda {f['coda']}: {f['clicks']} clicks, "
                  f"{f['left']} after trigger; peers left {f['peers']}")

    print("\n== Rival 6 · W04 per Pacific clan (descriptive, underpowered, no verdict) ==")
    total = Counter()
    total_e = Fraction(0)
    for c, (t, e4) in sorted(w04_pacific(args.pacific).items()):
        total.update(t)
        total_e += e4
        print(f"{c:5s} sharp {t['sharp7']}/{t['sharp']} reach seven, mild {t['mild7']}/{t['mild']}, "
              f"matched {t['o']}/{t['matched']} vs {fmt(e4)}")
    print(f"sum   sharp {total['sharp7']}/{total['sharp']}, mild {total['mild7']}/{total['mild']}, "
          f"matched {total['o']}/{total['matched']} vs {fmt(total_e)} (launch: 9/24, 9/87, 5/19 vs 4)")

    print("\n== FOLLOW-UP (post hoc, not in the plan): forecasts whose peers left room ==")
    print("Peers' reference below 1, i.e. at least one matched peer ran three or more clicks past")
    print("the trigger. This conditions on peers only, never on the forecast's own outcome.")
    for c in clans:
        room = [f for f in matched if f["clan"] == c and f["ref"] < 1]
        mine = [f for f in matched if f["clan"] == c]
        if mine:
            ro = sum(f["hit"] for f in room)
            re_ = sum((f["ref"] for f in room), Fraction(0))
            efforts = sorted({f"{f['loc']} {f['year']}" for f in room})
            print(f"{c:5s} {len(room)}/{len(mine)} forecasts with room: {ro}/{len(room)} vs {fmt(re_)}  "
                  f"field efforts: {', '.join(efforts) or '-'}")

    if args.dominica:
        codas, days, w01, w04 = dominica(args.dominica)
        print("\n== Caribbean clans in S01 DominicaCodas (structure; W04 descriptive) ==")
        for c in sorted(codas):
            print(f"{c}: {codas[c]} codas on {len(days[c])} days; W01 eligible {w01[c]}, "
                  f"issued {w01[c, 'issued']} (file keeps <= 10 clicks)")
        both = days["EC1"] & days["EC2"]
        print(f"days with both clans: {len(both)}")
        for c, (t, e4) in sorted(w04.items()):
            scope = "all years" if c == "EC2" else "2005-2012"
            print(f"W04 {c} ({scope}): sharp {t['sharp7']}/{t['sharp']}, mild {t['mild7']}/{t['mild']}, "
                  f"matched {t['o']}/{t['matched']} vs {fmt(e4)}")

    if args.by_date:
        with args.by_date.open("w", newline="") as out:
            w = csv.writer(out, lineterminator="\n")
            w.writerow(["clan", "date", "region", "year", "issued", "within_two", "matched",
                        "matched_within_two", "expected_sixths"])
            for (c, d), r in sorted(table.items()):
                assert (r["e"] * 6).denominator == 1
                w.writerow([c, d, "/".join(sorted(r["loc"])), "/".join(sorted(r["year"])), r["issued"],
                            r["hits"], r["n"], r["o"], int(r["e"] * 6)])
        print(f"\nwrote {args.by_date.name}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pacific", type=Path, required=True, metavar="CSV")
    p.add_argument("--dominica", type=Path, metavar="CSV")
    p.add_argument("--by-date", type=Path, metavar="CSV")
    report(p.parse_args())

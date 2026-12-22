"""T-27. Does a whale's own coda variety mark it as immature?

Scores the frozen plan in role-from-voice-plan.md (commit 6bc0b7d) once.
Unit of analysis: one whale x era (2005-2010 or 2014-2016), never a coda.
Score: R20, the expected number of distinct CodaType labels among 20 of the
whale's non-noise codas drawn without replacement (exact rarefaction).
Standard library only. No downloads. Checks SHA-256 of every input.

  python3 -I experiments/role_from_voice.py --codas "$D/S01/DominicaCodas.csv" \
      [--followup] [--dialogues "$D/S01/sperm-whale-dialogues.csv" --roles-out DIR]

--followup adds sections written after the verdict was seen: an exploratory
same-unit, same-year comparison, and (added at finalization, after the
independent check) the older-era labelled whales with no codas plus a
sensitivity that drops 2014-2016 codas credited to two tag wearers. A
descriptive pair check (added in review, after the outcome was known) splits
the pooled AUC into same-unit and cross-unit young/adult pairs.

If --dialogues is given its SHA-256 is checked, but the file is read only if
the overall verdict is "supported for transfer"; otherwise no role label is
written for any voice.
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean

HASHES = {
    "codas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
MIN_CODAS, DRAW = 20, 20          # whale x era eligibility and rarefaction size
DAY_MIN, DAY_DRAW = 10, 10        # day guard
OLD, NEW = "2005-2010", "2014-2016"

# Labels fixed in the plan from Gero (2012) and Konrad (2017).
# idn: (name, social unit, older-era label, later-era label); None = not scored.
I, A = "immature", "adult"
LABELS = {
    "5703": ("Thumb", "F", I, None), "5727": ("Scar", "F", I, None),
    "5978": ("Oedipus", "J", I, None), "6035": ("Spoon", "U", I, None),
    "6058": ("Canopener", "U", I, None), "6070": ("Tweak", "F", None, I),
    "5722": ("Fingers", "F", A, None), "5560": ("Pinchy", "F", A, A),
    "5561": ("Mysterio", "F", A, None), "5130": ("Puzzle Piece", "F", A, None),
    "5563": ("Quasimodo", "F", A, None),
    "5987": ("Jocasta", "J", A, A), "5979": ("Sophocles", "J", A, A),
    "5981": ("Laius", "J", A, A),
    "5151": ("Fork", "U", A, A), "5562": ("Knife", "U", A, None),
    "5586": ("Atwood", "A", A, A), "5720": ("Fruit Salad", "A", A, A),
    "5712": ("Lady Oracle", "A", A, A),
    "5726": ("Sam", "S", None, A), "5759": ("TBB", "S", None, A),
    "6052": ("6052", "S", None, A),
}
# Strict-age variant (reported, not decisive): years kept per whale.
STRICT = {"5727": {2005}, "5978": {2007, 2008}}


def check(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[key]:
        raise SystemExit(f"{path.name} differs from the S01 release in SOURCES.md")


def iso(date):
    d, m, y = date.replace("-", "/").split("/")
    return f"{y}-{int(m):02d}-{int(d):02d}"


def era_of(year):
    return OLD if 2005 <= year <= 2010 else NEW if 2014 <= year <= 2016 else None


def rarefy(counts, n):
    """Expected distinct types among n draws without replacement."""
    total = sum(counts)
    denom = math.comb(total, n)
    return sum(1 - math.comb(total - c, n) / denom for c in counts)


def shannon(counts):
    t = sum(counts)
    return -sum(c / t * math.log(c / t) for c in counts if c)


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    s = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return s / (len(pos) * len(neg))


def bal_acc(rows, cut):
    imm = [r for r in rows if r["label"] == I]
    adu = [r for r in rows if r["label"] == A]
    sens = sum(r["score"] > cut for r in imm) / len(imm)
    spec = sum(r["score"] <= cut for r in adu) / len(adu)
    return (sens + spec) / 2


def fit_cut(rows):
    """Plan step 3: best balanced accuracy, ties -> median (lower middle)."""
    vals = sorted({r["score"] for r in rows})
    cands = [vals[0] - 1] + [(a + b) / 2 for a, b in zip(vals, vals[1:])] + [vals[-1] + 1]
    scored = [(bal_acc(rows, c), c) for c in cands]
    best = max(s for s, _ in scored)
    tied = sorted(c for s, c in scored if abs(s - best) < 1e-12)
    return tied[(len(tied) - 1) // 2]


def louo(rows):
    preds = {}
    for unit in sorted({r["unit"] for r in rows}):
        train = [r for r in rows if r["unit"] != unit]
        if {r["label"] for r in train} != {I, A}:
            raise SystemExit(f"Training set without both classes when {unit} held out")
        cut = fit_cut(train)
        for r in rows:
            if r["unit"] == unit:
                preds[r["idn"]] = (I if r["score"] > cut else A, cut)
    imm = [r for r in rows if r["label"] == I]
    adu = [r for r in rows if r["label"] == A]
    sens = sum(preds[r["idn"]][0] == I for r in imm) / len(imm)
    spec = sum(preds[r["idn"]][0] == A for r in adu) / len(adu)
    return (sens + spec) / 2, sens, spec, preds


def within_unit_perm(rows):
    """Every reassignment of immature labels within each unit (counts kept)."""
    by_unit = defaultdict(list)
    for r in rows:
        by_unit[r["unit"]].append(r)
    obs = auc(*split(rows))
    choices = []
    for unit, members in sorted(by_unit.items()):
        k = sum(r["label"] == I for r in members)
        choices.append([set(c) for c in combinations(range(len(members)), k)])
    units = [m for _, m in sorted(by_unit.items())]
    n = ge = 0
    for combo in product(*choices):
        pos, neg = [], []
        for members, chosen in zip(units, combo):
            for i, r in enumerate(members):
                (pos if i in chosen else neg).append(r["score"])
        n += 1
        ge += auc(pos, neg) >= obs - 1e-12
    return obs, ge, n


def exact_mw(rows):
    scores = [r["score"] for r in rows]
    k = sum(r["label"] == I for r in rows)
    obs = auc(*split(rows))
    n = ge = 0
    for chosen in combinations(range(len(rows)), k):
        c = set(chosen)
        pos = [s for i, s in enumerate(scores) if i in c]
        neg = [s for i, s in enumerate(scores) if i not in c]
        n += 1
        ge += auc(pos, neg) >= obs - 1e-12
    return ge, n


def split(rows, key="score"):
    return ([r[key] for r in rows if r["label"] == I], [r[key] for r in rows if r["label"] == A])


def verdict_a(a, p, ba):
    if a >= 0.80 and p <= 0.05 and ba >= 0.75:
        return "pass"
    if a < 0.65 or p > 0.20 or ba < 0.60:
        return "fail"
    return "inconclusive"


def load(path):
    check(path, "codas")
    rows, skipped = [], Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            date = iso(r["Date"])
            era = era_of(int(date[:4]))
            rows.append({"date": date, "year": int(date[:4]), "era": era,
                         "type": r["CodaType"], "idn": r["IDN"].strip(),
                         "unit_col": r["Unit"], "noise": r["CodaType"].endswith("-NOISE"),
                         "row": r["codaNUM2018"], "nclicks": int(r["nClicks"]),
                         "icis": [float(r[f"ICI{k}"]) for k in range(1, 10)]})
    return rows


def unit_table(rows, era, years=None):
    """One record per labelled whale in an era, eligible or abstaining."""
    out = []
    by = defaultdict(list)
    for r in rows:
        if r["era"] == era and r["idn"] in LABELS:
            by[r["idn"]].append(r)
    for idn, rs in sorted(by.items()):
        name, unit, old_lab, new_lab = LABELS[idn]
        label = old_lab if era == OLD else new_lab
        if label is None:
            continue
        if years and idn in years:
            rs = [r for r in rs if r["year"] in years[idn]]
        clean = [r for r in rs if not r["noise"]]
        counts = Counter(r["type"] for r in clean)
        days = defaultdict(Counter)
        for r in clean:
            days[r["date"]][r["type"]] += 1
        rec = {"idn": idn, "name": name, "unit": unit, "label": label, "era": era,
               "n_all": len(rs), "n": len(clean), "noise": len(rs) - len(clean),
               "days": len(days), "unit_cols": "".join(sorted({r["unit_col"] for r in rs})),
               "years": f"{min(r['year'] for r in rs)}-{max(r['year'] for r in rs)}" if rs else "",
               "counts": counts, "daycounts": days,
               "eligible": len(clean) >= MIN_CODAS}
        if rec["eligible"]:
            rec["score"] = rarefy(list(counts.values()), DRAW)
            rec["types"] = len(counts)
            rec["H"] = shannon(list(counts.values()))
            n4 = counts.get("4R1", 0)
            rec["n4R1"] = n4
            rec["p4R1_in20"] = 1 - math.comb(len(clean) - n4, DRAW) / math.comb(len(clean), DRAW)
            dvals = [rarefy(list(c.values()), DAY_DRAW) for c in days.values()
                     if sum(c.values()) >= DAY_MIN]
            rec["day_n"] = len(dvals)
            rec["day_score"] = mean(dvals) if dvals else None
        out.append(rec)
    return out


def section_a(elig, tag=""):
    a = auc(*split(elig))
    obs, ge, n = within_unit_perm(elig)
    ba, sens, spec, preds = louo(elig)
    mw_ge, mw_n = exact_mw(elig)
    v = verdict_a(a, ge / n, ba)
    print(f"{tag}AUC {a:.3f} | within-unit permutation p = {ge}/{n} = {ge / n:.4f} "
          f"| exact Mann-Whitney p = {mw_ge}/{mw_n} = {mw_ge / mw_n:.4f} "
          f"| leave-one-unit-out balanced accuracy {ba:.3f} (sens {sens:.2f}, spec {spec:.2f}) -> A {v}")
    return a, ge / n, ba, preds, v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codas", type=Path, required=True, metavar="DominicaCodas.csv")
    ap.add_argument("--dialogues", type=Path, metavar="sperm-whale-dialogues.csv")
    ap.add_argument("--roles-out", type=Path, metavar="DIR")
    ap.add_argument("--followup", action="store_true",
                    help="also print the exploratory follow-up added after the verdict was seen")
    args = ap.parse_args()
    if args.dialogues:
        check(args.dialogues, "dialogues")
    rows = load(args.codas)

    print(f"DominicaCodas rows {len(rows)}; noise-typed {sum(r['noise'] for r in rows)}; "
          f"IDN 0 {sum(r['idn'] == '0' for r in rows)}")
    named = Counter((r["era"], r["idn"] in LABELS) for r in rows if r["idn"] != "0")
    print("Rows with a non-zero IDN by era and whether the IDN has a planned label:",
          dict(sorted(named.items(), key=str)))
    other = Counter(r["idn"] for r in rows if r["idn"] not in LABELS and r["idn"] != "0")
    print("Excluded IDNs (no planned label or ambiguous):", dict(sorted(other.items())))

    old = unit_table(rows, OLD)
    new = unit_table(rows, NEW)
    for recs in (old, new):
        print(f"\n== Era {recs[0]['era']}: whale x era units ==")
        print("idn   name          unit col  label     years      all  noise  n  days  types  R20    dayR10(n)  4R1  P(4R1 in 20)  H")
        for r in sorted(recs, key=lambda r: (r["label"], -r.get("score", -1))):
            if r["eligible"]:
                ds = f"{r['day_score']:.2f}({r['day_n']})" if r["day_score"] is not None else "-"
                print(f"{r['idn']:5} {r['name']:13} {r['unit']:4} {r['unit_cols']:4} {r['label']:9} {r['years']:9} "
                      f"{r['n_all']:5} {r['noise']:5} {r['n']:4} {r['days']:4} {r['types']:5}  {r['score']:5.2f}  "
                      f"{ds:10} {r['n4R1']:4}  {r['p4R1_in20']:.2f}        {r['H']:.2f}")
            else:
                print(f"{r['idn']:5} {r['name']:13} {r['unit']:4} {r['unit_cols']:4} {r['label']:9} {r['years']:9} "
                      f"{r['n_all']:5} {r['noise']:5} {r['n']:4} {r['days']:4}  ABSTAIN (< {MIN_CODAS} non-noise codas)")

    eo = [r for r in old if r["eligible"]]
    print(f"\n== A. Older era: {sum(r['label'] == I for r in eo)} immature vs "
          f"{sum(r['label'] == A for r in eo)} adult units in social units "
          f"{''.join(sorted({r['unit'] for r in eo}))} ==")
    a, p, ba, preds, va = section_a(eo)
    print("Held-out classification (cutoff fitted without the whale's unit):")
    for r in sorted(eo, key=lambda r: (r["unit"], -r["score"])):
        lab, cut = preds[r["idn"]]
        print(f"  {r['unit']} {r['idn']:5} {r['name']:13} {r['label']:9} R20 {r['score']:5.2f} "
              f"cut {cut:5.2f} -> {lab:9} {'correct' if lab == r['label'] else 'MISS'}")

    gd = [dict(r, score=r["day_score"]) for r in eo if r["day_score"] is not None]
    ga = auc(*split(gd))
    gv = "pass" if ga >= 0.70 else "fail"
    print(f"\nDay guard: mean per-day R10 (days with >= {DAY_MIN} non-noise codas), "
          f"{sum(r['label'] == I for r in gd)} immature vs {sum(r['label'] == A for r in gd)} adult units "
          f"(dropped: {', '.join(r['idn'] for r in eo if r['day_score'] is None) or 'none'}); AUC {ga:.3f} -> {gv}")

    cstar = fit_cut(eo)
    en = [r for r in new if r["eligible"]]
    adults = [r for r in en if r["label"] == A]
    spec_n = sum(r["score"] <= cstar for r in adults)
    spec = spec_n / len(adults) if adults else float("nan")
    if len(adults) < 6:
        vb = "inconclusive (fewer than 6 adult units)"
    else:
        vb = "pass" if spec >= 0.80 else "fail" if spec < 0.70 else "inconclusive"
    print(f"\n== B. Later era, frozen cutoff c* = {cstar:.3f} fitted on all {len(eo)} older units ==")
    ranked = sorted(en, key=lambda r: -r["score"])
    for k, r in enumerate(ranked, 1):
        lab = I if r["score"] > cstar else A
        print(f"  rank {k:2} {r['idn']:5} {r['name']:13} {r['unit']} {r['label']:9} n {r['n']:4} days {r['days']} "
              f"R20 {r['score']:5.2f} -> {lab}{'' if lab == r['label'] else '  MISS'}")
    print(f"Specificity among adult tag wearers {spec_n}/{len(adults)} = {spec:.3f} -> B {vb}")
    tw = [r for r in new if r["idn"] == "6070"]
    for r in tw:
        print(f"Tweak: {r['n']} non-noise of {r['n_all']} codas, "
              + (f"R20 {r['score']:.2f}" if r["eligible"] else "abstains"))
    print("Whales scored in both eras (R20 older -> later):")
    oi = {r["idn"]: r for r in eo}
    for r in en:
        if r["idn"] in oi:
            print(f"  {r['idn']} {r['name']:13} {oi[r['idn']]['score']:5.2f} -> {r['score']:5.2f} "
                  f"({oi[r['idn']]['n']} -> {r['n']} codas)")

    if va == "pass" and gv == "pass" and vb == "pass":
        overall = "SUPPORTED FOR TRANSFER"
    elif va == "pass" and vb == "fail":
        overall = "REPRODUCED, DOES NOT TRANSFER"
    elif va == "fail":
        overall = "FAILED"
    else:
        overall = "INCONCLUSIVE"
    print(f"\nOVERALL VERDICT: {overall}  (A {va}, day guard {gv}, B {vb})")

    print("\n== Uncertainty and dominance (reported, not decisive) ==")
    for u in sorted({r["unit"] for r in eo}):
        rest = [r for r in eo if r["unit"] != u]
        print(f"  drop unit {u}: AUC {auc(*split(rest)):.3f} ({len(rest)} units)")
    drops = [(auc(*split([x for x in eo if x is not r])), r["idn"]) for r in eo]
    print(f"  drop one whale: AUC range {min(drops)[0]:.3f} (without {min(drops)[1]}) "
          f"to {max(drops)[0]:.3f} (without {max(drops)[1]})")
    strict = [r for r in unit_table(rows, OLD, STRICT) if r["eligible"]]
    for r in strict:
        if r["idn"] in STRICT:
            print(f"  strict-age {r['idn']} {r['name']}: years {sorted(STRICT[r['idn']])}, n {r['n']}, R20 {r['score']:.2f}")
    missing = [k for k in STRICT if k not in {r["idn"] for r in strict}]
    if missing:
        print(f"  strict-age abstains: {missing}")
    section_a(strict, tag="  strict-age variant: ")

    print("\n== Descriptive (not decisive) ==")
    for lab in (I, A):
        g = [r for r in eo if r["label"] == lab]
        print(f"  older {lab}: mean R20 {mean(r['score'] for r in g):.2f}, mean raw types {mean(r['types'] for r in g):.2f}, "
              f"mean n {mean(r['n'] for r in g):.1f}, mean days {mean(r['days'] for r in g):.1f}, "
              f"used 4R1 {sum(r['n4R1'] > 0 for r in g)}/{len(g)}, mean P(4R1 in 20) {mean(r['p4R1_in20'] for r in g):.2f}, "
              f"mean H {mean(r['H'] for r in g):.2f}")
    print(f"  AUC of raw type count {auc(*split(eo, 'types')):.3f}; of n codas {auc(*split(eo, 'n')):.3f}; "
          f"of days {auc(*split(eo, 'days')):.3f}; of Shannon H {auc(*split(eo, 'H')):.3f}")

    # Unit-days on which an immature and an adult of the same unit were both named.
    present = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["era"] == OLD and r["idn"] in LABELS and LABELS[r["idn"]][2]:
            present[(LABELS[r["idn"]][1], r["date"])][r["idn"]].append(r)
    both = {k: v for k, v in present.items()
            if any(LABELS[i][2] == I for i in v) and any(LABELS[i][2] == A for i in v)}
    comp = wins = 0
    for (u, d), whales in sorted(both.items()):
        r10 = {}
        for i, rs in whales.items():
            c = Counter(x["type"] for x in rs if not x["noise"])
            if sum(c.values()) >= DAY_MIN:
                r10[i] = rarefy(list(c.values()), DAY_DRAW)
        ad = [v for i, v in r10.items() if LABELS[i][2] == A]
        for i, v in r10.items():
            if LABELS[i][2] == I and ad:
                comp += 1
                wins += v > mean(ad)
                print(f"  {d} unit {u}: {i} {LABELS[i][0]} R10 {v:.2f} vs adult mean {mean(ad):.2f} ({len(ad)} adults)")
    print(f"  co-recorded unit-days {len(both)}; immature-days comparable {comp}; immature above adult mean {wins}/{comp}")

    if overall == "SUPPORTED FOR TRANSFER":
        raise SystemExit("Transfer step: not implemented in this revision; see plan.")
    print("\nTransfer step not run: the plan writes role labels only when the verdict is "
          "'supported for transfer'. No role table is produced.")
    if args.followup:
        pair_check(eo)
        followup(rows)
        coverage_note(rows)
        double_credit(rows, cstar)


def pairs_won(pos, neg):
    return sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg), len(pos) * len(neg)


def same_unit_auc(rows, imm_idns):
    won = tot = 0
    for unit in {r["unit"] for r in rows}:
        m = [r for r in rows if r["unit"] == unit]
        w, t = pairs_won([r["score"] for r in m if r["idn"] in imm_idns],
                         [r["score"] for r in m if r["idn"] not in imm_idns])
        won, tot = won + w, tot + t
    return won, tot


def pair_check(eo):
    """Added in review (2026-12-20), after the outcome was known. Descriptive only.

    The planned AUC pools every immature/adult pair of the 14 whales, so most
    of its pairs compare whales of different units. The planned within-unit
    shuffle keeps each unit's label counts, so it scores the same pooled
    statistic with the same number of cross-unit pairs in every permutation.
    Here the observed pairs are split into same-unit and cross-unit, and the
    same-unit share is put beside the same within-unit shuffle. This does not
    change the frozen verdict.
    """
    print("\n== DESCRIPTIVE CHECK (added in review, after the outcome was known) · "
          "pairs inside the pooled AUC ==")
    w, t = pairs_won(*split(eo))
    print(f"  pooled AUC (planned, decisive): {w:g}/{t} immature-adult pairs = {w / t:.3f}")
    same_w = same_t = 0
    parts = []
    for unit in sorted({r["unit"] for r in eo}):
        m = [r for r in eo if r["unit"] == unit]
        uw, ut = pairs_won(*split(m))
        same_w, same_t = same_w + uw, same_t + ut
        parts.append(f"{unit} {uw:g}/{ut}")
    print(f"  same-unit pairs: {same_w:g}/{same_t} = {same_w / same_t:.3f} ({', '.join(parts)})")
    cw, ct = w - same_w, t - same_t
    print(f"  cross-unit pairs: {cw:g}/{ct} = {cw / ct:.3f}")
    by_unit = defaultdict(list)
    for r in eo:
        by_unit[r["unit"]].append(r)
    choices = []
    for unit, m in sorted(by_unit.items()):
        k = sum(r["label"] == I for r in m)
        choices.append([c for c in combinations([r["idn"] for r in m], k)])
    obs = same_w / same_t
    n = ge = 0
    for combo in product(*choices):
        imm = {i for c in combo for i in c}
        sw, st = same_unit_auc(eo, imm)
        n += 1
        ge += sw / st >= obs - 1e-12
    print(f"  same-unit share under the same within-unit shuffle: {ge}/{n} = {ge / n:.4f} "
          f"(every shuffle keeps {same_t} same-unit and {ct} cross-unit pairs)")
    print("  Not part of the plan; the frozen verdict stays as scored.")


def followup(rows):
    """Added AFTER the planned verdict was seen. Exploratory, not decisive.

    Each labelled whale-year in the older era with >= 10 non-noise codas gets
    R10. An immature whale-year is compared with the mean R10 of the adults of
    its own unit in the same year, so unit and year repertoire are held fixed.
    """
    print("\n== FOLLOW-UP (exploratory, added after the verdict) · whale-year R10 vs same unit-year adults ==")
    by = defaultdict(Counter)
    for r in rows:
        if r["era"] == OLD and r["idn"] in LABELS and LABELS[r["idn"]][2] and not r["noise"]:
            by[(LABELS[r["idn"]][1], r["year"], r["idn"])][r["type"]] += 1
    r10 = {k: rarefy(list(c.values()), DAY_DRAW) for k, c in by.items() if sum(c.values()) >= DAY_MIN}
    tally = Counter()
    for (u, y, idn), v in sorted(r10.items()):
        if LABELS[idn][2] != I:
            continue
        ad = [w for (u2, y2, i2), w in r10.items() if u2 == u and y2 == y and LABELS[i2][2] == A]
        if not ad:
            print(f"  {u} {y} {idn} {LABELS[idn][0]}: R10 {v:.2f}, no adult of the unit with >= {DAY_MIN} codas that year")
            continue
        m = mean(ad)
        res = "above" if v > m + 1e-9 else "below" if v < m - 1e-9 else "tie"
        tally[res] += 1
        top = ", ".join(f"{t} {n}" for t, n in by[(u, y, idn)].most_common(3))
        print(f"  {u} {y} {idn} {LABELS[idn][0]:10} n {sum(by[(u, y, idn)].values()):3} R10 {v:.2f} "
              f"vs adult mean {m:.2f} ({len(ad)} adults) -> {res}   [{top}]")
    print(f"  immature whale-years: {dict(tally)}")



def coverage_note(rows):
    """Added at finalization: labelled whales that have no codas in an era."""
    print("\n== FINALIZATION NOTE · labelled whales with no codas in an era (not abstentions) ==")
    for era, pos in ((OLD, 2), (NEW, 3)):
        seen = {r["idn"] for r in rows if r["era"] == era}
        absent = [f"{i} {v[0]}" for i, v in sorted(LABELS.items()) if v[pos] and i not in seen]
        print(f"  {era}: {', '.join(absent) or 'none'}")


def double_credit(rows, cstar, tol=0.0011):
    """Added at finalization, after the independent check. Exploratory.

    The plan assumed one DominicaCodas row per coda. In 2014-2016 the same
    coda can appear under two tag wearers: same date, same nClicks and every
    ICI within 1.1 ms (the plan's own matching tolerance). Both copies are
    dropped and later-era R20 is recomputed under the frozen cutoff c*.
    """
    print("\n== SENSITIVITY (exploratory, added after the independent check) · "
          "2014-2016 codas credited to two tag wearers ==")
    late = [r for r in rows if r["era"] == NEW and r["idn"] in LABELS and LABELS[r["idn"]][3]]
    groups = defaultdict(list)
    for r in late:
        groups[(r["date"], r["nclicks"])].append(r)
    flagged, pairs = set(), Counter()
    for g in groups.values():
        for x, y in combinations(g, 2):
            if x["idn"] != y["idn"] and all(
                    abs(a - b) <= tol + 1e-9 for a, b in zip(x["icis"][:x["nclicks"] - 1], y["icis"][:y["nclicks"] - 1])):
                flagged.update((x["row"], y["row"]))
                pairs[(x["date"], *sorted((LABELS[x["idn"]][0], LABELS[y["idn"]][0])))] += 1
    for (d, a, b), n in sorted(pairs.items()):
        print(f"  {d} {a} / {b}: {n} matching row pairs")
    kept = [r for r in rows if not (r["era"] == NEW and r["row"] in flagged)]
    before = {r["idn"]: r for r in unit_table(rows, NEW) if r["eligible"]}
    after = unit_table(kept, NEW)
    adults = [r for r in after if r["eligible"] and r["label"] == A]
    for r in sorted(after, key=lambda r: r["idn"]):
        b = before.get(r["idn"])
        old_s = f"{b['score']:.2f} (n {b['n']})" if b else "abstain"
        new_s = f"{r['score']:.2f} (n {r['n']})" if r["eligible"] else f"abstain (n {r['n']})"
        lab = (I if r["score"] > cstar else A) if r["eligible"] else "-"
        print(f"  {r['idn']:5} {r['name']:13} {r['label']:9} R20 {old_s:>14} -> {new_s:>16} -> {lab}")
    spec_n = sum(r["score"] <= cstar for r in adults)
    print(f"  Specificity after dropping double credits {spec_n}/{len(adults)} under frozen c* = {cstar:.3f} "
          "(the planned verdict is unchanged; this is not a re-score)")


if __name__ == "__main__":
    main()

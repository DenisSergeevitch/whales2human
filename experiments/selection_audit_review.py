#!/usr/bin/env python3
"""Review check for T-955: what the two passes do and do not agree on.

Written after the first result, in answer to the maintainer's review of pull
request 955. The frozen script selection_audit.py and the classification in
selection-audit-rows.csv are unchanged. This script reads the same two files
and prints:

1. the positive count of each pass under both ways of collapsing a pull
   request that has several scored rows (keep its first, keep its last);
2. the abstention rate with rows 78 and 115 reclassified, as their verdicts
   begin "Inconclusive" and the plan counts those as abstentions;
3. which rows state a pass bar, which label a p value, which give a null
   tail in other words and which state a significance level;
4. the keyword tally of the "Decision and next step" cell, with its keywords;
5. the plan's second abstention share as far as the log allows, and a
   keyword proxy for it.

Section 3's last four counts come from reading all 112 scored rows in full
after the third review; each quotation is checked against its row.
Sections 4 and 5 are substring counts over free text. They are published so
that a reader can check them, not because they are reliable classifications.

Plan: experiments/selection-audit-plan.md. Standard library only.
"""
import argparse
import os
import pathlib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import selection_audit as sa  # noqa: E402

ALPHA = sa.DEFAULT_ALPHA
RECLASSIFIED = {78: "abstained", 115: "abstained"}  # verdicts that begin "Inconclusive"

# A stated pass bar: the row says what the result had to reach.
BAR = re.compile(r"\b(required|needed|floor|limit|minimum)\b"
                 r"|\b\d[\d.]*\s*(ms|%|points?|bits?)?\s*target\b|\bmissed\s+\.?\d", re.I)
# A labelled p value. This pattern is not a search for significance levels: it cannot
# see "a shuffle 95th percentile" or "tail 492/1,000". See LEVEL_STATED below.
# A p value written with or without an operator, as a decimal or as a tail count:
# "p = 0.368", "p 0.068", "shuffle p .915", "p 20/63". The first version required an
# operator and found one row; the second review found the other four.
LEVEL = re.compile(r"\bp\s*[=<>≈≤]?\s*(?:0?\.\d+|\d+\s*/\s*\d+)|\balpha\b|α|significan", re.I)

# Read in full after the third review: both cells of every one of the 112 scored rows,
# for a null tail or a significance level in any wording. (row, pull request, quotation).
# A null tail given as a number, without the label "p".
TAIL_UNLABELLED = [
    (28, "6", "Local rotation tail 492/1,000"),
    (39, "95", "Older window tail .042 became .194 across six comparisons"),
    (56, "129", "1/999 when preserving available labels"),
    (85, "199", "Shifts tied or beat actual marks on 25.4% and 10.1% of offsets"),
    (114, "30", "Shift tail .500"),
    (133, "294", "lower tail .2268"),
    (135, "189", "349/1,000 as good"),
]
# A tie with the null said in words, with no number.
TAIL_IN_WORDS = [(134, "388", "ties every within-recording shuffle")]
# The scored comparison is set against a percentile of its own null: a stated level.
# (row, pull request, level, quotation). The plan of #189 requires the gain to exceed
# the shuffle 95th percentile, which is a one-sided 5% level.
LEVEL_STATED = [(135, "189", 0.05, "vs a shuffle 95th percentile of +0.0010")]
# A secondary check set against a percentile of a null, from which no single level
# follows: the plan of #71 requires each of eight same-whale differences to lie below
# the 10th percentile of the different-whale differences.
LEVEL_SECONDARY = [(88, "71", "tie at the 10th percentile")]

# The BAR keyword matches, read one by one after the second review. A keyword match
# is not a pass bar: some name a sample-size floor or another requirement.
BAR_READ = {
    "outcome": ("a bar on the outcome, in its own units",
                ["88", "133", "186", "166", "185", "237", "26", "50", "381", "217"]),
    "sample": ("a sample-size floor, not a bar on the outcome", ["11", "62", "71"]),
    "other": ("another requirement (a limit of the label table; a number of dates)", ["149", "85"]),
    "unclear": ("a floor the row does not specify", ["19"]),
}

# The tally first published on the result page, with the keywords it used.
ASKS = {
    "independently assigned or localized sources": [
        "independent", "independently", "localized", "localised", "identified caller",
        "assigned", "verify roles", "verified roles", "distinct wearers"],
    "new paired or synchronized tags": [
        "paired tag", "new pairs", "synchronized", "synchronised", "paired tags", "new tags",
        "fresh pairs", "new encounters", "new dates", "new recordings"],
    "measured arrival times or direct paths": [
        "arrival", "direct path", "direct arrivals", "measured arrivals", "travel", "paths", "clock"],
    "blind or second annotation": ["blind", "second annotator", "annotated", "annotation"],
    "documented coverage": ["coverage", "continuous recording", "continuous coverage", "documented"],
}
NOT_IN_HAND = ["new ", "fresh", "seek", "obtain", "require", "locate", "measure"]
OMITTED = {"the listener's own prior movement": [
    "prior movement", "own history", "own pace", "own rhythm", "movement history",
    "own opening", "prior pitch", "recent activity"]}

# Proxy for "eligibility rules removed most candidate cues": the row's own text
# says the sample fell short of a count the test needed.
SHORTFALL = ["floor", "too few", "only one", "only two", "only three", "only four", "only five",
             "no date met", "below the", "not reached", "attrition", "one scored", "underpowered",
             "low power", "one date", "one juvenile", "one recording", "evidence gap"]


# Scored rows whose own text gives both a candidate count and a retained count.
# Found with COUNT_WORDS and then read by hand: (row, candidates, retained, quotation).
COUNT_WORDS = re.compile(r"candidate|retained|eligible|scorable|qualif|excluded|dropped|removed|blocked", re.I)
BOTH_COUNTS = [
    (62, 31, 1, "1 of 31 exposures scorable"),
    (98, 595, 351, "244 of 595 planned replies already started at the decision"),
    (122, 832, 206, "832 candidates, 206 retained"),
    (127, 1384, 1136, "dropped 248/1,384 decisions"),
]


def cells(path):
    out = []
    for line in path.read_text(encoding="utf-8").split("## Contributions", 1)[1].splitlines():
        if not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 8 or c[0] == "Date" or set(c[0]) <= set("- "):
            continue
        out.append([sa.strip_links(x) for x in c])
    return out


def collapse(rows, classes, key, keep, override=None):
    """One scored row per pull request: its first or its last."""
    chosen = {}
    order = []
    for row in rows:
        cls = (override or {}).get(row["idx"], classes[row["idx"]][key])
        if cls not in sa.SCORED:
            continue
        pr = row["pr"] if row["pr"] != "none" else f"none-{row['idx']}"
        if pr not in chosen:
            order.append(pr)
            chosen[pr] = (row, cls)
        elif keep == "last":
            chosen[pr] = (row, cls)
    return [chosen[pr] for pr in order]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--log", required=True, help="LOG.md as it stood at 9fd51e07")
    ap.add_argument("--classification", default="experiments/selection-audit-rows.csv")
    args = ap.parse_args()
    path = pathlib.Path(args.log)
    rows = [r for r in sa.read_log_rows(path) if r["pr"] != sa.SELF_PR]
    full = cells(path)
    classes = sa.read_classification(pathlib.Path(args.classification))
    assert len(rows) == len(classes) == 143, (len(rows), len(classes))
    print("REVIEW CHECK. Written after the first result; the frozen script and classification are unchanged.\n")

    print("1. Positives when a pull request has several scored rows")
    print("   E is 0.05 times the number of scored tests. It is illustrative: see section 3.")
    for label, key in (("first pass ", "class"), ("second pass", "second_pass")):
        for keep in ("first", "last"):
            got = collapse(rows, classes, key, keep)
            pos = [r for r, c in got if c == "positive"]
            e = ALPHA * len(got)
            print(f"   {label}, keep the {keep:<5} scored row: scored {len(got)}  P {len(pos)}  "
                  f"E {e:.2f}  P/E {len(pos) / e:.2f}  positive rows {[r['idx'] for r in pos]}")
    print("   rows of pull requests whose scored rows differ in class within a pass:")
    for key in ("class", "second_pass"):
        by_pr = {}
        for row in rows:
            cls = classes[row["idx"]][key]
            if cls in sa.SCORED and row["pr"] != "none":
                by_pr.setdefault(row["pr"], []).append((row["idx"], cls))
        for pr, items in by_pr.items():
            if len({c for _, c in items}) > 1:
                print(f"     {key:<11} #{pr}: " + ", ".join(f"row {i} {c}" for i, c in items))

    print("\n2. Abstention rate, as first run and with rows 78 and 115 counted as abstentions")
    for i in sorted(RECLASSIFIED):
        r = rows[i]
        print(f"   row {i} (#{r['pr']}): first pass {classes[i]['class']}, second pass "
              f"{classes[i]['second_pass']}; verdict: {r['verdict'][:70]}")
    for label, key in (("first pass ", "class"), ("second pass", "second_pass")):
        for name, override in (("as first run ", None), ("reclassified", RECLASSIFIED)):
            got = collapse(rows, classes, key, "first", override)
            a = sum(1 for _, c in got if c == "abstained")
            print(f"   {label}, {name}: {a}/{len(got)} = {a / len(got):.1%}")
    other = [r["idx"] for r in rows
             if r["verdict"].lower().lstrip().startswith("inconclusive")
             and "negative" in (classes[r["idx"]]["class"], classes[r["idx"]]["second_pass"])
             and r["idx"] not in RECLASSIFIED]
    print(f"   other rows whose verdict begins 'Inconclusive' and that a pass calls negative: {other or 'none'}")
    diff = sum(1 for r in rows if classes[r["idx"]]["second_pass"] != classes[r["idx"]]["class"])
    print(f"   disagreement between the passes is unchanged by this: {diff}/{len(rows)} = {diff / len(rows):.1%}")

    scored_class = {"positive", "negative", "abstained"}
    dis = [(i, c["class"], c["second_pass"]) for i, c in sorted(classes.items()) if c["class"] != c["second_pass"]]
    both = [d for d in dis if d[1] in scored_class and d[2] in scored_class]
    one = [d for d in dis if (d[1] in scored_class) != (d[2] in scored_class)]
    print(f"   the {len(dis)} disagreements: both passes score the row {len(both)}, "
          f"one pass scores it {len(one)}, neither {len(dis) - len(both) - len(one)}")
    print("     one pass scores it: " + "; ".join(f"row {i} {a}/{b}" for i, a, b in one))

    print("\n3. What the scored rows state about their own criterion")
    scored = [r for r, _ in collapse(rows, classes, "class", "first")]
    bars = [r for r in scored if BAR.search(full[r["idx"]][5] + " " + full[r["idx"]][6])]
    levels = [r for r in scored if LEVEL.search(full[r["idx"]][5] + " " + full[r["idx"]][6])]
    print(f"   scored tests (first pass): {len(scored)}")
    print(f"   rows matching a requirement keyword (required, needed, floor, limit, minimum, target, missed): {len(bars)}")
    read = [pr for _, prs in BAR_READ.values() for pr in prs]
    assert sorted(read) == sorted(r["pr"] for r in bars), "the hand reading must cover exactly the keyword matches"
    for label, prs in BAR_READ.values():
        print(f"     read by hand, {label}: {len(prs)} (" + ", ".join("#" + pr for pr in prs) + ")")
    print("   Rows without a keyword were not read for bars, so the first count is neither a total nor a lower bound.")
    print(f"   label a p value: {len(levels)}"
          + (" (" + ", ".join("#" + r["pr"] for r in levels) + ")" if levels else ""))
    scored_idx = {r["idx"] for r in scored}
    for name, items in (("TAIL_UNLABELLED", TAIL_UNLABELLED), ("TAIL_IN_WORDS", TAIL_IN_WORDS),
                        ("LEVEL_STATED", LEVEL_STATED), ("LEVEL_SECONDARY", LEVEL_SECONDARY)):
        for item in items:
            idx, pr, quote = item[0], item[1], item[-1]
            assert idx in scored_idx and rows[idx]["pr"] == pr, (name, idx)
            assert quote in full[idx][5] + " " + full[idx][6], (name, idx)
    print(f"   read in full after the third review, all {len(scored)} scored rows, for a null tail or a level in any wording:")
    print(f"     give a null tail as a number without the label 'p': {len(TAIL_UNLABELLED)} ("
          + ", ".join("#" + pr for _, pr, _ in TAIL_UNLABELLED) + ")")
    print(f"     say in words that the result ties its null: {len(TAIL_IN_WORDS)} ("
          + ", ".join("#" + pr for _, pr, _ in TAIL_IN_WORDS) + ")")
    print(f"     state a significance level for the scored comparison: {len(LEVEL_STATED)} ("
          + ", ".join(f"#{pr} at {a:g}: \"{q}\"" for _, pr, a, q in LEVEL_STATED) + ")")
    print(f"     set a secondary check against a percentile of a null, with no single level: {len(LEVEL_SECONDARY)} ("
          + ", ".join(f"#{pr}: \"{q}\"" for _, pr, q in LEVEL_SECONDARY) + ")")
    e_stated = sum(a for _, _, a, _ in LEVEL_STATED)
    n_assumed = len(scored) - len(LEVEL_STATED)
    pos_stated = sum(1 for idx, _, _, _ in LEVEL_STATED
                     if "positive" in (classes[idx]["class"], classes[idx]["second_pass"]))
    print(f"   E from stated levels only, as the plan asks: {e_stated:.2f} from {len(LEVEL_STATED)} test, "
          f"with {pos_stated} positive in either pass")
    print(f"   E with {ALPHA} assumed for the other {n_assumed}: {e_stated:.2f} + {ALPHA * n_assumed:.2f} "
          f"= {e_stated + ALPHA * n_assumed:.2f}, unchanged")
    print(f"   For those {n_assumed} rows neither a pass bar nor a reported tail is a significance level, "
          "so 0.05 is not their chance of passing.")
    print("   E is therefore an illustration of scale, not a count expected by chance.")

    print("\n4. Keyword tally of the 'Decision and next step' cell, all 143 rows")
    text = [full[r["idx"]][6].lower() for r in rows]
    hit = {k: [any(w in t for w in ws) for t in text] for k, ws in ASKS.items()}
    for k, flags in sorted(hit.items(), key=lambda kv: -sum(kv[1])):
        print(f"   {sum(flags):3d}/143  {sum(flags) / 143:5.1%}  {k}")
    any_five = sum(any(hit[k][i] for k in hit) for i in range(len(text)))
    not_in_hand = sum(any(w in t for w in NOT_IN_HAND) for t in text)
    print(f"   {any_five:3d}/143  {any_five / 143:5.1%}  any of the five lists above")
    print(f"   {not_in_hand:3d}/143  {not_in_hand / 143:5.1%}  a separate list: " + ", ".join(repr(w) for w in NOT_IN_HAND))
    for k, ws in OMITTED.items():
        n = sum(any(w in t for w in ws) for t in text)
        print(f"   {n:3d}/143  {n / 143:5.1%}  {k} (computed with the others, left off the first page)")

    print("\n5. The plan's second abstention share: eligibility rules removed most candidate cues")
    short = [r for r in scored if any(w in (full[r["idx"]][5] + " " + full[r["idx"]][6]).lower() for w in SHORTFALL)]
    print(f"   keyword proxy, scored tests whose row says the sample fell short of what the test needed: "
          f"{len(short)}/{len(scored)} = {len(short) / len(scored):.1%}")
    by_class = {}
    for r in short:
        by_class[classes[r["idx"]]["class"]] = by_class.get(classes[r["idx"]]["class"], 0) + 1
    print("     by first-pass class: " + ", ".join(f"{k} {v}" for k, v in sorted(by_class.items())))
    scored_ids = {r["idx"] for r in scored}
    mention = [r for r in scored if COUNT_WORDS.search(full[r["idx"]][5])]
    print(f"   scored rows whose evidence cell uses an eligibility word: {len(mention)}; "
          f"of these, read by hand, {len(BOTH_COUNTS)} give both a candidate and a retained count:")
    most = 0
    for idx, cand, kept, quote in BOTH_COUNTS:
        assert idx in scored_ids and quote in full[idx][5], idx
        lost = 1 - kept / cand
        most += lost > 0.5
        print(f"     row {idx} (#{rows[idx]['pr']}): {kept} of {cand} kept, {lost:.0%} removed; \"{quote}\"")
    print(f"   The plan's second abstention share, as far as the log allows: {most} of {len(scored)} scored tests "
          f"say in their own row that eligibility removed most candidate cues.")
    print(f"   {len(scored) - len(BOTH_COUNTS)} rows do not give both counts, so this is a lower bound and not a rate.")


if __name__ == "__main__":
    main()

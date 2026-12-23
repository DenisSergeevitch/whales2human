#!/usr/bin/env python3
"""Independent check for the long-coda-long-pause plan (stdlib only).

Usage: python3 -I long-coda-long-pause_check.py <path/to/sperm-whale-dialogues.csv>

Per tag (dev, then later): eligible cue count, mean ln(reply start - cue end)
(outcome) and mean ln(cue duration) (cue). Totals pool all events per set.
"""
import csv
import math
import sys
from collections import defaultdict

DEV_TAGS = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER_TAGS = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
N_ICI = 28            # ICI1..ICI28 columns; gaps used are ICI1..ICI(n-1)
MAX_GAP_S = 1.0
MIN_CLICKS = 3
REPLY_WINDOW_S = 10.0
RECIPIENT_LOOKBACK_S = 60.0


def parse_coda(row_no, row):
    n = int(float(row["nClicks"]))
    k = max(n - 1, 0)
    if k > N_ICI:
        raise ValueError(f"row {row_no}: nClicks={n} needs more than {N_ICI} ICI columns")
    gaps = [float(row[f"ICI{i}"]) for i in range(1, k + 1)]
    start = float(row["TsTo"])
    duration = sum(gaps)
    valid = n >= MIN_CLICKS and all(0.0 < g <= MAX_GAP_S for g in gaps)
    return {
        "row": row_no, "role": row["Whale"], "start": start,
        "end": start + duration, "duration": duration, "valid": valid,
    }


def score_rec(codas):
    """Yield (tag-independent) (outcome, cue_ln_duration) for each eligible cue."""
    codas.sort(key=lambda c: (c["start"], c["row"]))
    for cue in codas:
        if not cue["valid"]:
            continue
        cs, ce = cue["start"], cue["end"]
        others = [c for c in codas if c["role"] != cue["role"]]
        busy = any(
            c["start"] <= ce and c["end"] > cs
            for c in others
        )
        if busy:
            continue
        reply = next((c for c in others if ce < c["start"] <= ce + REPLY_WINDOW_S), None)
        if reply is None or not reply["valid"]:
            continue
        recip = [
            c for c in codas
            if c["role"] == reply["role"] and cs - RECIPIENT_LOOKBACK_S <= c["start"] < cs
        ]
        if not recip or not recip[-1]["valid"]:
            continue
        yield math.log(reply["start"] - ce), math.log(cue["duration"])


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: long-coda-long-pause_check.py <csv>")
    wanted = set(DEV_TAGS) | set(LATER_TAGS)
    recs = defaultdict(list)
    with open(sys.argv[1], newline="", encoding="utf-8") as fh:
        for row_no, row in enumerate(csv.DictReader(fh), start=2):
            if row["REC"][:6] in wanted:
                recs[row["REC"]].append(parse_coda(row_no, row))

    per_tag = defaultdict(lambda: [0, 0.0, 0.0])  # count, sum outcome, sum cue
    for rec, codas in recs.items():
        tag = rec[:6]
        for outcome, cue in score_rec(codas):
            acc = per_tag[tag]
            acc[0] += 1
            acc[1] += outcome
            acc[2] += cue

    def line(label, count, s_out, s_cue, width=8):
        mo = s_out / count if count else float("nan")
        mc = s_cue / count if count else float("nan")
        return f"{label:<{width}} eligible={count:<5d} mean_outcome={mo:.3f} mean_cue_lnDur={mc:.3f}"

    print("Per tag (plan: long-coda-long-pause; outcome = ln(reply start - cue end), cue = ln(cue duration))")
    totals = {}
    for name, tags in (("dev", DEV_TAGS), ("later", LATER_TAGS)):
        tot = [0, 0.0, 0.0]
        for tag in tags:
            cnt, so, sc = per_tag.get(tag, [0, 0.0, 0.0])
            print(line(f"{name}:{tag}", cnt, so, sc, width=16))
            tot[0] += cnt; tot[1] += so; tot[2] += sc
        totals[name] = tot
    print()
    for name in ("dev", "later"):
        cnt, so, sc = totals[name]
        print(line(f"TOTAL {name}", cnt, so, sc, width=16))


if __name__ == "__main__":
    main()

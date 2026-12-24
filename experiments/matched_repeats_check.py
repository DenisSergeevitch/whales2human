#!/usr/bin/env python3
"""Independent recount for the matched-repeats plan (stdlib only).

Usage: python3 -I matched-repeats_check.py <csv>
"""
import csv
import math
import sys
from collections import Counter, defaultdict

SLUG = "matched-repeats"
DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
TAGS = set(DEV + LATER)
MIN_CLICKS = 3

INTERPRETATION = (
    "Interpretation: eligible = cue coda valid (>=3 clicks, gaps in (0,1]), no other role busy "
    "during or at the end of the cue, and a reply exists: first other-role coda with start in "
    "(cue end, cue end+10]. Recipient = reply's role; its last own coda before cue start must start "
    "in [cue start-60, cue start). Cue = 1 if cue clicks == recipient last clicks. "
    "Outcome = 1 if reply clicks == recipient last clicks. No separate horizon rule."
)


def load(path):
    files = defaultdict(list)
    bad_gap = 0
    with open(path, newline="") as fh:
        for row_no, row in enumerate(csv.DictReader(fh), start=2):
            rec = row["REC"]
            if rec[:6] not in TAGS:
                continue
            n = int(row["nClicks"])
            gaps, ok = [], True
            for k in range(1, n):
                try:
                    gaps.append(float(row[f"ICI{k}"]))
                except (KeyError, TypeError, ValueError):
                    gaps.append(None)
                    ok = False
            if not ok:
                bad_gap += 1
            start = float(row["TsTo"])
            end = start + sum(g for g in gaps if g is not None)
            valid = ok and n >= MIN_CLICKS and all(0.0 < g <= 1.0 for g in gaps)
            files[rec].append({"row": row_no, "tag": rec[:6], "role": row["Whale"],
                               "n": n, "start": start, "end": end, "gaps": gaps, "valid": valid})
    for codas in files.values():
        codas.sort(key=lambda c: (c["start"], c["row"]))
    return files, bad_gap


def busy(cue, others):
    """Another role's coda overlaps the cue at any point (corrected after review: earlier starts count too)."""
    cs, ce = cue["start"], cue["end"]
    return any(o["start"] <= ce and o["end"] > cs for o in others)


def analyze(files):
    found = []  # (tag, cue value, outcome)
    for codas in files.values():
        for c in codas:
            if not c["valid"]:
                continue
            others = [o for o in codas if o["role"] != c["role"]]
            if busy(c, others):
                continue
            reply = next((o for o in others if c["end"] < o["start"] <= c["end"] + 10.0), None)
            if reply is None:
                continue
            mine = [o for o in codas if o["role"] == reply["role"] and o["start"] < c["start"]]
            if not mine or mine[-1]["start"] < c["start"] - 60.0:
                continue
            last = mine[-1]
            found.append((c["tag"], int(c["n"] == last["n"]), int(reply["n"] == last["n"])))
    return found


def summarize(found, counts):
    print(f"{'tag':8}{'set':7}{'codas':>8}{'eligible':>10}{'outcome=1':>11}{'mean_cue':>10}")
    for label, tags in (("dev", DEV), ("later", LATER)):
        tot_e = tot_o = 0
        for t in tags:
            rows = [r for r in found if r[0] == t]
            e = len(rows)
            o = sum(r[2] for r in rows)
            m = sum(r[1] for r in rows) / e if e else float("nan")
            tot_e += e
            tot_o += o
            print(f"{t:8}{label:7}{counts[t]:>8}{e:>10}{o:>11}{m:>10.3f}")
        print(f"{label} total: eligible {tot_e}, outcome=1 {tot_o}")


if __name__ == "__main__":
    files, bad = load(sys.argv[1])
    counts = Counter(c["tag"] for codas in files.values() for c in codas)
    print(f"slug: {SLUG}")
    print(INTERPRETATION)
    print(f"codas with an unparseable gap inside nClicks-1: {bad}")
    print("Outcome is binary (count of outcome=1); cue is binary (mean = share of cue 1).")
    summarize(analyze(files), counts)

#!/usr/bin/env python3
"""Independent recount for the interrupted-yields plan (stdlib only).

Usage: python3 -I interrupted-yields_check.py <csv>
"""
import csv
import math
import sys
from collections import Counter, defaultdict

SLUG = "interrupted-yields"
DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
TAGS = set(DEV + LATER)
MIN_CLICKS = 3

INTERPRETATION = (
    "Interpretation: each caller coda C is paired with the other-role coda R that started latest "
    "among those still going at C's start (R.start < C.start <= R.end) or ended 0-2 s before C; "
    "each R keeps only its first such C (dedupe before eligibility); cue = 1 if C.start <= R.end. "
    "Eligible = R and C valid, R has own coda in [R.start-60, R.start), R's next own coda (if any) "
    "starts after C; outcome = (R next - R start) > (R start - R prev), if no next own coda within 60 s "
    "then outcome 1 only when last onset >= R.start+60."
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


def analyze(files):
    found = []  # (tag, cue value, outcome)
    for codas in files.values():
        last_onset = max(c["start"] for c in codas)
        pairs = {}  # R row -> (R, C, cue); first C wins because codas are time-ordered
        for c in codas:
            cands = [r for r in codas if r["role"] != c["role"] and (
                r["start"] < c["start"] <= r["end"] + 2.0)]
            if not cands:
                continue
            r = max(cands, key=lambda x: (x["start"], x["row"]))
            cue = int(c["start"] <= r["end"])
            pairs.setdefault(r["row"], (r, c, cue))
        for r, c, cue in pairs.values():
            if not (r["valid"] and c["valid"]):
                continue
            own = [x for x in codas if x["role"] == r["role"]]
            prev = [x for x in own if r["start"] - 60.0 <= x["start"] < r["start"]]
            if not prev:
                continue
            nxt = next((x for x in own if x["start"] > r["start"]), None)
            if nxt is not None and nxt["start"] <= c["start"]:
                continue
            if nxt is not None and nxt["start"] - r["start"] <= 60.0:
                outcome = int(nxt["start"] - r["start"] > r["start"] - prev[-1]["start"])
            else:
                if last_onset < r["start"] + 60.0:
                    continue
                outcome = 1
            found.append((r["tag"], cue, outcome))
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

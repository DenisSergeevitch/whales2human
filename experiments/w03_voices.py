"""Are W03's two voices two whales? Implements w03-voices-plan.md. Standard library only.

    python3 -I experiments/w03_voices.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S01/sperm-whale-dialogues.csv"
"""
import csv
import hashlib
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

TABLE_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DECISIVE = {(1784, 1785), (1917, 1918)}


def check(path, sha):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha:
        raise SystemExit(f"Unexpected checksum: {path}")


def main(table, dialogues):
    check(table, TABLE_SHA)
    check(dialogues, S01_SHA)
    with open(dialogues, newline="", encoding="utf-8") as f:
        s01 = {i: r for i, r in enumerate(csv.DictReader(f), start=2)}
    by_key = defaultdict(list)
    with open(table, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            clicks = [float(r[f"IPI{k}"]) for k in range(1, 41) if r[f"IPI{k}"] not in ("", "0", "0.0")]
            clicks = [x for x in clicks if 0 < x != 65535.0]
            r["clicks"] = clicks
            by_key[(r["REC"], round(float(r["TsTo"]), 3))].append(r)
    focal = defaultdict(list)
    for rs in by_key.values():
        for r in rs:
            if r["Focal"] == "1.0" and r["clicks"]:
                focal[r["Tag"]].append(st.median(r["clicks"]))
    # Single-credit signatures need cross-tag links; on these tags only sw078a and sw090a had
    # another tag that day. The decisive date (26 March 2015) had one tag, so all focal codas count.
    sig = {t: st.median(v) for t, v in focal.items() if len(v) >= 10}

    def lookup(n):
        row = s01[n]
        rs = by_key.get((row["REC"], round(float(row["TsTo"]), 3)), [])
        return (row, rs[0]) if len(rs) == 1 else (row, None)

    with open(Path(__file__).with_name("paired-starts.csv"), newline="", encoding="utf-8") as f:
        pairs = list(csv.DictReader(f))
    print("date        rows        roles  IPI earlier  IPI later  dIPI    max gap diff  class       margin_ms  both_split")
    verdicts = {}
    for p in pairs:
        if not (p["earlier"].isdigit() and p["later"].isdigit()):
            print(f"{p['date']}  {p['earlier']}/{p['later']}  abstain (May 2018, no IPI in S19A)")
            continue
        e, l = int(p["earlier"]), int(p["later"])
        (re_, te), (rl, tl) = lookup(e), lookup(l)
        if te is None or tl is None or not te["clicks"] or not tl["clicks"]:
            print(f"{p['date']}  {e}/{l}  abstain (not joined)")
            continue
        ie, il = st.median(te["clicks"]), st.median(tl["clicks"])
        d = abs(ie - il)
        ge = [float(re_[f"ICI{k}"]) for k in range(1, int(re_["nClicks"]))]
        gl = [float(rl[f"ICI{k}"]) for k in range(1, int(rl["nClicks"]))]
        gap = max(abs(a - b) for a, b in zip(ge, gl)) * 1000
        cls = "distinct" if d > 0.10 else ("same" if d <= 0.05 else "ambiguous")
        if cls == "same" and gap < 2:
            cls = "echo-like"
        mark = " *" if (e, l) in DECISIVE else ""
        print(f"{p['date']}  {e}/{l}{mark:2s}  {re_['Whale']}/{rl['Whale']}    {ie:.4f}      {il:.4f}    {d:.4f}  {gap:8.1f}      {cls:10s}  {float(p['margin_ms']):8.1f}   {p['both_split']}")
        if (e, l) in DECISIVE:
            verdicts[(e, l)] = cls
            tag = te["Tag"]
            for name, t in (("earlier", te), ("later", tl)):
                c = t["clicks"]
                print(f"      {name}: {len(c)} click IPIs {min(c):.4f}-{max(c):.4f} ms; "
                      f"distance to {tag} wearer signature {sig[tag]:.4f}: {abs(st.median(c) - sig[tag]):.4f} ms")
    if any(v == "echo-like" for v in verdicts.values()):
        verdict = "COUNTEREXAMPLE (a decisive pair is echo-like)"
    elif verdicts and all(v == "distinct" for v in verdicts.values()):
        verdict = "SUPPORTED BY VOICE (both decisive pairs are distinct voices)"
    else:
        verdict = "UNRESOLVED"
    print(f"\nDecisive pairs (*): {verdicts}\nVerdict: {verdict}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

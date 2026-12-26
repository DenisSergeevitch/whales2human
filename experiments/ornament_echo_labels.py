#!/usr/bin/env python3
"""POST HOC, 26 December 2026, after a second check of the corrected page.

The authors' ornament rule is not known. How many marks used by ornament_echo.py
rest on a coda that starts at or after the target T depends on the rule assumed:
- either:  one click more than the same role's previous or next coda (the reading
           in section C of ornament_echo_review.py);
- nearest: one click more than the nearer of those two only (T-1034, C5, "nearest
           neighbour"; a tie goes to the earlier coda).
Both within 10 s between starts. Also prints where the turns with a long caller
history lie, and how many cues lie on the five dates that the links of #1053 cover.
Nothing here changes the frozen plan, scorer or verdict.
"""
import argparse
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ornament_echo as oe  # noqa: E402
import ornament_echo_review as rv  # noqa: E402

# dates with at least one link in the table of experiments/ornament-agreement.md
LINK_DATES = {"2015-03-19", "2015-03-31", "2015-04-01", "2014-04-29", "2016-05-12"}


def supporters(rows, nearest):
    """row index -> starts of the own-role neighbours that support a mark under the rule"""
    groups, out = defaultdict(list), {}
    for r in rows:
        groups[(r["rec"], r["whale"])].append(r)
    for g in groups.values():
        g.sort(key=lambda r: (r["t"], r["i"]))
        for k, r in enumerate(g):
            near = [q for q in g[max(0, k - 1):k] + g[k + 1:k + 2] if abs(q["t"] - r["t"]) <= rv.NEIGHBOUR]
            near.sort(key=lambda q: (abs(q["t"] - r["t"]), q["t"]))
            out[r["i"]] = [q["t"] for q in (near[:1] if nearest else near) if r["n"] == q["n"] + 1]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--ornaments", required=True)
    a = ap.parse_args()
    for key in ("dialogues", "ornaments"):
        if oe.sha256(getattr(a, key)) != oe.SHA[key]:
            sys.exit(f"checksum mismatch: {key}")
    rows = oe.load_rows(a.dialogues, oe.load_labels(a.ornaments))
    units, _ = oe.build_units(rows)
    t = {r["i"]: r["t"] for r in rows}
    marked = {r["i"] for r in rows if r["orn"]}
    print("POST HOC, after a second check; does not change the frozen verdict")
    for name, nearest in (("either", False), ("nearest", True)):
        sup = supporters(rows, nearest)
        rule = {i for i, s in sup.items() if s}

        def late(i, target):
            return bool(sup[i]) and min(sup[i]) >= t[target]
        h = [u for u in units if u["x"] and late(u["Hi"], u["Ti"])]
        p = [u for u in units if u["base"][0] and late(u["Pi"], u["Ti"])]
        drop = {u["Ti"] for u in h + p}
        print(f"\nrule '{name}': fits {len(rule & marked)} of {len(marked)} marked codas and {len(rule - marked)} unmarked ones")
        print(f"marks resting only on a coda that starts at or after T: cue H {len(h)} of {sum(u['x'] for u in units)}, "
              f"own coda P {len(p)} of {sum(u['base'][0] for u in units)}")
        rv.line("without those turns", [u for u in units if u["Ti"] not in drop])
    blk = rv.block_ids(rows)
    first = {}
    for r in sorted(rows, key=lambda r: r["t"]):
        first.setdefault((r["rec"], r["whale"]), blk[r["i"]])
    span = [u for u in units if u["B"] != 1 and first[(u["rec"], u["B"])] != blk[u["Ti"]]]
    big = [u for u in span if u["date"] == "2015-03-02"]
    print(f"\nhistory of a non-wearer B reaching into an earlier 12 s block: {len(span)} turns ({sum(u['x'] for u in span)} cue turns), "
          f"of them on 2015-03-02 {len(big)} ({sum(u['x'] for u in big)} cue turns)")
    print(f"cues on the five dates with links in #1053: {sum(u['x'] for u in units if u['date'] in LINK_DATES)} of "
          f"{sum(u['x'] for u in units)}; on 2015-03-02 {sum(u['x'] for u in units if u['date'] == '2015-03-02')}")


if __name__ == "__main__":
    main()

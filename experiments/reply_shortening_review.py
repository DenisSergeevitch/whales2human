#!/usr/bin/env python3
"""Review check for T-1055: are other voices equally present after q?

Written after the scored run, in answer to a review of pull request 1055.
The scored pairs require another role to start in the 20 s before p. Nothing
required one after q. The short windows around the pair are balanced, the
20 s context is not. This script counts how many scored pairs have no other
role starting in the 20 s after q, and repeats the primary comparison on the
pairs that do, with the residuals of the scored run.

Nothing here changes the frozen scorer or its output.
Page: theories/failed/reply-shortening.md. Standard library only.
"""
import argparse
import math
import pathlib
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reply_shortening as rs  # noqa: E402


def later_context(x, recs):
    """Another role starts in [q + 0.5, q + 20), the mirror of the context rule."""
    q = x["q"]
    return any(c.role != x["role"] and q.on + rs.EDGE <= c.on < q.on + rs.CONTEXT
               for c in recs[x["rec"]])


def scored(items, flag, key):
    """The pairs that sit in a stratum holding both classes."""
    cells = defaultdict(lambda: [0, 0])
    for x in items:
        cells[key(x)][0 if flag(x) else 1] += 1
    return [x for x in items if all(cells[key(x)])]


def show(name, r, percent=True):
    change = f" ({100 * (math.exp(r.t) - 1):+.1f}%)" if percent else ""
    print(f"  {name:<46} T {r.t:+.5f}{change}  p {r.p:.4f}  "
          f"pairs {r.n1}/{r.n0}  strata {r.used}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv (S01)")
    ap.add_argument("--no-checksum", action="store_true", help="skip the input checksum")
    args = ap.parse_args()
    recs = rs.load(args.dialogues, check=not args.no_checksum)
    kept, _ = rs.one_view(recs)
    kept = {k: v for k, v in kept.items() if rs.date(k) in rs.DEVELOPMENT}
    items = rs.build_pairs(kept)
    rs.add_residuals(items, rs.DEVELOPMENT)
    sym = rs.revised_set(items)
    mid = lambda x: x["mid"]
    e = lambda x: x["e"]

    print("REVIEW CHECK. Written after the scored run; the frozen output is unchanged.\n")
    primary = rs.stratified(sym, mid, e, rs.key_revised, rs.PERMS, rs.SEED)
    show("primary as scored", primary)

    used = scored(sym, mid, rs.key_revised)
    for flag, name in ((True, "with a reply"), (False, "without a reply")):
        group = [x for x in used if x["mid"] == flag]
        none = sum(not later_context(x, kept) for x in group)
        print(f"  scored pairs {name}: {len(group)}; no other role starts in the 20 s after q: "
              f"{none} ({100 * none / len(group):.1f}%)")
    last = sum(1 for x in used if not x["mid"] and not later_context(x, kept)
               and not any(c.role != x["role"] and c.on > x["q"].on for c in kept[x["rec"]]))
    print(f"  of the unanswered ones, no other role starts anywhere later in the recording: {last}")

    both = [x for x in sym if later_context(x, kept)]
    print("\nPairs with another role starting in the 20 s before p and in the 20 s after q")
    show("same residuals, strata as scored", rs.stratified(both, mid, e, rs.key_revised, rs.PERMS, rs.SEED + 60))
    show("raw change d", rs.stratified(both, mid, lambda x: x["d"], rs.key_revised, rs.PERMS, rs.SEED + 61))
    show("clicks dropped (sign of p - q)", rs.stratified(
        both, mid, lambda x: x["clicks"], rs.key_revised, rs.PERMS, rs.SEED + 62), percent=False)
    show("without 2015-03-02", rs.stratified(
        [x for x in both if x["date"] != rs.LARGEST], mid, e, rs.key_revised, rs.PERMS, rs.SEED + 63))
    print("\nPairs with no other role starting in the 20 s after q")
    lone = [x for x in sym if not later_context(x, kept)]
    show("same residuals, strata as scored", rs.stratified(lone, mid, e, rs.key_revised, rs.PERMS, rs.SEED + 64))
    print("\nDoes the later context itself go with a longer or shorter q? (reply held in the strata)")
    show("later context against none", rs.stratified(
        sym, lambda x: later_context(x, kept), e, lambda x: rs.key_revised(x) + (x["mid"],),
        rs.PERMS, rs.SEED + 65))


if __name__ == "__main__":
    main()

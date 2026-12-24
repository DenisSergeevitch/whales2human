#!/usr/bin/env python3
"""Post hoc for T-1034: what the surviving ornament result rests on.

Written after the frozen scorer had run and returned its reading. Nothing
here was planned, and nothing here changes that reading. It asks three things
the frozen output raised: whether one recording date carries the result, what
kind of change follows an ornament, and why requiring two different roles for
a pair (frozen step C6) removes a third of the excess when only 42 of 1,280
close pairs share a role.

Plan and limits: theories/current/ornament-change.md
"""
import argparse
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ornament_change as oc  # noqa: E402


def leave_one_date_out(rows, labels):
    print("1. C2 and C3 with one recording date left out")
    blocks = oc.file_blocks(rows)
    fwd = oc.records(rows, labels, blocks)
    bwd = oc.records(rows, labels, blocks, backwards=True)
    for k, date in enumerate(sorted({oc.DATES[r.book] for r in rows})):
        f = oc.stratified([r for r in fwd if oc.DATES[r.book] != date], oc.SEED + 200 + k)
        b = oc.stratified([r for r in bwd if oc.DATES[r.book] != date], oc.SEED + 300 + k)
        print(f"   without {date}: forward {f.obs} vs {f.expected:.1f}, MH {oc.fmt(f.mh)}, "
              f"p {f.p:.4f}; backwards {b.obs} vs {b.expected:.1f}, p {b.p:.4f}")


def kinds_of_change(rows, labels):
    print("\n2. What the change is, published flags")
    blocks = oc.file_blocks(rows)
    tally = {True: Counter(), False: Counter()}
    for r in oc.records(rows, labels, blocks):
        if r.final:
            kind = "block ends here"
        elif not r.change:
            kind = "no change"
        else:
            kind = "a pair appears" if r.flag == 0 else "pairing stops"
        tally[r.orn][kind] += 1
    for kind in ("block ends here", "a pair appears", "pairing stops", "no change"):
        a, c = tally[True][kind], tally[False][kind]
        na, nc = sum(tally[True].values()), sum(tally[False].values())
        print(f"   {kind:<16} ornamented {a}/{na} = {a / na:.3f}   others {c}/{nc} = {c / nc:.3f}")


def same_role_pairs(rows, labels):
    print("\n3. Close pairs that share a role, and where they fall")
    blocks = oc.file_blocks(rows)
    where = {}
    for ids in blocks:
        for j, i in enumerate(ids):
            where[i] = (ids, j)
    pairs = [(ids[j], ids[j + 1]) for ids in blocks for j in range(len(ids) - 1)
             if rows[ids[j + 1]].t - rows[ids[j]].t < oc.PAIR_GAP
             and rows[ids[j + 1]].whale == rows[ids[j]].whale]
    with_orn = sum(1 for a, b in pairs if labels[a] or labels[b])
    second = sum(1 for a, b in pairs if labels[b])
    first = sum(1 for a, b in pairs if labels[a])
    print(f"   {len(pairs)} same-role close pairs; an ornamented coda is a member of {with_orn} "
          f"(first member {first}, second member {second})")
    n_orn = sum(labels)
    print(f"   share of all codas that are ornamented: {n_orn}/{len(rows)} = {n_orn / len(rows):.3f}; "
          f"share of same-role pair members: {first + second}/{2 * len(pairs)} = "
          f"{(first + second) / (2 * len(pairs)):.3f}")
    gaps = sorted(rows[b].t - rows[a].t for a, b in pairs)
    print(f"   start-to-start gap in those pairs: median {gaps[len(gaps) // 2]:.2f} s, "
          f"shortest {gaps[0]:.2f} s, longest {gaps[-1]:.2f} s")
    by_date = Counter(oc.DATES[rows[a].book] for a, b in pairs)
    print("   by date: " + ", ".join(f"{d} {n}" for d, n in sorted(by_date.items())))

    pub = {r.idx: r for r in oc.records(rows, labels, blocks)}
    two = {r.idx: r for r in oc.records(rows, labels, blocks, two_roles=True)}
    moved = [i for i in pub if pub[i].orn and pub[i].change != two[i].change]
    gained = sum(1 for i in moved if two[i].change)
    print(f"   ornamented codas whose outcome differs between the two flags: {len(moved)} "
          f"({len(moved) - gained} lose the change, {gained} gain one)")
    own = 0
    for i in moved:
        ids, j = where[i]
        ahead = ids[j:j + 5]
        own += any(a in ahead and b in ahead and rows[a].whale == rows[i].whale for a, b in pairs)
    print(f"   in {own} of them the same-role pair ahead is the ornament's own caller")
    o_moved = [i for i in pub if not pub[i].orn and pub[i].change != two[i].change]
    n_other = sum(1 for r in pub.values() if not r.orn)
    print(f"   other codas whose outcome differs: {len(o_moved)}/{n_other} = "
          f"{len(o_moved) / n_other:.3f}; ornamented: {len(moved)}/150 = {len(moved) / 150:.3f}")


def two_role_strata(rows, labels):
    print("\n4. Frozen step C6 in full: a pair needs two different roles")
    f, b, s, t = oc.analyse(rows, labels, oc.SEED + 30, two_roles=True)
    oc.show_strat("   forward", s)
    dev = [r for r in f if oc.DATES[r.book] in oc.DEVELOPMENT]
    oc.show_strat("   forward, seven development dates", oc.stratified(dev, oc.SEED + 31), detail=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv (S01)")
    ap.add_argument("--ornaments", required=True, help="path to the authors' ornaments.p (S01)")
    args = ap.parse_args()
    for path, want in ((args.dialogues, oc.SHA_DIALOGUES), (args.ornaments, oc.SHA_ORNAMENTS)):
        if oc.sha256(path) != want:
            sys.exit(f"checksum mismatch for {path.rsplit('/', 1)[-1]}")
    rows, labels = oc.load_dialogues(args.dialogues), oc.load_labels(args.ornaments)
    print("POST HOC. Written after the frozen run; changes no reading.\n")
    leave_one_date_out(rows, labels)
    kinds_of_change(rows, labels)
    same_role_pairs(rows, labels)
    two_role_strata(rows, labels)


if __name__ == "__main__":
    main()

"""Test a single omission from the 13 joint starts. See priority-plan.md."""

import argparse
import csv
import sys
from functools import reduce
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay

ALL = replay.JOINT
ID19 = 1 << 18
ID21 = 1 << 20
OMIT = {ALL ^ (1 << i): i + 1 for i in range(13)}
BASES = [ALL, *OMIT, 84, 4956]


def score(context, mask, check=False):
    oc, grouped, build = context
    keys, design = zip(*build(mask))
    assert len(set(keys)) == len(keys)
    events = [[x[p]] + x[:p] + x[p + 1 :] for _, x, p in design]
    ids = [n for n, _, _ in design]
    row = dict(mask=mask, returns=len(events), recent=oc.observed(design))
    for name, labels in [("original", ids), ("blocked", [grouped[n] for n in ids])]:
        scores, beta, folds = replay.models(events, labels)
        gain = float(scores.mean())
        row[name] = gain
        row[name + "_equal"] = sum(folds.values()) / len(folds)
        if check:
            ref = [(n, x, p) for n, (_, x, p) in zip(labels, design)]
            other, per = oc.heldout(ref)
            assert abs(other - gain) < 1e-8 and (other > 0) == (gain > 0)
            assert per.keys() == folds.keys()
            for k, (_, mean) in per.items():
                assert abs(mean - folds[k]) < 1e-8
            # Trace the two possible continuations and the mark following ID 6.
            for (tag, mark, time), value in zip(keys, scores, strict=True):
                if tag == "CETI23-223 2.867" and mark in ("add-8", "add-21", "row-202"):
                    print(" ", name, tag, mark, f"{time:.6f} s", f"{value:+.8f} nats")
            if name == "blocked":
                # The conservative block holding 222 and 223.
                k = next(
                    i for i, block in enumerate(replay.BLOCKS) if "222" in block.split()
                )
                n, g = per[k]
                print(
                    "  B10 returns",
                    n,
                    "total nats",
                    n * g,
                    "other folds",
                    gain * len(events) - n * g,
                )
    row["beta"] = beta
    return row


def summary(base, rows):
    assert len(rows) == 4096
    for included in (False, True):
        group = [r for r in rows if bool(r["mask"] & ID19) == included]
        assert len(group) == 2048
        shared = [r["mask"] for r in group if max(r["original"], r["blocked"]) <= 0]
        print(
            "joint",
            base,
            "omission",
            OMIT.get(base),
            "ID 19",
            included,
            "shared",
            len(shared),
        )
        for name in ("original", "blocked", "original_equal", "blocked_equal"):
            worst = min(group, key=lambda r: r[name])
            print(
                name,
                "losses",
                sum(r[name] <= 0 for r in group),
                "min",
                worst[name],
                "mask",
                worst["mask"],
            )
        if shared:
            size = min(m.bit_count() for m in shared)
            print("common extras", replay.selected(reduce(int.__and__, shared) & ~ALL))
            print(
                "fewest extras",
                size - base.bit_count(),
                "masks",
                [m for m in shared if m.bit_count() == size],
            )
    print(
        "closest event-weighted gain to zero",
        min(abs(r[c]) for r in rows for c in ("original", "blocked")),
        flush=True,
    )


def compare(rows):
    """Keep the planned test separate from the two previously selected examples."""
    assert len(rows) == len({r["mask"] for r in rows}) == 65536
    print(
        "Largest conservative minus original gain",
        max(r["blocked"] - r["original"] for r in rows),
    )
    print("Largest cue coefficient", max(r["beta"] for r in rows))
    if any(
        abs(r[c]) <= 1e-8
        for r in rows
        for c in ("original", "blocked", "original_equal", "blocked_equal")
    ):
        raise ArithmeticError("Inconclusive sign. Recheck gains at higher precision.")
    primary = [r for r in rows if (r["mask"] & ALL) in OMIT]
    assert len(primary) == 13 * 4096
    for flag in (False, True):
        part = [r for r in primary if bool(r["mask"] & ID19) == flag]
        bad = [r for r in part if max(r["blocked"], r["original"]) <= 0]
        print(
            "Single omissions, ID 19", flag, "shared losses", len(bad), "of", len(part)
        )
    # Post hoc. Search only the 12 extras, free to vary in every family.
    shared = [r["mask"] for r in rows if max(r["original"], r["blocked"]) <= 0]
    print("Shared losses", len(shared))
    if shared:
        print("Common extras", replay.selected(reduce(int.__and__, shared) & ~ALL))
        pairs = [
            (a, b)
            for a, b in combinations(range(14, 26), 2)
            if all(m & ((1 << (a - 1)) | (1 << (b - 1))) for m in shared)
        ]
        print("Pairs covering every shared loss", pairs)
    for subset in (0, ID21, ID19, ID19 | ID21):
        cases = [r for r in rows if r["mask"] & (ID19 | ID21) == subset]
        assert len(cases) == 16384
        print(
            "IDs 19/21 selected",
            replay.selected(subset),
            "original and blocked losses",
            *(sum(r[c] <= 0 for r in cases) for c in ("original", "blocked")),
            "minimum original",
            min(r["original"] for r in cases),
        )
    print(
        "Shared with equal folds",
        [r["mask"] for r in rows if max(r["original_equal"], r["blocked_equal"]) <= 0],
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument(
        "--joint", nargs="+", type=int, choices=BASES, help="run only these joint masks"
    )
    mode.add_argument(
        "--check",
        nargs="+",
        type=int,
        help="refit individual masks using T-465 as a cross-check",
    )
    p.add_argument("--csv", type=Path, help="new external file for per-choice gains")
    args = p.parse_args()
    bases = args.joint or BASES
    if len(set(bases)) != len(bases):
        p.error("duplicate joint mask")
    if args.check and any(m < 0 or m >= 1 << 25 for m in args.check):
        p.error("masks must select from IDs 1–25")

    # Rebuild from the 66 original files and check all ordered sample keys.
    context = replay.observations(args.data, False)
    results = []
    if args.check:
        for m in args.check:
            print("Mask", m, "IDs", replay.selected(m))
            results.append(score(context, m, check=True))
            print(results[-1])
    else:
        for base in bases:
            rows = [score(context, base | (extra << 13)) for extra in range(4096)]
            summary(base, rows)
            results.extend(rows)
        if set(bases) == set(BASES):
            compare(results)
    if args.csv:
        with args.csv.open("x", newline="") as f:
            writer = csv.DictWriter(f, list(results[0]))
            writer.writeheader()
            writer.writerows(results)


if __name__ == "__main__":
    if not __debug__ or not sys.flags.isolated:
        raise SystemExit("Use python -I without -O")
    main()

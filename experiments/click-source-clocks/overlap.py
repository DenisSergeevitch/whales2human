"""Audit overlap with the printed examples used earlier in T-2648. No relabelling."""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import movement as mv

import records as rec


def examples():
    # codaNUM2018. See overlap.md for the source and exact membership.
    known = {
        ("119a", "119b"): [
            *zip(range(8456, 8471), range(8546, 8561)),
            *zip(range(8471, 8477), range(8566, 8572)),
            *zip(range(8530, 8533), range(8624, 8627)),
        ],
        ("090a", "090b"): [
            *zip(range(7059, 7070), [*range(7344, 7350), 7359, 7353, 7360, 7361, 7354]),
            *zip([7092, 7093, 7094, 7096], [7380, 7381, 7382, 7384]),
        ],
        ("091a", "091b"): list(zip(range(7564, 7570), range(7655, 7661))),
    }
    exact = {(tags, ids) for tags, pairs in known.items() for ids in pairs}
    # All printed names, including examples without a published second view.
    named = set()
    for part in [
        "6893-6914",
        "6930-6937",
        "6940-6958",
        "7059-7073",
        "6330-6350",
        "6267-6270",
        "6238-6238",
        "6889-6892",
        "6675-6678",
        "7380-7384",
        "6681-6686",
        "5086-5095",
        "5063-5074",
        "5169-5175",
        "5190-5193",
        "7655-7660",
        "8546-8560",
        "8566-8571",
        "8624-8626",
    ]:
        lo, hi = map(int, part.split("-"))
        named.update(range(lo, hi + 1))
    if len(exact) != 45 or len(named) != 172:
        raise ValueError("check transcription")
    broad = (
        named
        | {i for _, ids in exact for i in ids}
        | set(range(8516, 8533))
        | set(range(8610, 8627))
    )
    return exact, broad


def summarize(label, cases):
    groups = defaultdict(list)
    for tags, side, hit in cases:
        groups[tags].append((side, hit))
    rates = defaultdict(list)
    for tags, rows in sorted(groups.items()):
        sides = [[v for s, v in rows if s == k] for k in (0, 1)]
        print(
            " ", *tags, *("none" if not v else f"{sum(x[0] for x in v):g}/{len(v)}" for v in sides)
        )
        if min(map(len, sides)) >= 3:
            rates[tags[0][:3]].append(np.mean([np.mean(side, axis=0) for side in sides], axis=0))
    n = len(cases)
    first = sum(s == 0 for _, s, _ in cases)
    print(
        label,
        "n/first/second",
        n,
        first,
        n - first,
        "pooled",
        mv.describe(np.sum([v for _, _, v in cases], axis=0)),
    )
    if rates:
        print(
            "  dates",
            len(rates),
            "balanced",
            mv.describe(np.mean([np.mean(v, axis=0) for v in rates.values()], axis=0)),
        )


def main(root):
    rec.verify(root)
    data, marks = rec.calls(root)
    rows = dict(enumerate(rec.rows(root / "retagged.csv"), 2))
    exact, broad = examples()

    def flags(lines):
        tags = tuple(rows[i]["Tag"][-4:] for i in lines)
        ids = tuple(int(rows[i]["codaNUM2018"] or -1) for i in lines)
        return int((tags, ids) in exact), int(any(i in broad for i in ids)), int(-1 in ids)

    raw = [
        (int(r["line"]), int(r["other_line"]))
        for r in rec.rows(rec.LINK_FILE)
        if r["table"] == "S19A"
    ]
    print("sample n exact broad missing")
    for label, src in (
        ("T-3074", raw),
        ("timing", [e.lines for v in data.values() for e in v]),
        ("movement", [e.lines for v in data.values() for e in v if e.side is not None]),
    ):
        print(label, len(src), *np.sum([flags(pair) for pair in src], axis=0))
    models = {}
    for k, t in rec.regular(root):
        blocks = rec.windows(k, t, marks[k], 48)
        x = loadmat(root / "S06" / (rec.full(k) + "prh10.mat"), variable_names=["A"])["A"]
        d = np.diff(x.astype(float), 2, axis=0)
        models[k] = [(d, mv.fit(d, blocks[np.arange(len(blocks)) % 5 != 4]))]
    cases = defaultdict(list)
    for tags, group in data.items():
        for e in group:
            if e.side is None:
                continue
            a, b = (mv.measure(models[k], v, i)[0] for i, (k, v) in enumerate(zip(tags, e.times)))
            hit = mv.votes((a - b) * (1 - 2 * e.side))
            paired, any_id, missing = flags(e.lines)
            if missing:
                raise ValueError("unresolved movement ID")
            for label in (
                "all",
                "shared" if paired else "outside",
                "broad" if any_id else "outside_broad",
            ):
                cases[label].append((tags, e.side, hit))
    print("by pair first and second wins/credits, then", mv.NAMES)
    for label in ("all", "shared", "outside", "broad", "outside_broad"):
        summarize(label, cases[label])


if __name__ == "__main__":
    main(Path(sys.argv[1]))

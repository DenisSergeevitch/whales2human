"""Independent first-time anchors. Preserve contradicting local labels in close matches."""

import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import MS, date, prepare, read, selected, windows
from views import partition


def probe(window, v):
    # Index all onset differences that also have a noninitial click consistent
    # to 20 ms, with no pairing or label criterion.
    candidates = []
    times = [[c.t + z for z in accumulate(c.gaps)] for c in v]
    for i, a in enumerate(window):
        for j, b in enumerate(v):
            if not b.valid:
                continue
            d = b.t - a.t
            if any(
                abs(a.t + t + d - u) <= 20 * MS
                for t in accumulate(a.gaps)
                for u in times[j]
            ):
                candidates.append((d, i, j))
    candidates.sort()
    ds = [t for t, _, _ in candidates]
    result = set()
    for d in set(ds):
        nearby = candidates[
            bisect_left(ds, d - 20 * MS) : bisect_right(ds, d + 20 * MS)
        ]
        if len(nearby) < 2:
            continue
        # Any conflict is an abstention on this anchor.
        if len({i for _, i, _ in nearby}) != len(nearby) or len(
            {j for _, _, j in nearby}
        ) != len(nearby):
            continue
        result.add(tuple(sorted((i, j) for _, i, j in nearby)))
    return sorted(result, key=lambda a: (-len(a), a))


def report(w, rec, v, focal, idx):
    a = [w.calls[i] for i, _ in idx]
    b = [v[j] for _, j in idx]
    ids = [j for _, j in idx]
    ahead = (max(ids) - min(ids) + 1) - len(ids)
    d = [round((y.t - x.t) / MS, 4) for x, y in zip(a, b)]
    strict_gaps = [
        round(max(abs(u - t) for u, t in zip(x.gaps, y.gaps)) / MS, 4)
        if len(x.gaps) == len(y.gaps)
        else None
        for x, y in zip(a, b)
    ]
    print(
        "match",
        w.loc,
        w.order,
        rec,
        "calls",
        len(idx),
        "intervening",
        ahead,
        "partition",
        partition(a, b),
        "reciprocal",
        sum(focal[x.row] + focal[y.row] == 1 for x, y in zip(a, b)),
    )
    print(
        "  locators",
        [x.row for x in a],
        [x.row for x in b],
        "offset ms",
        d,
        "max ICI diff",
        strict_gaps,
    )
    print(
        "  roles",
        [x.who for x in a],
        [x.who for x in b],
        "gap 1 ms",
        [round(x.gaps[0] / MS, 2) for x in a],
        [round(x.gaps[0] / MS, 2) for x in b],
    )


def replace(seq):
    for how in ("as read", "omit block", "swap one pair"):
        z = dict(seq)
        for k, v in list(z.items()):
            if k[0] == "sw119a001_3559":
                if how == "omit block":
                    del z[k]
                elif how == "swap one pair":
                    z[k] = tuple(
                        c._replace(who=3 - c.who) if c.row in (3540, 3541) else c
                        for c in v
                    )
        w = [t for t in windows(z, 4) if len(t.calls) == 8]
        print(
            "sensitivity",
            how,
            "all",
            len(w),
            "changed",
            sum(t.switch for t in w),
            "held",
            sum(t.switch and t.held() for t in w),
            "ordinary held",
            sum(not t.switch and t.held() for t in w),
        )


def main(root):
    raw = read(root, "S19A")
    tags = selected(raw)
    with (Path(root) / "S19A/sw103a.csv").open(encoding="utf-8-sig", newline="") as f:
        focal = {
            i: int(float(x["Focal"])) if x["Focal"] else -2
            for i, x in enumerate(csv.DictReader(f), 2)
        }
    seq, _ = prepare(raw, tags)
    alt = defaultdict(dict)
    for k, v in raw.items():
        if k[:6] not in tags:
            alt[k[:6]][k] = v
    hist = defaultdict(Counter)
    for w in windows(seq, 4):
        if len(w.calls) < 8:
            continue
        for tag, blocks in sorted(alt.items()):
            same = date(tag) == w.day
            pool = [
                (rec, index) for rec, v in blocks.items() for index in probe(w.calls, v)
            ]
            peak = max((len(ix) for _, ix in pool), default=0)
            hist[(same, w.switch)][max(1, peak)] += 1
            if same and w.switch:
                print(
                    "peak",
                    w.loc,
                    tag,
                    "matches",
                    peak if peak else "<=1",
                    "alternatives at peak",
                    sum(len(ix) == peak for _, ix in pool),
                )
            for rec, ix in pool:
                if len(ix) == peak and (peak == 8 or (peak >= 4 and same and w.switch)):
                    report(w, rec, blocks[rec], focal, ix)
    for key, c in hist.items():
        print(
            "same date, change",
            key,
            "maximum within 20 ms, bins <=1 then exact",
            dict(sorted(c.items())),
        )
    replace(seq)


if __name__ == "__main__":
    main(sys.argv[1])

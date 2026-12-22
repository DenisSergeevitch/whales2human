"""#1551. Independent S19A replay with a Decimal reader and scalar distances."""

import argparse
from collections import Counter
from heapq import nsmallest
import json
from math import log
from pathlib import Path
from statistics import median, mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yield_turn_check import D, raw

TRAIN = "sw106 sw114 sw119 sw061 sw078 sw085 sw090".split()


def opening(g):
    return [log(v / D) for v in g[:2]]


def rebuild(groups, gaps):
    singles, pairs = {}, {}
    for rec, group in groups.items():
        starts = Counter(r[0] for r in group)
        rows = sorted(group)
        for t, role, line, ok, total in rows:
            own = gaps[line][:2]
            if not ok or len(own) != 2:
                continue
            remaining = 2 * (total - sum(own))
            singles[line] = (rec[:5], opening(own), remaining)
            # Present only starts up through B3 and first gaps already closed.
            issue = t + sum(own)
            visible = [r[:3] for r in rows if r[0] <= issue]
            if len(visible) < 2 or visible[-1][2] != line:
                continue
            u, source, a = visible[-2]
            if starts[t] != 1 or starts[u] != 1 or source == role or t - u > 3 * D:
                continue
            cue = gaps[a][:2]
            if len(cue) != 2 or u + sum(cue) > issue - D // 20:
                continue
            if not next(r[3] for r in rows if r[2] == a):
                continue
            history = [(s, w, j) for s, w, j in visible[:-2] if s >= u - 15 * D]
            done = [
                (s + gaps[j][0], gaps[j][0])
                for s, w, j in visible[:-2]
                if w == role
                and gaps[j]
                and gaps[j][0] > 0
                and u - 15 * D <= s + gaps[j][0] < u
            ]
            last = max(done, default=(0, D // 5))[1]
            n = sum(w == role for _, w, _ in history)
            ctx = [
                log(0.2 + (t - u) / D),
                log(1 + n),
                log(1 + len(history)),
                log(last / D),
            ]
            pairs[line] = (rec[:5], opening(own) + ctx + opening(cue), remaining)
            yield (
                line,
                dict(
                    rec=rec,
                    line=line,
                    a=a,
                    roles=[source, role],
                    own=[2 * i for i in own],
                    cue=[2 * i for i in cue],
                    target=remaining,
                    issue=2 * issue,
                    activity=[n, len(history)],
                    prior=last * 2,
                    lag=(t - u) * 2,
                ),
            )
    yield None, (singles, pairs)


def scalar(feat, bank, day, full):
    near = [[] for _ in range(3 if full else 1)]
    for line, (date, f, target) in bank.items():
        if date not in TRAIN or day == date:
            continue
        d = (feat[0] - f[0]) ** 2 + (feat[1] - f[1]) ** 2
        near[0].append((round(d, 9), line, target))
        if full:
            d += sum(
                w * (feat[i] - f[i]) ** 2
                for i, w in enumerate((0.1, 0.05, 0.05, 0.1), 2)
            )
            near[1].append((round(d, 9), line, target))
            d += 0.5 * ((feat[6] - f[6]) ** 2 + (feat[7] - f[7]) ** 2)
            near[2].append((round(d, 9), line, target))
    return [median(v for _, _, v in nsmallest(21, g)) for g in near]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    saved = json.loads(args.log.read_text())["S19A"]
    audit = {e["line"]: e for e in saved}
    expected = dict(rebuild(*raw(args.data)))
    singles, pairs = expected.pop(None)
    assert len(saved) == len(audit) and audit.keys() == expected.keys()
    losses = {}
    for line, e in expected.items():
        day, feat, target = pairs[line]
        pred = scalar(feat, singles, day, False) + scalar(feat, pairs, day, True)
        assert dict(e, pred=pred) == audit[line], (line, e, pred, audit[line])
        if day not in TRAIN:
            losses.setdefault(day, []).append([abs(p - target) / 20000 for p in pred])
    print(
        "verified",
        len(saved),
        sum(map(len, losses.values())),
        "later MAE",
        *[
            round(mean(mean(row[i] for row in g) for g in losses.values()), 3)
            for i in range(4)
        ],
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()

"""T02 late-click-load-plan.md. Python 3.10+, no third-party dependencies."""
import csv
import hashlib
import json
import statistics
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
from typing import NamedTuple

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = dict(zip("sw106b sw114b sw061b sw078a sw085a sw097a sw100b sw115b sw133a sw134a".split(),
                 "2014-04-16 2014-04-24 2015-03-02 2015-03-19 2015-03-26 "
                 "2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split()))


class Event(NamedTuple):
    start: D
    line: int
    focal: bool
    end: D
    row: dict


class Trial(NamedTuple):
    tag: str
    rec: str
    line: int
    target: int
    y: int
    dense: int
    keys: tuple
    guard: bool


def prefix(row):
    clicks = [D(0)]
    n = int(row["nClicks"])
    for i in range(1, min(41, n)):
        gap = D(row[f"ICI{i}"])
        if gap <= 0:
            return None
        click = clicks[-1] + gap
        if click > D(".8"):
            break
        clicks.append(click)
    else:
        if n > 41 and clicks[-1] < D(".8"):
            return None
    return clicks


def opportunities(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected frozen S19A CSV")
    groups = defaultdict(list)
    audit = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"]
            if tag not in DATES:
                audit["other_tag"].append(line)
                continue
            focal = row["Focal"] == "1.0"
            assert focal == (row["Whale"] == "1")
            assert not focal or row["Name"] not in ("", "UNID")
            start = D(row["TsTo"])
            groups[tag, row["REC"]].append(Event(
                start, line, focal, start + D(row["Duration"]), row))
    trials = []
    for (tag, rec), events in sorted(groups.items()):
        seq = sorted(events)
        for i, a in enumerate(seq):
            t = a.start
            decision = t + D(".8")
            if a.focal:
                audit["focal"].append(a.line)
                continue
            clicks = prefix(a.row)
            if clicks is None:
                audit["bad_prefix"].append(a.line)
                continue
            if ((i and seq[i-1].start == t) or
                    (i+1 < len(seq) and seq[i+1].start <= decision)):
                audit["other_start"].append(a.line)
                continue
            history = [b for b in seq[:i] if b.focal and b.start >= t-30]
            if not history or any(b.end > decision for b in history):
                audit["no_ready_history"].append(a.line)
                continue
            dense = int(sum(c > D(".5") for c in clicks) >= 2)
            if i+1 == len(seq) or seq[i+1].start > decision+6:
                audit[f"missing_{dense}"].append(a.line)
                continue
            target = seq[i+1]
            if i+2 < len(seq) and seq[i+2].start == target.start:
                audit[f"tie_{dense}"].append(a.line)
                continue
            last = history[-1]
            cycle = 2 if len(history) == 1 else int(last.start-history[-2].start >= 4)
            traffic = sum(not b.focal and b.start >= t-6 for b in seq[:i])
            keys = (bisect_right([2, 4, 8], t-last.start), cycle, last.end > t,
                    min(2, traffic), (min(5, len(clicks)), clicks[-1] > D(".7")))
            guard = last.end <= t and target.start > t+D("1.1")
            trials.append(Trial(tag, rec, a.line, target.line, int(target.focal),
                                dense, keys, guard))
    return trials, {k: sorted(v) for k, v in audit.items()}


def forecasts(train, test, dense):
    counts, hits, loads = Counter(), Counter(), Counter()
    joint = 0
    for r in train:
        for level in range(6):
            key = r.keys[:level]
            counts[key] += 1
            hits[key] += r.y
        loads[r.keys] += dense[r.line]
        joint += r.y * dense[r.line]
    # For a binary feature, sum of squares before centering equals its sum.
    xy, xx = joint, sum(loads.values())
    for key, n in loads.items():
        xy -= n * hits[key] / counts[key]
        xx -= n * n / counts[key]
    slope = xy / (xx + 20)
    predictions = []
    for r in test:
        p = hits[()] / counts[()]
        scores = []
        for level in range(1, 6):
            key = r.keys[:level]
            p = (hits[key] + 12*p) / (counts[key] + 12)
            if level in (2, 4, 5):
                scores.append(p)
        if counts[r.keys]:
            p += slope * (dense[r.line] - loads[r.keys]/counts[r.keys])
        scores.append(min(1, max(0, p)))
        predictions.append(scores)
    return slope, predictions


def evaluate(rows, dense, record=False):
    days, detail = {}, {}
    for tag, date in DATES.items():
        test = [r for r in rows if r.tag == tag]
        if not test:
            continue
        slope, pred = forecasts([r for r in rows if r.tag != tag], test, dense)
        loss = [statistics.mean((p-r.y)**2 for p, r in zip(col, test))
                for col in zip(*pred)]
        days[date] = [len(test), sum(r.y for r in test), sum(dense[r.line] for r in test),
                      slope, *loss, loss[2]-loss[3]]
        if record:
            for r, pp in zip(test, pred):
                detail[str(r.line)] = [r.target, r.y, r.dense, r.guard, *pp]
    means = [statistics.mean(col) for col in list(zip(*days.values()))[4:]]
    return days, means, detail


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return list(map(rounded, obj))
    return round(obj, 9) if isinstance(obj, float) else obj


def run(path):
    rows, audit = opportunities(path)
    dense = {r.line: r.dense for r in rows}
    days, means, detail = evaluate(rows, dense, True)
    guard, guard_means, _ = evaluate([r for r in rows if r.guard], dense)
    drop = {date: evaluate([r for r in rows if r.tag != tag], dense)[1]
            for tag, date in DATES.items()}
    null = []
    for k in range(1, 200):
        shifted = {}
        for (tag, rec), block in groupby(rows, lambda r: (r.tag, r.rec)):
            seq = list(block)
            digest = hashlib.sha256(f"{k}|{tag}|{rec}".encode()).hexdigest()
            shift = int(digest, 16) % len(seq)
            for i, r in enumerate(seq):
                shifted[r.line] = seq[i-shift].dense
        null.append(evaluate(rows, shifted)[1][-1])
    sd = statistics.stdev(d[-1] for d in days.values())
    margin = 1.833113 * sd / len(days)**0.5
    tail = (1 + sum(g >= means[-1] for g in null)) / 200
    return rounded(dict(audit=audit, trials=detail, days=days, means=means,
                        guard=guard, guard_means=guard_means, drop=drop, null=null,
                        tail=tail, limits=[sd, means[-1]-margin, means[-1]+margin]))


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True))

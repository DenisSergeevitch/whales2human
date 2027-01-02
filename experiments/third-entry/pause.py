"""T-3047 pause replay. Python 3.9+, standard library. See pause-plan.md."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from boundaries import call, classify, clicks, score, select, supported, table


def load(path):
    rows = table(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    data = table(Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv",
                 "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    bounds = {}
    for v in data.values():
        tag = v["tag"]
        day = datetime.strptime(tag[2:4] + tag[5:8], "%y%j").date().isoformat()
        bounds["sw" + tag[-4:]] = D(v["on_whale_s"]), D(v["off_whale_s"]), day
    return rows, bounds


def candidates(rows, bounds):
    # Keep unknown outcomes until after spacing. Verify the original paired sample.
    fixed = {x[3].line for x in supported(select(rows, bounds))}
    groups, ids, counts = defaultdict(list), defaultdict(set), Counter()
    for i, r in rows.items():
        c = call(i, r)
        tag = r["Tag"]
        groups[tag, c.rec, r["Bout"]].append(c)
        counts[tag, c.start] += 1
        if c.wearer == "1" and r["IDN"] not in ("", "0", "9999"):
            ids[tag].add(r["IDN"])
    pool = []
    for key, seq in groups.items():
        seq.sort(key=lambda c: (c.start, c.line))
        tag = key[0]
        if tag not in bounds or len(ids[tag]) != 1:
            continue
        on, off, day = bounds[tag]
        for j, c in enumerate(seq):
            if c.wearer != "0" or counts[tag, c.start] != 1 or not on + 7 <= c.start < off - 4:
                continue
            arm = classify(seq[:j], c)
            if arm:
                pool.append((key, c, day, arm))
    paired = {k for k, c, _, _ in pool if c.line in fixed}
    first_set = [r for r in pool if r[1].line in fixed]
    repeats = [r for r in pool if r[0] not in paired and r[3] == "repeat"]
    assert len(first_set) == len(fixed) == 69 and len(paired) == 7
    return groups, first_set, repeats


def times(seq, rows):
    points = set()
    for c in seq:
        if c.wearer == "?":
            return None
        if c.wearer == "1":
            r = rows[c.line]
            if any(not r.get(f"ICI{i}") or D(r[f"ICI{i}"]) <= 0 for i in range(1, c.size)):
                return None
            points.update(clicks(r))
    return sorted(points)


def examples(key, points, limit, age):
    # The limit is a censoring boundary, never counted as a click.
    for u, v in zip(points, points[1:] + [limit]):
        x = u + age
        if x < v and x + 4 < limit:
            yield x, key, u, D(v <= x + 4), min(v - x, D(4))


def predict(refs):
    return tuple(mean(col) for col in zip(*(r[-2:] for r in refs[:5]))) if refs else None


def evaluate(groups, rows, sample):
    archive = {}
    for key, seq in groups.items():
        points = times(seq, rows)
        if points:
            archive[key] = (points, seq[-1].start)
    output, excluded = [], Counter()
    last = {}
    for key, cue, day, arm in sorted(sample, key=lambda r: (r[1].start, r[1].line)):
        seq, t, tag = groups[key], cue.start, key[0]
        spaced = tag not in last or t - last[tag] >= 11
        if spaced:
            last[tag] = t
        if score(seq, cue, 4) is None:
            excluded["unknown onset outcome"] += 1
            continue
        observed = times([c for c in seq if c.start <= t + 4], rows)
        if observed is None or t in observed:
            excluded["incomplete, unknown or tied"] += 1
            continue
        past = [u for u in times([c for c in seq if c.start < t], rows) if u < t]
        if not past:
            excluded["no previous click"] += 1
            continue
        ages = (t - past[-1], D(0))
        current = [list(examples(key, past, t, a))[::-1] for a in ages]
        start = seq[0].start
        sources = [(k, p, end) for k, (p, end) in archive.items()
                   if k[0] == tag and max(p[-1], end) < start]
        prior = [sorted((r for k, p, end in sources for r in examples(k, p, end, a)),
                        reverse=True) for a in ages]
        older = [[r for r in refs[5:] if r[0] + 4 <= refs[4][0]] for refs in current]
        forecasts = [predict(refs) for refs in current + prior]
        if all(len(refs) >= 5 for refs in older):
            forecasts.extend(map(predict, older))
        wait = min((u - t for u in observed if u > t), default=D("Infinity"))
        truth = D(wait <= 4), min(wait, D(4))
        used = {(r[1], r[2]) for r in prior[0][:5]}
        output.append((day, key, arm, spaced, truth, forecasts, used, cue.line))
    print("Candidates", len(sample), "excluded", sorted(excluded.items()))
    return output


def losses(row, j):
    y, w = row[4]
    p, v = row[5][j]
    return abs(v - w), (p - y)**2


def average(rows):
    return tuple(map(mean, zip(*rows)))


def fmt(values):
    return " ".join(f"{x:.6f}" for x in values)


def report(label, sample, models=2):
    by_day = defaultdict(list)
    for row in sample:
        by_day[row[0]].append([x for j in range(models) for x in losses(row, j)])
    daily = [average(by_day[d]) for d in sorted(by_day)]
    print(label, "cues, blocks, dates, tags", len(sample), len({r[1] for r in sample}),
          len(by_day), len({r[1][0] for r in sample}))
    print(" date mean", fmt(average(daily)))
    print(" pool     ", fmt(average(v for rows in by_day.values() for v in rows)))
    if label == "matched":
        for d, values in zip(sorted(by_day), daily):
            print(" ", d, len(by_day[d]), fmt(values))
    for j in range(0, 2 * models, 4):
        drop = [average(daily[:i] + daily[i+1:]) for i in range(len(daily))]
        delta = [v[j] - v[j+2] for v in drop]
        print(" omit one date, pause minus zero wait error range", fmt([min(delta), max(delta)]))


def paired(sample):
    blocks = defaultdict(lambda: defaultdict(list))
    for day, key, arm, _, truth, preds, _, _ in sample:
        if all(preds):
            blocks[key][arm].append((truth[0], preds[0][0], preds[2][0]))
    pairs = [(b["first"], b["repeat"]) for b in blocks.values() if b["first"] and b["repeat"]]
    print("Matched first and repeat", sum(len(a) for a, b in pairs), sum(len(b) for a, b in pairs))
    weights = [D(len(a)*len(b)) / (len(a)+len(b)) for a, b in pairs]
    gaps = [[x-y for x, y in zip(average(a), average(b))] for a, b in pairs]
    print("First minus repeat in points, observed, current pause, prior pause",
          fmt(100 * sum(w*x for w, x in zip(weights, col)) / sum(weights) for col in zip(*gaps)))


def main(path):
    rows, bounds = load(path)
    groups, original, other = candidates(rows, bounds)
    paired(evaluate(groups, rows, original))
    eligible = evaluate(groups, rows, other)
    repeat = [r for r in eligible if all(r[5][:2])]
    both = [r for r in repeat if all(r[5])]
    days = {r[0] for r in both}
    print("Abstentions on current history", len(eligible) - len(repeat))
    print("MAE seconds, Brier for current pause, current zero, then earlier pause, earlier zero")
    report("current", repeat)
    report("same dates", [r for r in repeat if r[0] in days])
    report("matched", both, 4)
    report("spaced", [r for r in both if r[3]], 4)
    uses = Counter(x for r in both for x in r[6])
    print("Earlier pause source clicks, uses, cues sharing a click",
          len(uses), sum(uses.values()), sum(any(uses[x] > 1 for x in r[6]) for r in both))
    print("Last two models use older examples within the current block")
    report("separated windows", [r for r in both if len(r[5]) == 6], 6)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

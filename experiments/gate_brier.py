"""T-934. Fixed Brier forecasts on S01 development rows. Row IDs include the CSV header."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import mean
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import early_entry as entry
import regional_rhythm as region
import paired_opening as opening
import split_switch as split


def opening_pairs(root):
    with redirect_stdout(StringIO()):
        return opening.select(opening.recordings(root, False, s01_only=True), False)


def openings(pairs, swaps=()):
    # paired_opening.evaluate prints rounded predictions and returns none.
    # Use its two designs and solver before rotations and transfer.
    history = np.array([p.continuous for p in pairs])
    flags = np.array([p.indicators for p in pairs])
    cue = np.array([p.a.gap <= opening.FAST for p in pairs])
    y = np.array([p.b.gap <= opening.FAST for p in pairs], float)
    swap(y, [p.b.row for p in pairs], [p.rec for p in pairs], swaps)
    days = np.array([p.day for p in pairs])
    for tag in sorted(set(days)):
        test = days == tag
        raw = history[~test]
        scale = raw.std(0)
        z = (history - raw.mean(0)) / np.where(scale > 0, scale, 1)
        x = np.column_stack((np.ones(len(y)), z, flags))
        b, _ = opening.fit(x, y, ~test, test)
        a, _ = opening.fit(np.column_stack((x, cue)), y, ~test, test)
        for i, p, q in zip(np.flatnonzero(test), b, a, strict=True):
            row = pairs[i]
            yield split.DATES["sw"+row.day], row.rec, str(row.b.row), int(y[i]), float(p), float(q)


def entries(calls):
    # S01 branch of early_entry.read, using the same 13 development tags
    # as split_switch. Cross-tag duplicates are screened before tag choice.
    groups, data, flagged = defaultdict(list), defaultdict(dict), set()
    for c in calls:
        gaps = list(map(entry.ns, c.gaps))
        while gaps and not gaps[-1]:
            gaps.pop()
        if c.role == "1" and len(gaps) >= 3:
            groups[c.day, len(gaps)].append((c, gaps))
        if c.tag[2:] in entry.DAYS:
            times = list(accumulate(gaps, initial=entry.ns(c.start)))
            data[c.day, c.rec][c.row] = c.role == "1", times
    for group in groups.values():
        for (c, g), (d, h) in combinations(group, 2):
            if c.tag != d.tag and all(abs(u-v) <= 2*entry.MS for u, v in zip(g, h)):
                flagged.update((c.row, d.row))
    rows = [r for (day, rec), series in sorted(data.items())
            for r in entry.select(day, rec, series, flagged, Counter())]
    # Only the first two designs in early_entry.score use the primary contrast.
    x = np.array([r.x for r in rows], float)
    y = np.array([r.y for r in rows], int)
    days = np.array([r.day for r in rows])
    for day in sorted(set(days)):
        test = days == day
        b, a = (entry.expit(entry.fit(x[:, :n], y, ~test)[0]) for n in (7, 8))
        for i in np.flatnonzero(test):
            row = rows[i]
            yield row.day, row.rec, str(row.target), int(y[i]), float(b[i]), float(a[i])


def splits(root, broad):
    calls = split.read_calls(root/"S01/sperm-whale-dialogues.csv")
    flags = split.ambiguity(calls)
    tags = {t[0] for t in split.TAGS.values()}
    return split.select(calls, flags, tags, broaden=broad)[0]


def split_rows(cases):
    b, a, _ = split.forecasts(cases)
    return [(c.target.day, c.target.rec, str(c.target.row), int(c.target.split), float(p), float(q))
            for c, p, q in zip(cases, b, a, strict=True)]


def panels(root):
    yield "16", .01, split_rows(splits(root, False))
    yield "16-broad", .01, split_rows(splits(root, True))
    yield "62", .005, list(openings(opening_pairs(root)))
    yield "108", .001, list(entries(split.read_calls(root/"S01/sperm-whale-dialogues.csv")))


def refits(root):
    """Remove each represented date from both training and testing, then refit."""
    cases = splits(root, True)
    for day in sorted({c.target.day for c in cases}):
        yield "16-broad", day, split_rows([c for c in cases if c.target.day != day])
    pairs = opening_pairs(root)
    for tag in sorted({p.day for p in pairs}):
        yield "62", split.DATES["sw"+tag], list(openings([p for p in pairs if p.day != tag]))


def risk_and_mark(root):
    import timing_risk as risk
    import next_click_mark as mark

    # #156: one forecast per B row. The miss target depends on the fitted median.
    cases = risk.parent["opportunities"](risk.parent["read"](root / mark.S01))
    rows = []
    for q in cases:
        result = risk.estimate(q, cases)
        if result is not None:
            flag, y, base, risks = result
            rows.append((q.day, q.b.rec, str(q.b.row), y, float(base), float(risks[flag])))
    yield "156-risk", .005, rows

    # #242: use the original checksum and reader, skipping only the transfer files.
    with patch.object(mark, "PINS", {mark.S01: mark.PINS[mark.S01]}):
        dev = list(mark.collect(list(mark.inputs(root))))
    predictions = list(mark.folds(dev))
    for rule in ("phase", "pace"):
        yield "242-" + rule, .005, [
            (p.f.date, p.f.b.rec, str(p.f.b.line), p.f.y, p.base, p.probability(rule))
            for p in predictions]


def regional_cases(root):
    # Primary contrast uses no motion. Omit the auxiliary sensor vector only.
    extra = "S19A/" + region.EXTRA
    with patch.dict(region.HASH, {extra: region.HASH[region.EXTRA]}), \
            patch.object(region, "EXTRA", extra), patch.object(region, "sensors", return_value=()), \
            redirect_stdout(StringIO()):
        return list(region.opportunities(root, False))


def regional(cases, labels=None):
    x = np.array([c.x for c in cases])
    y = np.array([region.flag(c.target.g) for c in cases], int) if labels is None else labels
    days = np.array([c.day for c in cases])
    for day in sorted(set(days)):
        test = days == day
        b = region.predict(x, y, ~test)[0]
        for i in np.flatnonzero(test):
            c = cases[i]
            a = 2*b[i]/(1+b[i]) if region.flag(c.cue.g) else b[i]
            yield c.day, c.rec, str(c.target.row), y[i], b[i], a


def check_region(cases):
    # Post hoc after the REC ceiling. Refit on every allocation, X fixed.
    observed = list(regional(cases))
    assert [str(c.target.row) for c in cases] == [r[2] for r in observed]
    for day in sorted({c.day for c in cases}):
        summarize("refit 204 "+day, list(regional([c for c in cases if c.day != day])))
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.rec].append(i)
    options = [list(combinations(ix, sum(observed[i][3] for i in ix))) for ix in groups.values()]
    scores = []
    for ones in product(*options):
        y = np.zeros(len(cases), int)
        for indices in ones:
            y[list(indices)] = 1
        fixed, refitted = defaultdict(list), defaultdict(list)
        for r, s in zip(observed, regional(cases, y), strict=True):
            assert r[:3] == s[:3]
            fixed[s[0]].append(gain(s[3], r[4], r[5]))
            refitted[s[0]].append(gain(*s[3:]))
        scores.append([mean(map(mean, g.values())) for g in (fixed, refitted)])
    assert len(scores) == 864
    dates = defaultdict(list)
    for r in observed:
        dates[r[0]].append(r)
    sorted_cap = mean(daily(block)[3] for block in dates.values())
    assert abs(sorted_cap - max(x[0] for x in scores)) < 1e-10
    print("204 allocations, maxima and passes (fixed, refit)", len(scores),
          *map(float, np.max(scores, axis=0)), (np.array(scores) >= .002).sum(axis=0))


def swap(y, ids, rec, moves):
    for u, v in moves:
        i, j = ids.index(u), ids.index(v)
        assert rec[i] == rec[j] and y[i] == 1 and y[j] == 0
        y[i], y[j] = 0, 1


def artificial(root):
    # Post hoc witnesses only. Alter labels at fixed design, refit both models.
    cases = splits(root, True)
    y = [c.target.split for c in cases]
    swap(y, [c.target.row for c in cases], [c.target.rec for c in cases],
         [(526, 842), (939, 761), (1188, 997)])
    toy = [SimpleNamespace(features=c.features, cue=c.cue,
                           target=SimpleNamespace(split=m, day=c.target.day,
                                                  rec=c.target.rec, row=c.target.row))
           for c, m in zip(cases, y, strict=True)]
    yield "16-broad", split_rows(toy)
    moves = [(1913, 1924), (1776, 1785), (1677, 1682), (1778, 1851),
             (1780, 1842), (1989, 1997), (3133, 3155)]
    yield "62", list(openings(opening_pairs(root), moves))


def gain(y, b, a):
    return (b-y)**2 - (a-y)**2


def quota(rows):
    # Sum over an equal-weight block with its positive count fixed.
    k = sum(int(r[3]) for r in rows)
    ranked = sorted(rows, key=lambda r: r[4]-r[5])
    return sum(gain(int(i < k), b, a) for i, (*_, b, a) in enumerate(ranked))


def daily(rows):
    rec = defaultdict(list)
    for r in rows:
        rec[r[1]].append(r)
    obs = sum(gain(y, b, a) for *_, y, b, a in rows)
    free = sum(max(gain(0, b, a), gain(1, b, a)) for *_, b, a in rows)
    day, excerpt = quota(rows), sum(map(quota, rec.values()))
    assert min(free-day, day-excerpt, excerpt-obs) >= -1e-10
    return np.array([obs, free, day, excerpt], float)/len(rows)


def summarize(name, rows, verbose=False):
    assert len({r[2] for r in rows}) == len(rows)
    days = defaultdict(list)
    for d, rec, target, y, b, a in rows:
        assert y in (0, 1) and 0 <= b <= 1 and 0 <= a <= 1
        days[d].append((d, rec, target, y, b, a))
    scores = {d: daily(block) for d, block in sorted(days.items())}
    avg = np.mean(list(scores.values()), axis=0)
    print(name, len(rows), len(days), len({r[1] for r in rows}),
          sum(r[3] for r in rows), sum(r[4] != r[5] for r in rows),
          *(f"{x:.9f}" for x in avg))
    if verbose:
        for d, score in scores.items():
            omit = (avg*len(scores)-score)/(len(scores)-1)
            print(" ", d, len(days[d]), sum(r[3] for r in days[d]),
                  *(f"{x:.9f}" for x in score), "omit-fixed", *(f"{x:.9f}" for x in omit))
        for pick in (min, max):
            d, rec, row, y, b, a = pick(rows, key=lambda r: gain(*r[3:]))
            print("example", d, rec, row, y, float(b), float(a))
    return avg


if __name__ == "__main__":
    root = Path(sys.argv[1])
    cases = regional_cases(root)
    print("panel gate N dates recordings positives changed observed free date REC")
    initial = list(panels(root))
    for name, gate, rows in [*initial, *risk_and_mark(root), ("204", .002, list(regional(cases)))]:
        summarize(f"{name} {gate}", rows, True)
    for name, omitted, rows in refits(root):
        summarize(f"refit {name} {omitted}", rows)
    real = {name: {r[2]: r for r in rows} for name, _, rows in initial}
    for name, rows in artificial(root):
        kept = [(*r[:4], *real[name][r[2]][4:]) for r in rows]
        summarize(f"artificial-fixed {name}", kept)
        summarize(f"artificial-refit {name}", rows)
    check_region(cases)

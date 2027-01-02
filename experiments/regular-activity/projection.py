"""Projection onto 2017 only, with an independent moving-pointer count."""
from collections import Counter
import random
from statistics import median

from detector import hits


def openings(keys, limits):
    # Rebuild distinct covered intervals here independently of merge_spans.
    result = []
    end = None
    for start, stop in sorted(keys):
        if end is None:
            end = stop
            continue
        if 20000 <= start-end <= 120000 and limits[0] <= start <= limits[1]:
            result.append(start)
        end = max(end, stop)
    return result


def matches(events, targets):
    pos = count = 0
    for t in events:
        while pos < len(targets) and targets[pos] < t-2000:
            pos += 1
        count += int(pos < len(targets) and abs(t-targets[pos]) <= 2000)
    return count


def projection(inputs, raw, calls):
    out = {}
    print('2017 tag distinct keys, unknown, repeated, removed, removed preserving repeats')
    for k in sorted(inputs):
        keys = Counter((s, e) for tag, s, e in raw if tag == k)
        decisions = {(a, b): ok for (tag, a, b), ok in calls.items() if tag == k}
        known = keys.keys() & decisions.keys()
        cut = {x for x in known if not decisions[x]}
        simple = {x for x in cut if keys[x] == 1}
        direct = {x for x in decisions if decisions[x]}
        print(k, len(keys), len(keys)-len(known), sum(n > 1 for n in keys.values()),
              len(cut), len(simple))
        out[k] = (sorted(keys), keys.keys()-cut, keys.keys()-simple, direct)

    def evaluate(panel):
        row = Counter()
        for k, seq in panel.items():
            support, learned, fixed, short = inputs[k]
            marks = openings(seq, support)
            row.update(rc=len(marks), lt=matches(learned, marks), rt=matches(fixed, marks),
                       recovered=matches(short, marks), learned=len(learned), rigid=len(fixed))
            for events in (learned, fixed, short):
                assert hits(events, marks) == matches(events, marks)
        return row

    print('2017 method RC, learned hit/recall/precision, rigid hit/recall/precision, recovered')
    for i, method in enumerate(('original', 'project', 'keep_repeats', 'direct')):
        stats = evaluate({k: seq[i] for k, seq in out.items()})
        def rates(m, n):
            return stats[m], f"{stats[m]/stats['rc']:.5f}", f"{stats[m]/stats[n]:.5f}"
        print(method, stats['rc'], *rates('lt', 'learned'), *rates('rt', 'rigid'),
              stats['recovered'])
        if i == 0:
            assert (stats['rc'], stats['lt'], stats['rt'], stats['recovered']) == (700, 462, 438, 0)
    rng = random.Random(5733)
    scores = []
    for _ in range(200):
        panel = {}
        for k, (keys, kept, _, _) in out.items():
            panel[k] = set(keys)-set(rng.sample(keys, len(keys)-len(kept)))
        scores.append(evaluate(panel))
    counts = [s['recovered'] for s in scores]
    print('2017 size control, median and maximum recovered, max learned hits',
          median(counts), max(counts), max(s['lt'] for s in scores))

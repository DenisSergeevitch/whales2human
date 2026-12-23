"""Second implementation of the counting stage: eligible and clean W01 openings per date, after
the separator shared with the main scripts.

usage: python3 -I check.py D O groups.txt      (compares with O/by_date.csv)
       python3 -I check.py --self-test

It takes only the separator's output from sep.py (detections, source labels, event times) and
rewrites everything after it from the rule text, without calling run_group.py, aggregate.py or
sep.trains_first9 / sep.opening:

- a train is the clicks of one source label, ordered by event time, broken wherever that source
  is silent for at least 0.6 s;
- the opening (discoveries/closing.md, "Try it by hand"): the first eight gaps are each at
  least 15 ms and the first two at most 230 ms; the pace is the median of the first six gaps,
  or of the six after the larger of the first two gaps if that gap is at least 100 ms (a tie
  picks the first); the opening is eligible when the pace is 30 to 60 ms;
- clean: no detection carrying another source label lies within 5 ms of the span of clicks
  one to nine;
- mono: the reference channel's detections as one source, broken at 0.6 s.

Clicks after the ninth of a train are only used to find where the train breaks. Nothing is
stored or printed per train. The check repeats the calculation, not the separator: detection,
delays and source labels come from sep.py as in the main run (check_mono.py recounts the front
end without the package; the separation itself is checked only by the injection control).
"""
import csv
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sep  # noqa: E402  (separator only)

# the tolerances of experiments/closing.py: 15 ms - 1e-8, 230 ms + 1e-7, 100 ms - 1e-10, exact 30 / 60 ms
LO, HI2, LONG = .015 - 1e-8, .230 + 1e-7, .100 - 1e-10


def pace_of(gaps):
    """W01 opening on the first eight gaps (seconds); returns the pace or None."""
    if len(gaps) < 8:
        return None
    g = list(gaps[:8])
    if any(x < LO for x in g) or g[0] > HI2 or g[1] > HI2:
        return None
    big = 0 if g[0] >= g[1] else 1
    six = g[big + 1:big + 7] if g[big] >= LONG else g[:6]
    six = sorted(six)
    p = (six[2] + six[3]) / 2
    return p if 0.030 <= p <= 0.060 else None


def first_nines(t, lab, sil=0.6):
    """Yield (label, first <= 9 event times) for every train."""
    order = np.lexsort((t, lab))
    cur_l, cur, last = None, [], None
    for i in order:
        l, x = lab[i], t[i]
        if l != cur_l or x - last >= sil:
            if cur_l is not None:
                yield cur_l, cur
            cur_l, cur = l, [x]
        elif len(cur) < 9:
            cur.append(x)
        last = x
    if cur_l is not None:
        yield cur_l, cur


def count(t, lab, all_t, all_lab):
    elig = clean = 0
    for l, f in first_nines(t, lab):
        if len(f) < 9 or pace_of(np.diff(f)) is None:
            continue
        elig += 1
        lo, hi = f[0] - 0.005, f[8] + 0.005
        other = (all_t >= lo) & (all_t <= hi) & (all_lab >= 0) & (all_lab != l)
        clean += int(not other.any())
    return elig, clean


def group(D, files):
    X, fs = sep.load([os.path.join(D, f + '.flac') for f in files])
    R = sep.separate4([sep.band(x) for x in X])
    lab = np.asarray(R['lab']); et = np.asarray(R['et'], float); times = np.asarray(R['times'], float)
    keep = lab >= 0
    e, c = count(et[keep], lab[keep], et, lab)
    zero = np.zeros(len(times), int)
    m, _ = count(times, zero, times, zero - 1)
    return e, c, m, len(X[0]) / fs / 60


def self_test():
    ok = pace_of([.042, .044, .041, .046, .045, .050, .067, .110]) is not None   # closing.md example
    ok &= pace_of([.042, .044, .041, .046, .045, .050, .067]) is None
    ok &= pace_of([.014, .044, .041, .046, .045, .050, .067, .110]) is None
    ok &= pace_of([.240, .044, .041, .046, .045, .050, .067, .110]) is None
    ok &= abs(pace_of([.12, .04, .05, .05, .05, .05, .05, .05]) - .05) < 1e-12   # six after the long first gap
    rng = random.Random(7); agree = 0
    for _ in range(20000):
        g = [rng.choice([rng.uniform(.01, .07), rng.uniform(.09, .25)]) for _ in range(8)]
        a, b = pace_of(g), sep.opening(g)
        agree += (a is None) == (b is None) and (a is None or abs(a - b) < 1e-12)
    # boundary cases on the 40 kHz sample grid: gaps as differences of click times k / 40000
    edge = 0
    cases = [[1200] * 8, [2400] * 8, [1199] * 8, [2401] * 8, [600] + [1600] * 7, [599] + [1600] * 7,
             [9200] + [1600] * 7, [9201] + [1600] * 7, [4000] + [1600] * 7, [3999] + [1600] * 7,
             [1600, 4000] + [1600] * 6, [1600, 9200] + [1200] * 6, [4000, 4000] + [2400] * 6]
    for n in cases:
        t = np.cumsum([0] + n) / 40000.0; g = list(np.diff(t))
        a, b = pace_of(g), sep.opening(g)
        edge += (a is None) == (b is None) and (a is None or abs(a - b) < 1e-12)
    print('self-test rule cases', 'ok' if ok else 'FAIL', '| agreement with sep.opening on 20000 random openings:', agree,
          '| on', len(cases), 'sample-grid boundary cases:', edge)
    return ok and agree == 20000 and edge == len(cases)


def main(argv):
    if argv[1:] == ['--self-test']:
        return 0 if self_test() else 1
    D, O, gfile = argv[1:4]
    per = {}
    for line in open(gfile):
        p = line.split()
        if not p:
            continue
        e, c, m, mins = group(D, p[4:8])
        d = per.setdefault(p[1], [0, 0, 0, 0.0])
        d[0] += e; d[1] += c; d[2] += m; d[3] += mins
        print('group', p[0], 'done', flush=True)
    ref = {r['date']: r for r in csv.DictReader(open(os.path.join(O, 'by_date.csv')))}
    bad = 0
    print('date eligible clean mono minutes | main: eligible clean mono')
    for date in sorted(per, key=lambda s: (s[-4:], s)):
        e, c, m, mins = per[date]; r = ref[date]
        same = (e, c, m) == (int(r['elig']), int(r['elig_clean']), int(r['mono_elig']))
        bad += not same
        print(date, e, c, m, round(mins, 2), '|', r['elig'], r['elig_clean'], r['mono_elig'], 'agree' if same else 'DIFFER')
    sc = [d for d in per if ref[d]['role'].startswith('score')]
    print('scoring dates: eligible', sum(per[d][0] for d in sc), 'clean', sum(per[d][1] for d in sc),
          'minutes', round(sum(per[d][3] for d in sc), 1))
    print('agreement with the main scripts:', len(per) - bad, 'of', len(per), 'dates')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))

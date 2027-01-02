"""Post hoc denominator, duplicate credits and timestamp boundary diagnostics."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stress import D, HASH, cohort, flags, options, read, sequence


def describe(R, B):
    blocks = list(cohort(R, B))
    originals = {i: sequence(r) for i, r in R.items() if r['Focal'] == '1.0'}
    kept = {i: p for s, _ in blocks for i, p in s.items()}
    for name, rows in [('all', originals), ('eligible blocks', kept)]:
        gaps = [max(options(p).values()) for p in rows.values() if options(p)]
        print(name, 'wearer, splittable, rules including none, cuts at 0.2349500',
              len(rows), len(gaps), len(set(gaps))+1, sum(g >= D('0.2349500') for g in gaps))
    counts = Counter()
    xuses, yuses = Counter(), Counter()
    for s, cues in blocks:
        for i, t in cues.items():
            xx = [j for j, p in s.items() if p[0] < t < p[-1]]
            yy = [j for j, p in s.items() if t < p[0] <= t+4]
            xuses.update(xx)
            yuses.update(yy)
            counts[len(xx), len(yy)] += 1
            if yy and min(s[j][0] for j in yy) == t+4:
                print('exact right endpoint', i, yy)
            for j, cut in [(860, 5), (1882, 5), (3209, 3)]:
                if j not in s:
                    continue
                p = s[j]
                new = [(v[0], v[-1]) for k, v in s.items() if k != j]
                new.extend([(p[0], p[cut-1]), (p[cut], p[-1])])
                a, b = (int(bool(xx)), int(bool(yy))), flags(new, t)
                if a != b:
                    print('cut, cue, change, next new start minus cue, old Y lines',
                          j, i, a, b, p[cut]-t, yy)
    print('outside starts in R, in sample', sum(r['Focal'] == '0.0' for r in R.values()),
          sum(counts.values()))
    print('number of X and Y providers per cue', sorted(counts.items()))
    for name, c in [('X', xuses), ('Y', yuses)]:
        print(name, 'distinct providers, repeated, maximum uses', len(c),
              sum(v > 1 for v in c.values()), max(c.values()))


if __name__ == '__main__':
    describe(read(Path(sys.argv[1]), HASH[0]), read(Path(sys.argv[2]), HASH[2]))

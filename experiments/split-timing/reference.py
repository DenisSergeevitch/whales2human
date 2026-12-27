"""Fixed-support label checks and sharp AUC ranges over binary completions."""
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchor import paired, sample, exposed, label
from phase import counts, rank
from score import auc, fmt


def remote(t):
    return replace(t, offsets={k: v for k, v in t.offsets.items() if k[0] != t.site})


def cases(root):
    for a, b in paired(sample(root)):
        if abs(a.voice-b.voice) >= 100 or a.clicks is None or b.clicks is None:
            continue
        if not exposed(a.clicks, b.clicks):
            continue
        full = label(a, b)
        if full == 'few':
            continue
        sans = label(a, b, True)
        distant = label(remote(a), remote(b))
        s = rank(counts(a.clicks, b.clicks)[0])
        yield (a.night, a.site), (full, sans, distant), (s, -abs(a.voice-b.voice)), (a.line, b.line)


def site_auc(rows):
    return auc([z for y, z in rows if y == '+'], [z for y, z in rows if y == '-'])


def group(data, test):
    eligible = defaultdict(list)
    for key, marks, z, lines in data:
        if test(marks):
            eligible[key].append((marks, z, lines))
    return eligible


def summarize(title, values):
    by_day = defaultdict(list)
    for key, scores in sorted(values.items()):
        by_day[key[0]].append(scores)
    print(title, 'sites-by-night nights', len(values), len(by_day))
    daily = []
    for day, matrix in sorted(by_day.items()):
        v = list(map(mean, zip(*matrix)))
        daily.append(v)
        print(' ', day, fmt(v))
    print(' equal', fmt(list(map(mean, zip(*daily)))))


def condition(data, j):
    pairs = [(labels[j], s >= F(9, 10)) for _, labels, (s, _), _ in data if labels[j] in '+-']
    p, top = sum(k == '+' for k, _ in pairs), sum(t for _, t in pairs)
    tp = sum(t and k == '+' for k, t in pairs)
    print('class, TP FP FN TN, prevalence PPV', j, tp, top-tp, p-tp, len(pairs)-p-top+tp,
          fmt([F(p, len(pairs)), F(tp, top)]) if top else 'NA')


def midrank(x):
    return [F(1+sum((v <= t)+(v < t) for v in x), 2) for t in x]


def endpoints(rows):
    valid = [(y, z) for y, z in rows if y in '+-?']
    p = [i for i, (y, z) in enumerate(valid) if y == '+']
    unknown = [i for i, (y, z) in enumerate(valid) if y == '?']
    s, ipi = map(midrank, zip(*(z for y, z in valid)))
    assert sum(s) == sum(ipi) == len(valid)*(len(valid)+1)//2
    out = []
    for col, ranks in enumerate([s, ipi, [v-w for v, w in zip(s, ipi)]]):
        known = sum(ranks[i] for i in p)
        others = sorted(ranks[i] for i in unknown)
        limits = []
        for k in range(len(others)+1):
            m = len(p)+k
            base = known - (m*(m+1)//2 if col < 2 else 0)
            for chosen in [others[:k], others[len(others)-k:]]:
                limits.append(F(base+sum(chosen), m*(len(valid)-m)))
        out.extend([min(limits), max(limits)])
    return len(unknown), out


def audit(data, j):
    sites = group(data, lambda labs: labs[j] != 'few')
    matched, limits = {}, {}
    u = 0
    for key, rows in sorted(sites.items()):
        items = [(labels[j], z) for labels, z, _ in rows]
        score = site_auc(items)
        if score is None:
            continue
        matched[key] = score
        m, bounds = endpoints(items)
        limits[key] = bounds
        u += m
        print(' ', key[0], key[1], 'known +/- uncertain',
              *(sum(y == k for y, _ in items) for k in '+-?'))
    summarize('binary S IPI', matched)
    print('unresolved configurations', u, 2**u)
    summarize('filled ranges S IPI paired_delta', limits)


def run(data):
    print('full vs no anchor', sorted(Counter(k[:2] for _, k, _, _ in data).items()))
    condition(data, 0)
    condition(data, 1)
    common = group(data, lambda labs: all(y in '+-' for y in labs[:2]))
    fixed = {}
    for key, rows in common.items():
        v = [site_auc([(marks[j], z) for marks, z, _ in rows]) for j in (0, 1)]
        if all(v):
            fixed[key] = v[0]+v[1]
    summarize('fixed timing IPI original then no anchor', fixed)
    for j in (0, 1):
        print('audit', j)
        audit(data, j)
    print('outside local triangle', sorted(Counter(k[2] for _, k, _, _ in data).items()))
    z = {}
    for key, rows in group(data, lambda labs: labs[2] in '+-').items():
        a = site_auc([(labs[2], v) for labs, v, _ in rows])
        if a:
            z[key] = a
    summarize('remote only S IPI', z)
    print('15 December at A, full no_anchor S')
    for (night, site), labels, v, lines in data:
        if (night, site) == ('2023-12-15', 'A') and any(s in '+-' for s in labels[:2]):
            print(*lines, *labels[:2], fmt(v[:1]))


if __name__ == '__main__':
    run(list(cases(sys.argv[1])))

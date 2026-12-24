"""Pre-return forecast and audit of the dual split fives in #1224."""
import argparse
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from random import Random
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import DEV, MS, contested, groups, read, trials
from shape import reciprocal, split


def form(t):
    if len(t) < 5:
        return '?'
    if split(t[:5]):
        return 'S'
    gaps = [b-a for a, b in pairwise(t[:5])]
    if 360*MS <= sum(gaps) <= 600*MS and 2*max(gaps) <= 3*min(gaps):
        return 'R'
    return 'O'


def stretch(t):
    return 30*(t[4]-t[3]) >= 11*(t[3]-t[0])


def previous(rows, role, start):
    candidates = [(u[0], i) for i, (r, u) in rows.items()
                  if role == r and start-16000*MS <= u[0] < start]
    if candidates:
        t, i = max(candidates)
        if sum(v == t for v, _ in candidates) == 1:
            return i


def histories(data):
    pairs = {}
    for x, y in reciprocal(trials(data)):
        rows = data[x.rec]
        if all(split(rows[z.b][1]) for z in (x, y)):
            prior = [previous(rows, z.role, z.start) for z in (x, y)]
            codes = ''.join(form([v for v in rows[i][1] if v < x.start])
                            if i else '?' for i in prior)
            pairs[x.b, y.b] = codes
            print("history", x.tag, x.b, y.b, prior, codes)
    print("prior forms", Counter(pairs.values()))
    return pairs


def decide(rows, a):
    role, t = rows[a]
    if len(t) < 5:
        return 'short'
    if any(i != a and t[0] <= u[0] <= t[4] for i, (_, u) in rows.items()):
        return 'newer or tied'
    candidates = sorted((u[0], i) for i, (r, u) in rows.items()
                        if r != role and t[0]-16000*MS <= u[0] < t[0])
    if not candidates or (len(candidates) > 1 and candidates[-2][0] == candidates[-1][0]):
        return 'no unique B'
    b = candidates[-1][1]
    u = rows[b][1]
    if len(u) < 5 or u[4] > t[4]:
        return 'B incomplete'
    if any(contested(rows, i, v, t[4]) for i in (a, b) for v in rows[i][1][:5]):
        return 'conflict'
    return (b, form(t), form(u), stretch(t), stretch(u), t[0]-u[0] <= 250*MS)


@dataclass(frozen=True)
class Case:
    rec: str
    roles: tuple
    issue: int
    a: int
    b: int
    forms: str
    cue: bool
    own: bool
    close: bool
    targets: tuple
    status: str
    full: bool
    lead: bool
    joint: bool
    both: bool
    single: bool

    @property
    def tag(self):
        return self.rec[2:6]


def sample(data, shift=0):
    skip, cases = Counter(), []
    for rec, raw in data.items():
        rows = {i: (r, tuple(v + (shift*MS if r != 1 else 0) for v in t))
                for i, (r, t) in raw.items()}
        for a, (role, t) in rows.items():
            result = decide(rows, a)
            if len(t) >= 5 and not shift:
                seen = {i: (r, tuple(v for v in u if v <= t[4]))
                        for i, (r, u) in rows.items() if u[0] <= t[4]}
                assert decide(seen, a) == result
            if isinstance(result, str):
                skip[result] += 1
                continue
            b, fa, fb, cue, own, close = result
            roles = role, rows[b][0]
            returns = [sorted((u[0], i) for i, (r, u) in rows.items()
                              if r == k and t[4] < u[0] <= t[4]+8000*MS) for k in roles]
            targets = tuple(v[0][1] if v else None for v in returns)
            status = 'ok'
            if not all(returns):
                status = 'missing'
            elif any(len(v) > 1 and v[0][0] == v[1][0] for v in returns):
                status = 'tie'
            elif any(contested(rows, i, m, m+2*MS) for i in targets for m in rows[i][1][:5]):
                status = 'conflict'
            x, y = [rows[i][1] if i else () for i in targets]
            both = split(x) and split(y)
            cases.append(Case(rec, roles, t[4], a, b, fa+fb, cue, own, close,
                              targets, status, min(len(x), len(y)) >= 5,
                              all(v and v[0][0]-t[4] > 250*MS for v in returns),
                              both and abs(x[0]-y[0]) <= 250*MS, both, split(y)))
    if not shift:
        print("skip", skip)
    return cases


def primary(cases, mode='main'):
    return [c for c in cases if 'S' not in c.forms and
            (c.status == 'ok' or (mode == 'conflict' and c.status == 'conflict'))
            and (mode not in ('full', 'lead') or getattr(c, mode))]


def predict(train, test, outcome):
    counts = Counter()
    hits = Counter()
    for c in train:
        k = (c.tag, c.close, c.forms[1])
        counts[k] += 1
        hits[k] += getattr(c, outcome)
    for x in test:
        keys = [(tag, x.close, x.forms[1]) for tag in DEV if tag != x.tag]
        p = (sum(hits[k] for k in keys)+.5)/(sum(counts[k] for k in keys)+1)
        yield x, getattr(x, outcome), p


def gain(row, weight=.1):
    _, y, p = row
    return weight*(1-p)*(2*(y-p)-weight*(1-p))


def rotate(rows):
    blocks = groups(rows, lambda r: (r[0].rec, r[0].roles))
    sizes = Counter(c.tag for c, _, _ in rows)
    mixed, choices = 0, []
    for k in sorted(blocks):
        block = sorted(blocks[k], key=lambda r: (r[0].issue, r[0].a))
        n = len(block)
        if len({c.cue for c, _, _ in block}) > 1:
            mixed += n
        choices.append([sum(gain(r)/sizes[r[0].tag] for i, r in enumerate(block)
                            if block[(i+j) % n][0].cue) for j in range(n)])
    observed = sum(g[0] for g in choices)
    rng = Random(1224)
    tail = sum(sum(rng.choice(g) for g in choices) >= observed-1e-12 for _ in range(9999))
    print("rotation blocks, mixed rows, upper tail", len(choices), mixed, (1+tail)/10000)


def report(label, train, test, outcome='joint', details=False, main=False):
    rows = list(predict(train, test, outcome))
    if not rows:
        print(label, 'no scores')
        return
    if details:
        for c, y, p in rows:
            print("forecast", outcome, c.a, c.b, c.targets, c.forms, c.close, c.cue, c.own, y, p)
    def stats(rs):
        return (len(rs), sum(c.cue for c, _, _ in rs), sum(y for _, y, _ in rs),
                sum(c.cue*y for c, y, _ in rs))
    def errors(rs):
        return [fmean((y-p)**2 for _, y, p in rs),
                fmean((y-p-.1*c.cue*(1-p))**2 for c, y, p in rs),
                fmean((y-p-.1*c.own*(1-p))**2 for c, y, p in rs),
                fmean(y for _, y, _ in rs)]
    days = groups(rows, lambda r: r[0].tag)
    scores = list(map(fmean, zip(*(errors(d) for d in days.values()))))
    linear, square = [fmean(fmean(c.cue*fn(y, p) for c, y, p in day)
                            for day in days.values()) for fn in
                      (lambda y, p: 2*(1-p)*(y-p), lambda y, p: (1-p)**2)]
    opt = max(0, min(1, linear/(2*square))) if square else 0
    print(label, outcome, stats(rows), len(days), *(round(v, 7) for v in scores),
          "gain", round(scores[0]-scores[1], 7), "best", round(opt, 6), round(opt*(linear-opt*square), 7))
    if main:
        for t, d in sorted(days.items()):
            print(t, stats(d), *(round(v, 6) for v in errors(d)))
        rotate(rows)


def grouping(original, alternate):
    """Check changed boundaries on the same March 26 recording."""
    early = {i: t for rec, rows in original.items() if rec[2:6] == '085a'
             for i, (_, t) in rows.items()}
    checks = sample(alternate)
    for example in ((1779, 1783, 1784, 1785), (1915, 1916, 1917, 1918)):
        targets = set()
        for i in example:
            t = early[i]
            matches = []
            for rows in alternate.values():
                for j, (_, u) in rows.items():
                    for k in range(len(u)-4):
                        error = max(abs(v-w) for v, w in zip(t[:5], u[k:k+5]))
                        if error <= MS//10:
                            matches.append((j, k+1, k+5, error/MS))
                            if i in example[2:]:
                                targets.add(j)
            print("S01", i, "S19A row, first, fifth position, max error ms", matches)
        for rows in (early, {i: t for block in alternate.values() for i, (_, t) in block.items()}):
            if rows is early:
                a = example[1]
                first = min(rows[i][0] for i in example[2:])
            else:
                a = next(c.a for c in checks if set(c.targets) == targets)
                first = min(rows[i][0] for i in targets)
            t = rows[a]
            print("cue row, ratio, lead ms", a, 3*(t[4]-t[3])/(t[3]-t[0]), (first-t[4])/MS)
        print("alternate forecasts", [(c.a, c.b, c.forms, c.cue, c.targets, c.status, c.joint)
                                      for c in checks if set(c.targets) == targets])


def panel(data, dev, details, training_data=None):
    pairs = histories(data)
    cases = sample(data)
    print("issued", Counter((c.forms.count('S'), c.status, c.cue) for c in cases))
    ok = [c for c in cases if c.status == 'ok']
    print("prior splits, joint", Counter((c.forms.count('S'), c.joint) for c in ok),
          "regular", Counter(c.joint for c in ok if c.forms == "RR"))
    if details:
        for c in cases:
            print("issue", c.rec, c.a, c.b, c.forms, c.cue, c.targets, c.status, c.joint)
    for key in pairs:
        print("coverage", key, [(c.a, c.b, c.forms, c.status) for c in cases
                                if set(c.targets) == set(key)])
    for mode in ('main', 'conflict', 'full', 'lead'):
        test = primary(cases, mode)
        train = test if dev is None else primary(dev, mode)
        report(mode, train, test, details=details and mode=='main', main=mode=='main')
        if mode == 'main':
            print("distinct target sets", len({frozenset(c.targets) for c in test}))
            for outcome in ('both', 'single'):
                report(mode, train, test, outcome, details)
            if dev is None:
                for tag in DEV:
                    kept = [c for c in test if c.tag != tag]
                    report("omit "+tag, kept, kept)
    for shift in (-2, 2):
        test = primary(sample(data, shift))
        train = test if dev is None else primary(sample(training_data, shift))
        report(f"shift {shift}", train, test)
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    dev_data = read(args.s01, DEV)
    development = panel(dev_data, None, args.details)
    panel(read(args.s19a, ['103a']), development, args.details, dev_data)
    grouping(dev_data, read(args.s19a, ['085a'], collapse_zeros=True))

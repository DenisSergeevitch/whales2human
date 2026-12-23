"""Trace the first match after a changed opening in #1224."""
import argparse
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from advance import decide, form, previous
from phrase import collect
from score import DEV, MS, contested, groups, read


def close(a, b):
    return all(5*max(y-x, v-u) <= 6*min(y-x, v-u)
               for (x, y), (u, v) in zip(pairwise(a[:5]), pairwise(b[:5])))


def history(rows, a):
    found = decide(rows, a)
    if isinstance(found, str):
        return found
    b = found[0]
    role, t = rows[a]
    p = previous(rows, role, t[0])
    if not p or len(rows[p][1]) < 5:
        return 'prior A missing/short/tied'
    u, v = rows[p][1], rows[b][1]
    if max(u[4], v[4]) >= t[0]:
        return 'prior overlap'
    if any(contested(rows, p, x, t[4]) for x in u[:5]):
        return 'prior A contested'
    named = form(u) == form(v) and {form(v), form(t)} == {'R', 'S'}
    if not close(u, v):
        status = 'different priors'
    elif close(t, u) or close(t, v):
        status = 'no clear change'
    else:
        status = 'issued'
    return p, b, named, status


@dataclass
class Window:
    rec: str
    roles: tuple
    ids: tuple
    start: int
    issue: int
    new: tuple
    old: tuple
    targets: list
    stop: str
    intervening: list

    def code(self, cue=None, named=False):
        a = self.new if cue is None else cue
        match = (lambda x, y: form(x) == form(y)) if named else close
        return ''.join('.ABX'[match(t, a) + 2*match(t, self.old)]
                       for _, t in self.targets)

    @property
    def tag(self):
        return self.rec[2:6]


def window(rec, rows, p, a, b):
    role, u = rows[b]
    v = rows[a][1]
    issue = max(u[4], v[4])
    w = Window(rec, (rows[a][0], role), (p, a, b), min(rows[p][1][0], u[0]),
               issue, v, u, [], 'full', [])
    starts = sorted((t[0], i) for i, (r, t) in rows.items() if r == role and t[0] > issue)
    last = issue
    for k in range(3):
        if k >= len(starts) or starts[k][0]-last > 8000*MS:
            w.stop = 'missing'
            break
        last, i = starts[k]
        t = rows[i][1]
        if k+1 < len(starts) and starts[k+1][0] == last:
            w.stop = 'tie'
        elif len(t) < 5:
            w.stop = 'short'
        elif any(contested(rows, i, x, float('inf')) for x in t[:5]):
            w.stop = 'conflict'
        else:
            # Descriptive audit only. Leave the cue fixed across all three starts.
            w.intervening.append(sorted(h for h, (r, times) in rows.items()
                                        if r == w.roles[0] and issue < times[0] < last))
            w.targets.append((i, t))
            continue
        w.stop += f' {i}'
        break
    return w


def trace(data):
    seen, pairs = set(), []
    named, gaps = [], []
    for x in sorted(collect(data), key=lambda x: (x.c.issue, x.c.a)):
        c = x.c
        old = c.forms[0]
        if x.next_forms.count(old) != 1:
            continue
        j = x.next_forms.index(old)
        a, b = c.targets[1-j], c.targets[j]
        pairs.append((a, b))
        rows = data[c.rec]
        key = (a, rows[b][0])
        w = window(c.rec, rows, a, a, b)
        status = 'keep'
        if key in seen:
            status = 'reuse'
        elif any(r == rows[i][0] and h != i and rows[i][1][0] <= t[0] <= w.issue
                 for i in (a, b) for h, (r, t) in rows.items()):
            status = 'superseded'
        else:
            if form(w.new) != 'O':
                named.append(w)
            if not close(w.new, w.old):
                gaps.append(w)
        seen.add(key)
        print('trace', c.rec, c.a, c.b, a, b, form(w.new), old,
              round((w.old[0]-w.new[4])/MS, 2), status, 'close', close(w.new, w.old))
    print('pairs, distinct pairs, distinct A, distinct A/B-role', len(pairs),
          len(set(pairs)), len(set(a for a, _ in pairs)), len(seen))
    report('trace named', named, True, True)
    report('trace gaps', gaps, True)


def forward(data, shift=0):
    counts, gaps, named = Counter(), [], []
    for rec, raw in data.items():
        rows = {i: (r, tuple(v + (shift*MS if r != 1 else 0) for v in t))
                for i, (r, t) in raw.items()}
        for a, (_, t) in rows.items():
            result = history(rows, a)
            if len(t) >= 5 and not shift:
                seen = {i: (r, tuple(v for v in u if v <= t[4]))
                        for i, (r, u) in rows.items() if u[0] <= t[4]}
                assert history(seen, a) == result
            if isinstance(result, str):
                counts[result] += 1
                continue
            p, b, switch, status = result
            counts[status] += 1
            if switch or status == 'issued':
                w = window(rec, rows, p, a, b)
                if switch:
                    named.append(w)
                if status == 'issued':
                    gaps.append(w)
    print('screen', shift, sum(counts.values()), counts)
    return gaps, named


def contrast(full):
    scores, movable = {}, 0
    for block in groups(full, lambda w: (w.rec, w.roles)).values():
        # Each template appears once at each position over all circular offsets.
        if len(block) > 1:
            movable += len(block)
        for w in block:
            scores.setdefault(w.tag, []).append(('A' in w.code(), 'B' in w.code(),
                fmean('A' in w.code(z.new) for z in block)))
    print('triples, movable, date means A B rotated', len(full), movable,
          [round(fmean(fmean(s[j] for s in day) for day in scores.values()), 5)
           for j in range(3)] if scores else [])


def counts(codes):
    first = Counter(s.index('A')+1 if 'A' in s else 'miss' if len(s) == 3
                    else 'unknown' for s in codes)
    print('first', first, 'B ever', sum('B' in s for s in codes))
    hits = sum('A' in s for s in codes)
    print('bounds', hits, hits+first['unknown'], 'of', len(codes))
    for k in range(3):
        observed = [s for s in codes if len(s) > k]
        print(k+1, 'at risk observed', sum('A' not in s[:k] for s in observed),
              'all', len(observed), Counter(s[k] for s in observed))


def report(label, windows, details=False, named=False):
    full = [w for w in windows if len(w.targets) == 3]
    print(label, len(windows), 'REC', len({w.rec for w in windows}),
          Counter(w.stop.split()[0] for w in windows))
    if details:
        for w in windows:
            print('case', w.rec, w.roles, w.ids, form(w.new), form(w.old),
                  [(i, form(t), round((t[0]-w.issue)/MS, 2)) for i, t in w.targets],
                  w.code(named=named), w.stop, "A starts before each B", w.intervening)
    for tag, day in sorted(groups(windows, lambda w: w.tag).items()):
        print(tag, Counter(w.code(named=named) for w in day))
    counts([w.code(named=named) for w in windows])
    print('complete only', len(full))
    counts([w.code(named=named) for w in full])
    if not named:
        contrast(full)
    return full


def main(args):
    data = read(args.s01, DEV)
    trace(data)
    gaps, named = forward(data)
    report('forward named', named, args.details, True)
    full = report('forward gaps', gaps, args.details)
    for omit in [[tag] for tag in DEV] + [['078a', '085a']]:
        print('omit', omit)
        contrast([w for w in full if w.tag not in omit])
    print('250 ms')
    contrast([w for w in full if w.targets[0][1][0]-w.issue >= 250*MS])
    end, disjoint = {}, []
    for w in sorted(full, key=lambda w: (w.issue, w.ids[1])):
        if w.start > end.get(w.rec, -1):
            disjoint.append(w)
            end[w.rec] = w.targets[-1][1][4]
    print('disjoint')
    contrast(disjoint)
    for shift in (-2, 2):
        report(f'shift {shift}', forward(data, shift)[0])
    for tags in (['103a'], DEV):
        alt = read(args.s19a, tags, retagged=True, collapse_zeros=True)
        gaps, named = forward(alt)
        report('alternate named', named, args.details, True)
        report('alternate gaps', gaps, args.details)
        if tags == DEV:
            incomplete = {'sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'}
            report('reduced', [w for w in gaps if w.rec not in incomplete])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--details', action='store_true')
    main(parser.parse_args())

"""Recover all rosters compatible with named #3272 summaries, without inferring pressure."""
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

CSV_SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
# #3272 score.py. Add offset to the first clock to get the second.
PAIRS = [('119a', '119b', -1870.161), ('078a', '078c', -2466.838),
         ('090a', '090b', -1449.715), ('091a', '091b', -2000.202)]
# output-strict.txt, total, strict, placebo difference and any B difference (thousandths).
CELLS = {'119a': (18, 8, 50, 175), '119b': (16, 15, -467, -667),
         '090a': (72, 53, -82, -139), '090b': (19, 14, -529, -657),
         '091a': (14, 11, 0, -273), '091b': (21, 17, -338, -471)}
# By strict status, ownB60, heardB60, nclicks, placebo, overlapB in thousandths.
MEANS = {True: (1754, 7347, 5186, 280, 229), False: (2095, 6524, 5310, 357, 333)}
# output-review-posthoc.txt F. Any B, original overlap, both, clean overlap, both.
OVERLAP = {True: (28, 27, 23, 20, 16), False: (17, 14, 14, 13, 13)}
# @abarsegov, lc02.txt. Any B strict and loose-only, B first strict and loose-only.
REVIEW = {'119': (8, 3, 5, 2), '090': (3, 7, 3, 3), '091': (17, 7, 14, 3)}


@dataclass(frozen=True)
class Mark:
    key: int
    start: float
    wearer: bool
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps)

    def same(self, other):
        return (len(self.gaps) == len(other.gaps) and self.gaps and min(self.gaps) > 0
                and min(other.gaps) > 0 and all(abs(a-b) <= .002 for a, b in zip(self.gaps, other.gaps)))


@dataclass(frozen=True)
class Cue:
    tag: str
    start: float
    strict: bool
    prior: bool
    stats: tuple
    clean: bool
    reply: int | None
    first: bool
    clock: tuple = ()


def candidates(csv_path, clock=None):
    assert sha256(Path(csv_path).read_bytes()).hexdigest() == CSV_SHA
    streams = {tag: [] for a, b, _ in PAIRS for tag in (a, b)}
    with open(csv_path, encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f)):
            tag = r['Tag'].removeprefix('sw')
            if tag in streams:
                n = int(float(r['nClicks']))
                gaps = tuple(float(r[f'ICI{j}']) for j in range(1, n))
                streams[tag].append(Mark(i, float(r['TsTo']), r['Focal'] == '1.0', gaps))
    for v in streams.values():
        v.sort(key=lambda m: m.start)

    def valid_owners(a, b, delta):
        return [m for m in streams[a] if m.wearer and not any(
            n.wearer and abs(n.start - (m.start + delta)) <= 2 and m.same(n) for n in streams[b])]

    def inside(tag, t):
        return streams[tag][0].start <= t - 60 and t + 30 <= streams[tag][-1].start

    out, checks = [], Counter()
    for u, v, off in PAIRS:
        for a, b, delta in ((u, v, off), (v, u, -off)):
            ca, cb = valid_owners(a, b, delta), valid_owners(b, a, -delta)
            own = [m for m in streams[b] if m.wearer]
            other = [m for m in streams[b] if not m.wearer]
            checks['wearer'] += sum(m.wearer for m in streams[a])
            checks['single'] += len(ca)
            for c in ca:
                assert c.gaps and min(c.gaps) > 0
                t, end = c.start + delta, c.end + delta
                if not inside(a, c.start) or not inside(b, t):
                    continue
                checks['span'] += 1
                near = [n for n in other if abs(n.start-t) <= 1]
                if not near:
                    continue
                strict = any(c.same(n) for n in near)
                prior = any(t-10 <= n.start < t for n in cb)
                stats = (sum(t-60 <= n.start < t for n in cb),
                         sum(t-60 <= n.start < t-1 for n in other),
                         len(c.gaps)+1, prior,
                         any(n.end >= t-1 and n.start <= end+1 for n in own))
                clean = any(n.end >= t-1 and n.start <= end for n in own)
                nxt = next((n for n in cb if end < n.start <= end+10), None)
                first = nxt is not None and not any(c.end < m.start <= nxt.start-delta for m in ca)
                extra = clock(c, delta, ca, cb, nxt, prior) if clock else ()
                out.append(Cue(a, c.start, strict, prior, stats, clean, nxt.key if nxt else None, first, extra))
    assert checks == dict(wearer=497, single=395, span=240) and len(out) == 180
    return out


def rounds(num, den, x):
    return 2 * abs(1000*num - x*den) <= den


def count_pairs(total, strict, delta):
    loose = total - strict
    return [(a, b) for a in range(strict+1) for b in range(loose+1)
            if rounds(a*loose - b*strict, strict*loose, delta)]


def totals(flag):
    n = 118 if flag else 42
    values = []
    for mean in MEANS[flag]:
        hits = [i for i in range(n*mean//1000, n*mean//1000+2) if rounds(i, n, mean)]
        assert len(hits) == 1
        values.append(hits[0])
    return values


def exchanges(cues):
    groups = []
    for c in cues:  # ordered by direction then time
        if not groups or groups[-1][-1].tag != c.tag or c.start - groups[-1][-1].start > 60:
            groups.append([])
        groups[-1].append(c)
    return groups


def split(csv_path, clock=None):
    """Use the published integer constraints to reduce the search, with assertions as proof."""
    rows = [z for z in candidates(csv_path, clock) if z.tag in CELLS]  # 078 gives zero
    assert len(set(rows)) == len(rows)
    avail = Counter((z.tag, z.strict, z.prior) for z in rows)
    remove = Counter()
    for tag, (n, s, p, _) in CELLS.items():
        possibilities = []
        for ps, pl in count_pairs(n, s, p):
            d = {(tag, k, h): avail[tag, k, h] - m for k, h, m in
                 [(1, 1, ps), (1, 0, s-ps), (0, 1, pl), (0, 0, n-s-pl)]}
            if min(d.values()) >= 0:
                possibilities.append(d)
        assert len(possibilities) == 1
        remove.update(possibilities[0])
    assert +remove == {('119a', 0, 1): 2, ('119a', 0, 0): 1,
                       ('119b', 1, 1): 1, ('090a', 1, 0): 10}
    for k, target in [(1, (1, 94, 55, 1, 0)), (0, (3, 6, 15, 2, 0))]:
        assert tuple(sum(c.stats[i] for c in rows if c.strict == k) - v
                     for i, v in enumerate(totals(k))) == target

    # Strict: the removed prior=1 consumes the full ownB60 budget.
    # Loose: each of the two prior=1 rows without overlap is forced.
    def unique(tag, stats):
        hits = [c for c in rows if (c.tag, c.strict, c.stats) == (tag, tag == '119b', stats)]
        assert len(hits) == 1
        return hits[0]

    forced = {unique('119b', (1, 0, 5, 1, 0)), unique('119a', (1, 0, 5, 1, 0)),
              unique('119a', (1, 2, 5, 1, 0)), unique('119a', (1, 4, 5, 0, 0))}
    assert sum(c.tag == '119b' and c.strict and c.prior and c.stats[0] == 1 and
               not c.stats[-1] for c in rows) == 1
    assert sum(c.tag == '119a' and not c.strict and c.prior and not c.stats[-1] for c in rows) == 2
    rows = [z for z in rows if z not in forced]
    possible = [c for c in rows if c.tag == '090a' and c.strict and not c.prior
                and not c.stats[0] and not c.stats[-1]]
    assert min(c.stats[2] for c in possible) == 5
    # Ten removals must have 50 clicks altogether. Only the heardB60 sum remains.
    pool = {c for c in possible if c.stats[2] == 5}
    ways = Counter({(0, 0): 1})
    for z in pool:
        ways.update({(d+1, h+z.stats[1]): v for (d, h), v in ways.items() if d < 10})
    assert ways[10, 94]
    stable, variable = [], []
    for g in exchanges(rows):
        if pool.intersection(g):
            assert all(c.reply is None and not c.prior for c in g)
            variable.append(g)
        else:
            stable.append(g)
    # No removed candidate affects any endpoint or overlap. Test their totals before shortening.
    replies = [c for c in rows if c.reply is not None]
    assert len({c.reply for c in replies}) == 38
    assert len(rows) == 170 and all(not c.clean and c.reply is None for c in pool)
    for tag, (n, s, _, y) in CELLS.items():
        a = sum(c.tag == tag and c.strict for c in replies)
        b = sum(c.tag == tag and not c.strict for c in replies)
        assert rounds(a*(n-s) - b*s, s*(n-s), y)
    for k in (0, 1):
        subset = [c for c in rows if c.strict == k]
        hits = [c for c in replies if c.strict == k]
        assert (len(hits), sum(c.stats[-1] for c in subset), sum(c.stats[-1] for c in hits),
                sum(c.clean for c in subset), sum(c.clean for c in hits)) == OVERLAP[k]
    for day, target in REVIEW.items():
        assert tuple(sum(c.strict == k and c.tag.startswith(day) and (not early or c.first)
                         for c in replies) for early in (0, 1) for k in (1, 0)) == target
    assert sum(len({c.reply for c in g if c.reply is not None}) for g in stable) == 38
    print('Roster masks', ways[10, 94], 'from ten of', len(pool), 'strict no-hit candidates')
    print('Fixed exchanges', len(stable), 'affected initial exchanges', len(variable))
    return stable, variable, pool

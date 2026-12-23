"""Paired annotation diagnostic for obs403. No absolute clock or coverage inferred."""
from collections import Counter
from itertools import combinations, product
from statistics import median


def comparable(x):
    return x.n >= 3 and x.complete


def alike(a, b):
    return (a.n == b.n and comparable(a) and comparable(b)
            and all(abs(x-y) < 0.002 - 1e-12 for x, y in zip(a.gaps, b.gaps)))


def unique(edges):
    left = Counter(a for a, _ in edges)
    right = Counter(b for _, b in edges)
    return {a: b for a, b in edges if left[a] == right[b] == 1}


def bracket(x, anchors, lo, hi):
    # Never use x to set its own local offset. A window needs outside anchors.
    pool = [(a, b) for a, b in anchors.items() if a.rec == x.rec and a != x]
    left = [(a, b) for a, b in pool if lo-30 <= a.start < lo]
    right = [(a, b) for a, b in pool if hi < a.start <= hi+30]
    if not left or not right:
        return
    u, v = max(left, key=lambda ab: ab[0].start)
    w, z = min(right, key=lambda ab: ab[0].start)
    if v.rec != z.rec or v.start >= z.start:
        return
    if abs((v.start-u.start) - (z.start-w.start)) > 0.1 + 1e-10:
        return
    return u, v, w, z


def diagnose(rows, cases, emit):
    pairs, directed, detail, support = [], [], [], []
    for day in sorted(set(x.date for x in rows)):
        tags = sorted(set(x.tag for x in rows if x.date == day))
        for ta, tb in combinations(tags, 2):
            aa, bb = [[x for x in rows if x.tag == t] for t in (ta, tb)]
            edges = [(x, y) for x, y in product(aa, bb) if alike(x, y)]
            bins = Counter(round(b.start-a.start) for a, b in edges).most_common(2)
            mode, votes = bins[0] if bins else (None, 0)
            ok = votes >= 5 and (len(bins) == 1 or votes > bins[1][1])
            near = [(a, b) for a, b in edges if ok and abs(b.start-a.start-mode) <= 1.5]
            ab = unique(near)
            pairs.append(dict(date=day, a=ta, b=tb, candidates=len(edges),
                              offset_s=mode, votes=votes, accepted=int(ok), anchors=len(ab),
                              median_b_minus_a_s=round(median(y.start-x.start for x, y in
                                                              ab.items()), 7) if ab else ''))
            if not ok:
                continue
            for src, dst, anchors in ((aa, bb, ab), (bb, aa, {b:a for a,b in ab.items()})):
                name = dict(date=day, source=src[0].tag, other=dst[0].tag)
                for e in cases:
                    x = e['c']
                    if x.tag != src[0].tag:
                        continue
                    same = [a for a in anchors if a.rec == x.rec]
                    prev = [a for a in same if a.start < e['t0'] and a != x]
                    nxt = [a for a in same if a.start > e['t0']+3 and a != x]
                    l = max(prev, key=lambda a:a.start, default=None)
                    r = min(nxt, key=lambda a:a.start, default=None)
                    support.append(dict(**name, cue=x.row, anchors_in_rec=len(same),
                                        left=l.row if l else '', right=r.row if r else '',
                                        other_left_rec=anchors[l].rec if l else '',
                                        other_right_rec=anchors[r].rec if r else '',
                                        bracket=int(bool(bracket(x, anchors, e['t0'], e['t0']+3)))))
                obs = {}
                for x in src:
                    bounds = bracket(x, anchors, x.start, x.start)
                    if bounds:
                        a, b, c, d = bounds
                        t = b.start+(x.start-a.start)*(d.start-b.start)/(c.start-a.start)
                        obs[x] = (t, b.rec, a, c)
                def neighbours(x, shift):
                    t, rec, *_ = obs[x]
                    return [y for y in dst if y.rec == rec and abs(y.start-t-shift) <= .05+1e-10]
                matches = {s: unique([(x, y) for x in obs for y in neighbours(x, s)
                                      if alike(x, y)]) for s in (-5, 0, 5)}
                found = matches[0]
                directed.append(dict(**name, bracketed=len(obs), usable=sum(map(comparable, obs)),
                                     time_only=sum(bool(neighbours(x, 0)) for x in obs),
                                     time_minus5=sum(bool(neighbours(x,-5)) for x in obs),
                                     time_plus5=sum(bool(neighbours(x,5)) for x in obs),
                                     strict=len(found), minus5=len(matches[-5]), plus5=len(matches[5]),
                                     both_focal=sum(x.focal == y.focal == 1 for x, y in found.items()),
                                     neither_focal=sum(x.focal == y.focal == 0 for x,y in found.items())))
                for x, (t, _, l, r) in obs.items():
                    y = found.get(x)
                    close = neighbours(x, 0)
                    detail.append(dict(**name, row=x.row, focal=x.focal, left=l.row, right=r.row,
                                       other_left=anchors[l].row,
                                       other_right=anchors[r].row,
                                       near_rows=' '.join(str(z.row) for z in close),
                                       time_error_ms=' '.join(f'{1000*(z.start-t):.4f}' for z in close),
                                       strict_row=y.row if y else '', other_focal=y.focal if y else ''))
    emit('pairs', pairs)
    emit('directions', directed)
    emit('paired_onsets', detail)
    emit('paired_targets', support)
    links = {(x['row'], x['strict_row']) for x in detail if x['strict_row']}
    assert links == {(j,i) for i,j in links}
    print('paired links / directed marks / supported windows:', len(links)//2, len(detail),
          sum(r['bracket'] for r in support))

"""Exploratory attribution checks 1-2 in checks-plan.md. Run after analyze.py."""
import csv
import runpy
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path('experiments/prefix-order').resolve()))
import cohort
import screen as s


def signatures(marks):
    # Descriptive full-tag pulse reference. Same valid pulse count and
    # suspected release guard as the primary screen, no forecast use.
    disputed = {v for ab in s.conflicts(marks) for v in ab} | s.EXTRA
    refs = defaultdict(list)
    for m in marks:
        if (m.focal and m.role == '1' and m.name not in ('', 'UNID')
                and m.who not in ('0', '9999', '') and m.ipi is not None
                and m.day != '2014-04-29' and m.key not in disputed
                and m.end < (s.FLAGS.get(m.tag, 10**8)-30)*s.S):
            refs[m.tag].append(m.ipi)
    return refs


def clocks(root, marks):
    ipi = runpy.run_path('experiments/ipi_roles.py')
    links, pairs = ipi['link'](ipi['load'](root/'retag.csv'))
    offsets, views = defaultdict(dict), defaultdict(set)
    for _, left, right, _, dt, _ in pairs:
        if dt is not None:  # other onset minus local onset
            offsets[left][right] = s.ns(dt)
            offsets[right][left] = -s.ns(dt)
    keys = {m.row: m.key for m in marks}
    for _, a, b, _ in links:
        x, y = keys[a['line']], keys[b['line']]
        views[x].add(y)
        views[y].add(x)
    # Include the extra timed workbook marks as possible interruptions.
    timeline = defaultdict(dict)
    for m in marks:
        timeline[m.tag][m.key] = m.t
    for k, r in cohort.catalogue(root)[-1].items():
        timeline[r['Tag']].setdefault(k, s.ns(r['TsTo']))
    return offsets, views, timeline


def table(root, out, full=False):
    marks = [s.parse(i, r) for i, r in enumerate(s.read(root, 'retag.csv'), 2)]
    by_key = {m.key: m for m in marks}
    refs = signatures(marks)
    offsets, views, timeline = clocks(root, marks)
    with (out/'private_expanded_pairs.csv').open() as f:
        pairs = {(int(v['previous']), int(v['target'])) for v in csv.DictReader(f)}
    with (out/'private_extended_personal.csv').open() as f:
        scores = list(csv.DictReader(f))
    if full:
        with (out/'private_expanded_pairs.csv').open() as f:
            scores = [dict(r, switch=int(r['old'] != r['new'])) for r in csv.DictReader(f)]
    seen = set()
    for r in scores:
        xy = int(r['previous']), int(r['target'])
        assert xy in pairs and xy not in seen
        seen.add(xy)
        a, b = (by_key[k] for k in xy)
        assert a.tag == b.tag and a.day == b.day == r['date'] and a.name == b.name
        ref = refs[a.tag]
        center = median(ref) if len(ref) >= 10 else None
        far = [m.key for m in (a,b) if center is not None and abs(m.ipi-center) > .10+1e-10]
        aligned = offsets[a.tag]
        others = {m.tag for m in marks if m.day == a.day and m.tag != a.tag}
        assert aligned.keys() <= others
        # A date-level fit does not imply simultaneous coverage. Check
        # whether an aligned tag's outermost marks bracket both onsets.
        # Bracketing does not establish uninterrupted acquisition or review.
        bracketed = [tag for tag,dt in aligned.items()
                     if min(timeline[tag].values()) <= a.t+dt
                     and b.t+dt <= max(timeline[tag].values())]
        projected = {tag: ((a.t+dt)/s.S,(b.t+dt)/s.S) for tag,dt in aligned.items()}
        # Fixed alignment, possible with +/-1 s offset error, or inside
        # even at both extremes. Remove the endpoints' linked copies.
        candidates = {k: t-dt for tag, dt in aligned.items() for k, t in timeline[tag].items()
                      if k not in views[a.key] | views[b.key]}
        def middle(pad):
            return [k for k, t in candidates.items() if a.t-pad < t < b.t+pad]
        nominal, possible, robust = middle(0), middle(s.S), middle(-s.S)
        assert set(robust) <= set(nominal) <= set(possible)
        yield dict(date=a.day, tag=a.tag, previous=a.key, target=b.key,
                   switch=int(r['switch']), reference_n=len(ref), reference_ms=center,
                   missing_ref=int(center is None), ipi_flag=int(bool(far)),
                   no_other_tag=int(not others), unaligned=int(bool(others-aligned.keys())),
                   aligned=int(bool(aligned)), view_any=int(bool(views[a.key] | views[b.key])),
                   view_both=int(bool(views[a.key] and views[b.key])),
                   nominal=int(bool(nominal)), possible=int(bool(possible)), robust=int(bool(robust)),
                   bracketed=int(bool(bracketed)), projected=projected,
                   missing_tags=sorted(others-aligned.keys()), ipi_keys=far,
                   views_a=sorted(views[a.key]), views_b=sorted(views[b.key]),
                   nominal_keys=sorted(nominal), possible_keys=sorted(possible), robust_keys=sorted(robust))


def main(root, out):
    rows = list(table(root, out))
    s.write(out/'private_guards.csv', rows)
    groups = defaultdict(list)
    for r in rows:
        groups[r['date']].append(r)
    fields = 'switch missing_ref ipi_flag no_other_tag unaligned aligned bracketed view_any view_both nominal possible robust'.split()
    s.write(out/'guards.csv', (dict(date=day, n=len(g),
            **{field: sum(x[field] for x in g) for field in fields},
            remaining_if_switch_removed=sum(not x['switch'] for x in g),
            remaining=sum(not x['possible'] for x in g),
            remaining_switch=sum(x['switch'] and not x['possible'] for x in g))
            for day,g in sorted(groups.items())))
    for r in rows:
        if r['switch'] or r['possible'] or r['ipi_flag']:
            print(r)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))

"""Measure angular agreement of competing early 705 groups on the #3536 roster."""
import csv
import itertools
import json
import math
from pathlib import Path
import sys
import runpy
from collections import defaultdict



def angles(axis, tilt):
    theta, phi = map(math.radians, [tilt, 125])
    norm = math.hypot(*axis)
    x, y, z = (v / norm for v in axis)
    along = x * math.cos(phi) + y * math.sin(phi)
    across = y * math.cos(phi) - x * math.sin(phi)
    horiz = along * math.cos(theta) - z * math.sin(theta)
    up = along * math.sin(theta) + z * math.cos(theta)
    if math.hypot(across, horiz) < 1e-12:
        return None
    return math.degrees(math.atan2(across, horiz)), math.degrees(math.asin(up))


def compare(a, b, tilt):
    first, last = sorted([a, b], key=lambda v: -v['lag'])
    tie = first['lag'] == last['lag']
    p, q = (angles(v['y'], tilt) for v in [first, last])
    invalid = p is None or q is None
    close = False
    diff = 0
    if not invalid:
        da = abs(math.remainder(q[0] - p[0], 360))
        close = da * math.cos(math.radians((p[1] + q[1]) / 2)) < 4
        if not tie:
            diff = q[1] - p[1]
    return dict(tie=tie, vertical=invalid, bearing=close, higher=diff > 0,
                lower=diff < 0, rise=diff > 1.5, fall=diff < -1.5,
                forward=close and diff > 1.5, reverse=close and diff < -1.5)


def summarize(rows, tilt, period, panel):
    result = dict(tilt=tilt, period=period, panel=panel, queries=len({r[0] for r in rows}),
                  pairs=len(rows))
    for k in rows[0][1]:
        result[k] = sum(v[k] for _, v in rows)
    for k in ['forward', 'reverse']:
        counts = defaultdict(list)
        for i, v in rows:
            counts[i].append(v[k])
        rate = sum(sum(c) / len(c) for c in counts.values()) / len(counts)
        result['query_' + k] = f'{rate:.6f}'
    return result


def audit(data):
    days = sorted({q['day'] for q in data})
    for tilt in (1.7, 0):
        bins = defaultdict(list)
        for i, q in enumerate(data):
            for a, b in itertools.combinations(q['alts'], 2):
                v = compare(a, b, tilt)
                panel = 'both' if min(a['hits'], b['hits']) >= 6 else 'rest'
                for group in ('all', panel):
                    for period in ['all', q['day']] + ['omit_' + d for d in days if d != q['day']]:
                        bins[period, group].append((i, v))
        for (period, group), rows in sorted(bins.items()):
            yield summarize(rows, tilt, period, group)


if __name__ == '__main__':
    raw = Path(sys.argv[1]).read_bytes()
    runpy.run_path(str(Path(__file__).with_name('id_raybuild.py')))['validate'](raw)
    output = list(audit(json.loads(raw)))
    with Path(__file__).with_name('id-raypair.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)

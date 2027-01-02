"""Challenge the post-score R gain on both training versions and 17 May clips."""
from bisect import bisect_left
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from math import fsum, log1p
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import average, curve, field, fit, inputs, records
from leverage import collapse


def files(root, manifest, ext):
    paths = {}
    for row in (Path(__file__).resolve().parents[1]/manifest).read_text().splitlines():
        if not row.strip() or row.startswith('#'):
            continue
        digest, name = row.split()
        if name.startswith('S04/') and name.endswith(ext):
            paths[Path(name).stem] = (root/name, digest)
    assert len(paths) == 27
    return paths


def checked(pair):
    path, digest = pair
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(str(path))
    return path


def may(root):
    audio = files(root, 'may-audio.sha256', '.flac')
    sheets = files(root, 'inputs.sha256', '.xls')
    counts, rows = Counter(), []
    for name in sorted(sheets):
        sheet = xlrd.open_workbook(str(checked(sheets[name]))).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) - {0, 1} or name in ('sw140b_Coda_27', 'sw143a_Coda_8'):
            continue
        counts['clips'] += 1
        info = sf.info(str(checked(audio[name])))
        end = info.frames/info.samplerate
        calls = []
        for j in range(1, sheet.nrows):
            t = [v for v in sheet.row_values(j)[4:] if v != '']
            assert 0 <= t[0] <= end
            gaps = []
            for a, b in zip(t, t[1:]):
                delta = Decimal(str(b))-Decimal(str(a))
                if not 0 < delta <= 1:
                    break
                gaps.append(delta)
            role = '1.0' if sheet.cell_value(j, 1) == 1 else '0.0'
            calls.append(field.Call(j+1, (name[2:5], name, name), role, tuple(t[:len(gaps)+1]),
                                    tuple(gaps), len(gaps) == len(t)-1, ''))
        calls.sort(key=lambda v: (v.start, v.line))
        counts['rows'] += len(calls)
        starts = [c.start for c in calls if c.focal == '1.0']
        lock = -np.inf
        for cue in calls:
            if cue.focal != '0.0':
                continue
            counts['candidate'] += 1
            s, d = cue.start, cue.start+1
            if not cue.opened(d):
                counts['short'] += 1
                continue
            if any(s <= t < d for c in calls if c != cue for t in c.marks):
                counts['collision'] += 1
                continue
            past = [c for c in calls if max(0, s-60) <= c.start < s and c.focal == '1.0']
            if not past or not past[-1].opened(s):
                counts['prior'] += 1
                continue
            prior = past[-1]
            if s < 11.5 or d+12 > end:
                counts['edge'] += 1
                continue
            if d <= lock+10 and prior.start < lock:
                counts['locked'] += 1
                continue
            lock = d
            recent = [c for c in calls if max(0, s-30) <= c.start < s]
            pace = [c.pace() for c in recent if c.opened(s)]
            h = (prior.pace(), log1p(s-prior.start), log1p(sum(c.focal == '1.0' for c in recent)),
                 log1p(sum(c.focal == '0.0' for c in recent)), fsum(pace)/len(pace) if pace else prior.pace())
            q = field.Issue(cue, prior, h, ((),), None)
            k = bisect_left(starts, d)
            rows.append((name, inputs(q), np.sign(curve(cue)), int(k < len(starts) and starts[k] <= d+10)))
            counts['issued'] += 1
    assert counts['clips'] == 17
    print('May', sorted(counts.items()))
    return tuple(map(np.array, zip(*rows)))


def gains(x, z, y, xt, zt, yt):
    p, _ = fit(x, y, xt)
    q, _ = fit(np.column_stack((x, z)), y, np.column_stack((xt, zt)))
    sign = 1-2*yt
    return (np.logaddexp(0, p*sign)-np.logaddexp(0, q*sign))/np.log(2)


def cross(x, z, y, g):
    v = np.zeros(len(y))
    for group in np.unique(g):
        k = g == group
        v[k] = gains(x[~k], z[~k], y[~k], x[k], z[k], y[k])
    return v


def run(root):
    sheets, xt, zt, yt = may(root)
    dates = np.array([s[2:5] for s in sheets])
    for date in np.unique(dates):
        k = dates == date
        print(date, 'clips, issued, R', len(set(sheets[k])), k.sum(), yt[k].sum())
    for mode in ('original', 'collapsed'):
        def transform(tags):
            if mode == 'collapsed':
                for calls in tags.values():
                    calls[:] = list(map(collapse, calls))

        tags, qs, _, _, labels = records(root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv',
                                         root/'S06', transform)
        x = np.array([inputs(q) for q in qs])
        acoustic = np.delete(x, [5, 6, 7], axis=1)
        z = np.sign([curve(q.cue) for q in qs])
        y = labels[:, 0]
        splits = [field.grouping(tags, flag) for flag in (False, True)]
        g, idn = [np.array([p[q.tag] for q in qs]) for p in splits]
        v = cross(x, z, y, g)
        print(mode, 'R by group, by row, IDN, acoustic',
              *(f'{a:+.8f}' for a in (average(v, g), v.mean(), average(cross(x, z, y, idn), idn),
                                      average(cross(acoustic, z, y, g), g))))
        follow = np.array([any(c.block == q.cue.block and c.start >= (q.cue.start+1)+10
                               and c.focal for c in tags[q.tag]) for q in qs])
        print('follow-up: issues, unlisted, groups, gain', follow.sum(), sum(follow & (y == 0)),
              len(set(g[follow])), f'{average(v[follow], g[follow]):+.8f}')
        for k in np.unique(g):
            ok = g != k
            u = cross(x[ok], z[ok], y[ok], g[ok])
            print('omit', k, f'{average(u, g[ok]):+.8f}', f'{u.mean():+.8f}')
        if len(set(dates)) < 2:
            continue
        w = gains(acoustic, z, y, xt, zt, yt)
        print('May R by date then mean', *(f'{w[dates == d].mean():+.8f}' for d in np.unique(dates)),
              f'{average(w, dates):+.8f}')
        for sheet in np.unique(sheets):
            keep = sheets != sheet
            if len(set(dates[keep])) == 2:
                print('May omit', sheet, f'{average(w[keep], dates[keep]):+.8f}')
            else:
                print('May omit', sheet, 'only one date left')


if __name__ == '__main__':
    run(Path(sys.argv[1]))

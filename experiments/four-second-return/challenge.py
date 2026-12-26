"""T-2996. Relax the last-mark gate without assuming an unmarked whale was quiet."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import L, M, Case, covariates, group, read, show, train, predict
from support import duration, exposure


def enumerate_more(root, early):
    if early:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    else:
        rows, dates = M.load(root), M.DATES
    L.flag_duplicates(rows, dates)
    sec = L.SEC
    iv, _ = L.build_intervals(rows, dates)
    retained = {(u, e): int(l <= 5*sec) if event else (0 if l >= 5*sec else -1)
                for u, e, l, event, _, _, _ in iv if l > 4*sec}
    assert len(retained) == sum(w[2] > 4*sec for w in iv)
    all_rows, original, old, through, listed = [], [], [], [], []
    for u, rr in sorted(group(rows, lambda r: r.unit).items()):
        rr.sort(key=lambda r: (r.start, r.line))
        bs = [r for r in rr if r.focal == 1]
        if not bs:
            continue
        limit = None if early else duration(root, u)
        start = {}
        last = None
        for r in rr:
            if last is None or r.start > last+30*sec:
                begin = r.start
            start[r.line] = begin
            last = max(last or r.reach, r.reach)
        for k, o in enumerate(bs):
            if not o.complete:
                continue
            e, t = o.end, o.end+4*sec
            prefix = [r for r in rr if r.start <= t]
            if sum(r.focal == 1 and r.complete and r.end == e for r in prefix) != 1:
                continue
            if k+1 < len(bs) and bs[k+1].start <= t:
                continue
            if any(r.flag and r.reach >= e-60*sec for r in prefix):
                continue
            if any(r.block is not None and r.block <= t and r.reach+7*sec >= e for r in prefix):
                continue
            v = covariates(prefix, o, e, sec, False, True)
            y = retained.get((u, e), -1)
            item = Case(u, dates[o.tag], y, v)
            all_rows.append(item)
            if not early and limit >= t+sec:
                through.append(item)
                mask = any((r.flag and t < r.start <= t+sec) or
                           (r.block is not None and t < r.block <= t+sec) for r in rr)
                value = y if y >= 0 or mask else 0
                if value == 0:
                    assert not any(t < r.start <= t+sec for r in bs)
                listed.append(Case(u, dates[o.tag], value, v))
            if (u, e) not in retained:
                continue
            original.append(item)
            prev = [r for r in bs[:k] if r.complete and r.end < o.start
                    and start[r.line] == start[o.line]]
            if prev:
                prior = max(prev, key=lambda a: (a.end, a.start, a.line))
                if prior.start-sec >= start[o.line]:
                    z = int(exposure(prefix, prior.start, prior.end))
                    old.append(Case(u, dates[o.tag], y, v[:-1]+(z,)))
    expected = read(root, early)
    for r, ref in zip(original, expected, strict=True):
        r.half = ref.half  # reporting split only
        assert r == ref
    assert len(all_rows) == (422 if early else 126)
    assert len(old) == (311 if early else 91)
    return original, all_rows, old, through, listed


def out_of_date(rows, training):
    return [pair for day, rr in sorted(group(rows, lambda r: r.day).items())
            for pair in predict(rr, train([r for r in training if r.day != day]))]


def report(label, pairs):
    # Report missing opportunities and exact extreme gains on the extended N.
    show(label, pairs)
    n = len(pairs)
    low = high = 0.
    for r, a in pairs:
        labels = (0, 1) if r.outcome < 0 else (r.outcome,)
        base = np.logaddexp(0, a[1])-np.logaddexp(0, a[2])
        gains = [base+y*(a[2]-a[1]) for y in labels]
        low += min(gains)
        high += max(gains)
    print(label, 'total, X total, min max', n, sum(r.values[12] for r, _ in pairs),
          f'{low/n:+.8f}', f'{high/n:+.8f}')


def run(root):
    base, full, older, _, _ = enumerate_more(root, True)
    may, extra, prior, sound, listed = enumerate_more(root, False)
    print('sample N returns X Xhits control hits unknown rate meanH meanHX gainX '
          'gainControl H-B BX-B Brier_reduction placement low high')
    report('all-early', out_of_date(full, base))
    fits = train(base)
    assert len(sound) == 120
    for name, rows in [('all-May', extra), ('spanned', sound), ('listed', listed)]:
        preds = predict(rows, fits)
        report(name, preds)
        for day, pp in sorted(group(preds, lambda x: x[0].day).items()):
            report(name+'-'+day, pp)
    print('Intact older coda control, refit on common support')
    report('older-early', out_of_date(older, older))
    f = train(older)
    pp = predict(prior, f)
    report('older-May', pp)
    for day, qq in sorted(group(pp, lambda x: x[0].day).items()):
        report('older-'+day, qq)


if __name__ == '__main__':
    run(Path(sys.argv[1]))

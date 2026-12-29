"""Post hoc contrast-depth sensitivity. No shuffle or decision thresholds are fitted."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys

# Load sibling modules explicitly under python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

WIDTH = math.log(1.5)


def summarize(cells):
    chosen = [c for c in cells if c.form[2]]
    days = Counter(c.key[0] for c in chosen)
    bins = defaultdict(list)
    for c in chosen:
        long = c.form[1]
        short = [j for j in range(c.gaps.shape[1]) if j not in long]
        depth = float(score.np.median(c.gaps[:, long].mean(axis=1) - c.gaps[:, short].mean(axis=1)))
        key = (score.form_name(c.form), math.floor(depth / WIDTH))
        bins[key].append((c.key[0], len(c.row_numbers), 1 / days[c.key[0]], float(c.values[0]), depth))
    return bins, len(days)


def compare(a, b):
    left, nl = a
    right, nr = b
    keys = sorted(k for k in left.keys() & right.keys()
                  if all(len({r[0] for r in d[k]}) >= 8 and sum(r[1] for r in d[k]) >= 100 for d in (left, right)))
    def side(d, n):
        weights = [math.fsum(r[2] for r in d[k]) for k in keys]
        means = [math.fsum(r[2]*r[3] for r in d[k])/w for k, w in zip(keys, weights)]
        total = math.fsum(weights)
        return total/n, [w/total for w in weights], means
    lc, lp, lr = side(left, nl)
    rc, rp, rr = side(right, nr)
    comp = math.fsum((p-q)*(x+y)/2 for p,q,x,y in zip(lp,rp,lr,rr))
    residual = math.fsum((p+q)/2*(x-y) for p,q,x,y in zip(lp,rp,lr,rr))
    return dict(supported_bins=len(keys), coverage=[lc,rc],
                composition=comp if keys else None, residual=residual if keys else None,
                difference=comp+residual if keys else None)


def nearest(bins):
    return {str(k[1]): dict(dates=len({r[0] for r in rows}), cells=len(rows),
            codas=sum(r[1] for r in rows), median_log_contrast=float(score.np.median([r[4] for r in rows])),
            pearson=sum(r[2]*r[3] for r in rows)/sum(r[2] for r in rows)) for k, rows in sorted(bins.items())
            if k[0] == '5:1,2:uneven'}


def coarse(bins):
    rows = [r for (form, _), group in bins.items() if form == '5:1,2:uneven' for r in group]
    return dict(dates=len({r[0] for r in rows}), codas=sum(r[1] for r in rows),
                pearson=sum(r[2]*r[3] for r in rows)/sum(r[2] for r in rows),
                median_log_contrast=float(score.np.median([r[4] for r in rows])))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('pacific', type=Path)
    parser.add_argument('dominica', type=Path)
    args = parser.parse_args()
    result = {}
    for source, path in [('S01', args.dominica), ('S02', args.pacific)]:
        rows, ledger = score.read_rows(path, source)
        _, dates, legacy_rows = score.legacy(rows)
        cells, *_ = score.build_cells(rows, dates, legacy_rows, ledger)
        result[source] = summarize(cells)
    out = compare(result['S01'], result['S02'])
    out['nearest_form_bins'] = {s: nearest(v[0]) for s,v in result.items()}
    out['nearest_coarse'] = {s: coarse(v[0]) for s,v in result.items()}
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()

"""Independent reconstruction of the post hoc contrast bins and weighted split."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


def inventory(records, cells):
    by_number = {r[0]: r for r in records}
    selected = [(key, nums, form, stats) for key, (nums, form, stats) in cells.items()
                if form.endswith(':uneven')]
    dates = Counter(key[0] for key, *_ in selected)
    bins = defaultdict(list)
    for key, nums, form, stats in selected:
        positions = {int(x)-1 for x in form.split(':')[1].split(',')}
        distances = []
        for n in nums:
            gaps = by_number[n][3]
            a = [v for j,v in enumerate(gaps) if j in positions]
            b = [v for j,v in enumerate(gaps) if j not in positions]
            distances.append(math.fsum(a)/len(a) - math.fsum(b)/len(b))
        depth = median(distances)
        k = (form, math.floor(depth/math.log(1.5)))
        bins[k].append((key[0], len(nums), 1/dates[key[0]], stats[0], depth))
    return bins, len(dates)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('pacific', type=Path)
    parser.add_argument('dominica', type=Path)
    args = parser.parse_args()
    inventories = []
    for (source, digest), path in zip(check.INPUTS[:2], (args.pacific, args.dominica)):
        records, ledger = check.decode(path, source, digest)
        _, _, _, cells = check.reconstruct(records, ledger)
        inventories.append(inventory(records, cells))
    (b, nb), (a, na) = inventories
    shared = [k for k in a.keys() & b.keys() if all(len(set(r[0] for r in d[k])) >= 8
              and sum(r[1] for r in d[k]) >= 100 for d in (a,b))]
    def stats(d, n):
        w = {k: sum(r[2] for r in d[k]) for k in shared}
        total = sum(w.values())
        return total/n, {k: (w[k]/total, sum(r[2]*r[3] for r in d[k])/w[k]) for k in shared}
    ca, x = stats(a, na)
    cb, y = stats(b, nb)
    comp = sum((x[k][0]-y[k][0])*(x[k][1]+y[k][1])/2 for k in shared)
    resid = sum((x[k][0]+y[k][0])*(x[k][1]-y[k][1])/2 for k in shared)
    diff = sum(x[k][0]*x[k][1]-y[k][0]*y[k][1] for k in shared)
    check.close(comp+resid, diff)
    def nearest(d):
        return {str(k[1]): dict(dates=len(set(r[0] for r in rows)), cells=len(rows),
                codas=sum(r[1] for r in rows), median_log_contrast=median(r[4] for r in rows),
                pearson=sum(r[2]*r[3] for r in rows)/sum(r[2] for r in rows))
                for k, rows in sorted(d.items()) if k[0] == '5:1,2:uneven'}
    def coarse(d):
        rows = [r for k, group in d.items() if k[0] == '5:1,2:uneven' for r in group]
        return dict(dates=len(set(r[0] for r in rows)), codas=sum(r[1] for r in rows),
                    pearson=sum(r[2]*r[3] for r in rows)/sum(r[2] for r in rows),
                    median_log_contrast=median(r[4] for r in rows))
    print(json.dumps(dict(nearest_coarse={'S01': coarse(a), 'S02': coarse(b)}, nearest_form_bins={'S01': nearest(a), 'S02': nearest(b)}, supported_bins=len(shared), coverage=[ca,cb],
          composition=comp if shared else None, residual=resid if shared else None,
          difference=diff if shared else None), indent=2))


if __name__ == '__main__':
    main()

"""Minute coverage without click records or clock fits."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import rdata

PIN = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'


def intervals(x):
    return [(u, v) for u, v in zip(x, x[1:]) if v-u <= 90]


def summarize(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('S160W digest')
    m = rdata.read_rda(path)['mtab']
    raw = [m.loc[m.ind == 'sw19_248'+tag, ['datetime','depth_first']].to_numpy(
           dtype=float, na_value=np.nan) for tag in 'ab']
    for panel in ('all','finite'):
        times = [r[np.isfinite(r[:,0]) & ((panel == 'all') | np.isfinite(r[:,1])),0] for r in raw]
        a, b = map(np.unique, times)
        lo, hi = max(a[0], b[0]), min(a[-1], b[-1])
        overlap = sum(max(0, min(v, y)-max(u, x))
                      for u, v in intervals(a) for x, y in intervals(b))
        for i, (x, y) in enumerate(((a,b), (b,a))):
            d = np.diff(x)
            targets = y[(y >= lo) & (y <= hi)]
            spans = intervals(x)
            yield dict(panel=panel, tag='248'+'ab'[i], rows=len(raw[i]),
                       invalid_times=int((~np.isfinite(raw[i][:,0])).sum()),
                       finite_depth=int(np.isfinite(raw[i][:,1]).sum()),
                       duplicates=len(times[i])-len(x), times=len(x), duration_s=x[-1]-x[0],
                       non60=int((d != 60).sum()), over90=int((d > 90).sum()),
                       longest_s=d.max(), shared_span_s=hi-lo, shared_bracket_s=overlap,
                       opposite_in_span=len(targets),
                       bracketed=sum(any(u <= t <= v for u,v in spans) for t in targets))


if __name__ == '__main__':
    rows = list(summarize(Path(sys.argv[1])))
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

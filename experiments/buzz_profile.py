"""T-300. Identify the northern dive in Fais et al. Figure 1B by depth only."""
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
import pymupdf
import pyreadr
from PIL import Image

from .buzz_level import EARLY

# The repository adds a fresh timestamp and a dated cover on every download.
FIGURE = '0d4a99c271ac41482e0aae71e8e44c9f18966a7ae8004165e123d16c4533d8f7'


def curve(pdf):
    with pymupdf.open(pdf) as doc:
        ref, = doc[3].get_images()
        image = doc.extract_image(ref[0])['image']
        if hashlib.sha256(image).hexdigest() != FIGURE:
            raise ValueError('Check Fais et al. Figure 1')
        a = np.asarray(Image.open(io.BytesIO(image)).convert('RGB'))
    assert a.shape == (2244, 2025, 3)
    # Time ticks x=213.5 + 166 per 5 min. Depth ticks y=65.5 to 1019.5.
    colored = np.ptp(a[:1078], axis=2) > 50
    colored[:735, 675:1525] = False   # photograph
    colored[850:, 1500:] = False      # speed legend
    x = np.arange(214, 2007)
    y = np.array([np.median(np.flatnonzero(colored[:, k])) if colored[:, k].any()
                  else np.nan for k in x])
    print('missing columns', np.isnan(y).sum(), 'of', len(x))
    return (x-213.5)*300/166, (y-65.5)*1600/954


def locate(table, tx, depth):
    fits = []
    for name in ['196a', '199a', '199b', '199c']:
        rows = table[table.Tag_ID == 'sw05_'+name].sort_values('sfromtot')
        times, d = rows.sfromtot.to_numpy(), rows.depth_first.to_numpy()
        assert np.allclose(np.diff(times), 60)
        # Sample at the release's minute ticks. Never bridge a blank pixel.
        starts = np.arange(int(np.ceil(times[0])), int(np.floor(times[-1]-3240))+1)
        print('coverage', name, times[0], times[-1], len(times), np.isfinite(d).sum())
        if not starts.size:
            continue
        first = np.searchsorted(times, starts)
        ix = first[:, None]+np.arange(54)
        dt = times[ix]-starts[:, None]
        pred = np.interp(dt, tx, depth, left=np.nan, right=np.nan)
        error = np.abs(pred-d[ix])
        train, test = np.split(error, 2, axis=1)
        ca, cb = (np.isfinite(v).sum(axis=1) for v in (train, test))
        ok = (ca >= 20) & (cb >= 20)
        early = np.nansum(train[ok], axis=1)/ca[ok]
        late = np.nansum(test[ok], axis=1)/cb[ok]
        fits.extend(zip(early, [name]*len(early), starts[ok], ca[ok], late, cb[ok]))

    def pooled(r):
        return (r[0]*r[3]+r[4]*r[5])/(r[3]+r[5])

    for key in sorted(set(f[1] for f in fits)):
        subset = [r for r in fits if r[1] == key]
        top = min(subset, key=pooled)
        print('post hoc', key, 'best early', round(min(subset)[0], 3),
              'best full', round(pooled(top), 3), top[2])
    best = min(fits)
    a, name, start, _, b, _ = best
    rival = min(r for r in fits if r[1] != name or abs(r[2]-start) > 300)
    for label, row in [('winner', best), ('alternative', rival)]:
        error, tag, t, n, late, m = row
        print(label, tag, t, 'early', round(error, 3), n, 'late', round(late, 3), m)
    print('passes', a < 20 and b < 20 and rival[0]-a > 20)
    window = table[(table.Tag_ID == 'sw05_'+name) & (table.sfromtot >= start)
                   & (table.sfromtot < start+3240)]
    print('minute bins, populated, starts', len(window), window.nBUZZ.count(),
          window.nBUZZ.sum(min_count=1))


if __name__ == '__main__':
    pdf, minute = map(Path, sys.argv[1:])
    if hashlib.sha256(minute.read_bytes()).hexdigest() != EARLY:
        raise ValueError(minute.name)
    locate(pyreadr.read_r(str(minute))['mtab'], *curve(pdf))

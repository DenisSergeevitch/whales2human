"""Export the multi-link windows. Run with the same arguments as id_lagtag.py."""
import csv
import json
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
src, replay, root = map(Path, sys.argv[1:])
sys.path[:0] = [str(here), str(src.resolve()), str(replay.resolve())]
import id_lagtag as tag
import id_lagtag_gate as gate
import id_twoarrays as old
import id_relink as blocks
tag.old = old
gate.folder = root


def times(x):
    return [round(float(t), 10) for t in x]


def records(sample, manifest, suffix):
    gate.audio_dir = 'dual-' + ('interior' if suffix else 'audio')
    cache = root/('twoarrays' + suffix)
    seen = set()
    with manifest.open() as f:
        for r in csv.DictReader(f):
            first, second = r['first'], r['second']
            date = first.split('.')[1][:8]
            if not suffix and date not in seen:
                seen.add(date)
                continue
            offset = int(r['offset']) - 51
            x = blocks.series(cache, first, 0)
            y = blocks.series(cache, second, offset)
            if not suffix:
                dense, sparse = tag.pools(root, second, offset)
            for i, (a, b) in enumerate(zip(x, y)):
                links = tag.seeds(a, b)
                if len(links) < 2:
                    continue

                def feature(t):
                    return gate.describe(first, r['first_sha256'], t + 20*i)[:12]

                seeds, templates, radii = [], [], []
                for k, (partner, delay, count) in links.items():
                    v = np.stack([feature(t) for t in a[k] if 2 <= t < 7])
                    center = np.median(v, axis=0)
                    radius = 2*np.median(np.linalg.norm(v-center, axis=1))
                    seeds.append([k, partner, round(delay*1000), count, radius])
                    templates.append(center)
                    radii.append(radius)
                queries = []
                for t, k in sorted((t, k) for k, v in a.items() for t in v if 12.02 <= t < 16):
                    d = [np.linalg.norm(feature(t)-center) for center in templates]
                    j = np.argmin(d)
                    queries.append([round(float(t), 10), k, seeds[j][0], int(d[j] <= radii[j]), d])
                row = dict(sample=sample, first=first, second=second, offset=offset, block=i,
                           early=[[k, times(v[(v >= 2) & (v < 7)])] for k, v in a.items()],
                           receiver=[[k, times(v)] for k, v in b.items()],
                           seeds=seeds, queries=queries)
                if not suffix:
                    for name, stream in [('dense', dense), ('sparse', sparse)]:
                        row[name] = times(stream[(stream >= 20*i) & (stream < 20*i+20)]-20*i)
                yield row


for args in [('transfer', src/'id-twoarrays.csv', ''),
             ('interior', here/'id-lagtag-interior.csv', '-interior')]:
    for row in records(*args):
        print(json.dumps(row, separators=(',', ':'), allow_nan=False))

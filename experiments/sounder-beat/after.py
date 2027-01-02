"""python3 after.py: looked at after the count of plan.md. Each recorder gets its own line for the time of the last ping."""
import csv
import datetime as dt
import numpy as np

FIRST = {'HAT2018-501': '2018-11-11T14', 'VAC2018-510': '2018-11-12T15', 'JAX2018-511': '2018-11-07T14', 'HAT2019-378': '2019-10-23T13', 'VAC2019-510': '2019-10-21T14'}
# seconds that the four pitches listen, from the headers of one file each (sounder.csv)
LISTEN = {r['recorder']: float(r['listen_ms']) for r in csv.DictReader(open('sounder.csv'))}
H = [r for f in ('practice_heard.csv', 'heard.csv') for r in csv.DictReader(open(f)) if float(r['strength']) >= 25]
print('recorder, recordings, days from first to last, seconds a day (95 of 100), day on which the line meets the end of the ping burst less the first file of the sounder (days),')
print('  largest distance from the line (s), gap between the pulses (ms), what the sounder listens per pitch (ms), difference, period (s)')
for k, first in FIRST.items():
    a = []
    for r in H:
        if r['recording'].startswith(k) and r['last_ping'] not in ('nan',):
            s = dt.datetime.strptime(r['recording'].split('_')[1], '%Y%m%dT%H%M%SZ')
            a.append(((s - dt.datetime.strptime(first, '%Y-%m-%dT%H')).total_seconds() / 86400, s.minute * 60 + s.second + float(r['last_ping']) + 61, float(r['gap']) * 1000, float(r['period'])))
    a = np.array(a); x, y = a[:, 0], a[:, 1]
    # a last ping can be lost in noise, so the line is the one that most recordings share (middle slope)
    i, j = np.triu_indices(len(x), 1); far = abs(x[i] - x[j]) > 10
    m = np.median((y[j] - y[i])[far] / (x[j] - x[i])[far]); c = np.median(y - m * x); e = y - m * x - c
    rng = np.random.default_rng(1); M = []
    for _ in range(2000):
        q = rng.integers(0, len(x), len(x)); u, v = x[q], y[q]; f = abs(u[i] - u[j]) > 10
        if f.any(): M.append(np.median((v[j] - v[i])[f] / (u[j] - u[i])[f]))
    lo, hi = np.percentile(M, [2.5, 97.5])
    print(f"{k}, {len(x)}, {x.min():.0f} to {x.max():.0f}, {m:.3f} ({lo:.3f} to {hi:.3f}), {-c / m:+.1f}, within 6 s of the line: {(abs(e) <= 6).sum()} of {len(e)}, others {' '.join(f'{v:+.0f}' for v in e if abs(v) > 6) or 'none'}, gap {np.median(a[:, 2]):.1f} ({a[:, 2].min():.1f} to {a[:, 2].max():.1f}), listens {LISTEN[k]:.1f}, {np.median(a[:, 2]) - LISTEN[k]:+.1f}, period {np.median(a[:, 3]):.5f} ({a[:, 3].min():.5f} to {a[:, 3].max():.5f})")

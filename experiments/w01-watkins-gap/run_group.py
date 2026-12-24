"""Per-group measurement with the v4 separator (outcome-blind). Usage:
run_group.py D out_prefix date tape hum_factor chA chB chC chD
(D holds the channel FLACs named <cut>.flac; one line of groups.txt gives the other arguments.)
Rates: every channel file is read at 40,000 Hz, the channel rate (the catalogue rate except for
84018007-9, whose catalogue rate is the four-channel total; 90039002's 43,900 Hz header is ignored
by construction). Writes out_prefix.json and out_prefix_open.csv (eligible
openings: click-1 time, elapsed to click 9, pace, clean flags; first nine clicks only)."""
import sys, os, json, csv, numpy as np
from statistics import median
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sep as S
for kv in filter(None, os.environ.get('PARAMS', '').split(',')):
    k, v = kv.split('='); setattr(S, k, int(float(v)) if isinstance(getattr(S, k), int) else float(v))

D, out, date, tape, hum = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
paths = [os.path.join(D, rn + '.flac') for rn in sys.argv[6:10]]
X, fs = S.load(paths); n = len(X[0]); dur_min = n / fs / 60
B = [S.band(x) for x in X]
R = S.separate4(B)
times, et, lab = R['times'], R['et'], np.array(R['lab'])
idx = np.where(lab >= 0)[0]; o = idx[np.argsort(et[idx])]
SCALES = {'nominal': 1.0, 's0.926': 1 / 1.08, 's0.97': 0.97, 's1.03': 1.03}
if hum == hum and hum > 0:
    SCALES['hum'] = hum


def summarize(ets, labs, sil, all_et, all_lab):
    tr = S.trains_first9(ets, labs, sil)
    res = dict(trains3=0, rapid=0, rapid_clean=0, reach9=0, elig=0, elig_clean=0, elig_clean_strict=0)
    for s in SCALES: res['elig_' + s] = 0; res['elig_clean_' + s] = 0
    opens = []
    for l, first, r9 in tr:
        if len(first) >= 3: res['trains3'] += 1
        g = list(np.diff(first))
        sp = (first[0] - 0.005, first[-1] + 0.005)
        inside = (all_et >= sp[0]) & (all_et <= sp[1]) & (all_lab != l)
        clean = not (inside & (all_lab >= 0)).any()           # first gate's definition: no other-source click
        strict = not (inside & (all_lab != -2)).any()          # also no unattributed detection (echoes excepted)
        if len(first) >= 5 and median(g) < 0.2:
            res['rapid'] += 1; res['rapid_clean'] += clean
        if not r9:
            continue
        res['reach9'] += 1
        for s, f in SCALES.items():
            if S.opening([x * f for x in g]) is not None:
                res['elig_' + s] += 1; res['elig_clean_' + s] += clean
        p = S.opening(g)
        if p is not None:
            res['elig'] += 1; res['elig_clean'] += clean; res['elig_clean_strict'] += strict
            opens.append(dict(date=date, tape=tape, sil=sil, t1=round(first[0], 4), el9=round(first[8] - first[0], 5), pace=round(p, 5), clean=int(clean), strict=int(strict)))
    return res, opens


resd, opens = {}, []
for sil in (0.6, 0.4, 1.0):
    r, op = summarize(et[o], lab[o], sil, et, lab); resd['sep_sil%.1f' % sil] = r; opens += op
# mono reference (same detector, reference channel only, no separation)
r, _ = summarize(np.sort(times), np.zeros(len(times), int), 0.6, times, np.zeros(len(times), int)); resd['mono_sil0.6'] = r
summary = dict(params=os.environ.get('PARAMS', ''), date=date, tape=tape, files=[os.path.basename(p) for p in paths], fs=fs, dur_min=round(dur_min, 3), hum=hum,
               det_per_channel=R['ndet'], ref=R['ref'], snr=[round(v, 2) for v in R['snr']],
               attributed=round(float(np.mean(lab >= 0)), 3), echo=round(float(np.mean(lab == -2)), 3), unattributed=round(float(np.mean(lab == -1)), 3),
               tracks=int(len(set(lab[lab >= 0]))), **resd)
json.dump(summary, open(out + '.json', 'w'), indent=1)
with open(out + '_open.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['date', 'tape', 'sil', 't1', 'el9', 'pace', 'clean', 'strict']); w.writeheader(); w.writerows(opens)
print(json.dumps({k: summary[k] for k in ('date', 'tape', 'dur_min', 'attributed', 'tracks')}), json.dumps(resd['sep_sil0.6']))

"""Aggregate the per-group outputs per date (outcome-blind quantities only) and project matched
W01 forecasts at click >= 12 with the published S01 Dominica ratio 51/115 (as the first gate).
Usage: aggregate.py runs_dir out.csv [expected_groups]   (stops if the number of group outputs differs)
FOURCH and ALLMIN are constants: per-date catalogue minutes (four-channel cuts, and all cuts) summed
from the catalogue by our scout; the replay does not recompute them. The density lines give the
rate of detections attributed to any source, lambda = reference clicks a minute x attributed share
/ 60, and exp(-lambda x 0.37 s), the share of 0.37 s spans that random placement would leave free."""
import json, glob, csv, os, sys
from collections import defaultdict
R_MATCH12 = 51 / 115
import math
D, OUT = sys.argv[1], sys.argv[2]
NJ = len(glob.glob(os.path.join(D, '*.json')))
if len(sys.argv) > 3 and NJ != int(sys.argv[3]):
    sys.exit(f'{NJ} group outputs in {D}, expected {sys.argv[3]}')
ROLE = {'02-Apr-1990': 'dev', '14-Oct-1990': 'dev(untuned)', '15-Oct-1990': 'score(seen)'}
FOURCH = {'20-Mar-1984': 1.5, '21-Mar-1984': 3.5, '02-Apr-1990': 40.3, '14-Oct-1990': 8.2, '15-Oct-1990': 6.8,
          '19-Oct-1990': 10.8, '22-Oct-1990': 8.2, '27-Apr-1995': 18.7}        # catalogue four-channel minutes
ALLMIN = {'20-Mar-1984': 30.3, '21-Mar-1984': 3.5, '02-Apr-1990': 40.3, '14-Oct-1990': 8.2, '15-Oct-1990': 6.8,
          '19-Oct-1990': 35.1, '22-Oct-1990': 8.2, '27-Apr-1995': 51.9}       # all catalogue minutes per date (incl. single-channel cuts)
agg = defaultdict(lambda: defaultdict(float)); tapes = defaultdict(set)
for f in sorted(glob.glob(os.path.join(D, '*.json'))):
    d = json.load(open(f)); a = agg[d['date']]; tapes[d['date']].add(d['tape'])
    a['groups'] += 1; a['min'] += d['dur_min']; a['clicks_ref'] += d['det_per_channel'][d['ref']]
    a['attr_w'] += d['attributed'] * d['det_per_channel'][d['ref']]; a['unattr_w'] += d['unattributed'] * d['det_per_channel'][d['ref']]
    for sil in ('0.6', '0.4', '1.0'):
        for k, v in d['sep_sil' + sil].items():
            a[sil + '_' + k] += v
    for k, v in d['mono_sil0.6'].items():
        a['mono_' + k] += v
opens = defaultdict(list)
for f in glob.glob(os.path.join(D, '*_open.csv')):
    for r in csv.DictReader(open(f)):
        if r['sil'] == '0.6' and r['clean'] == '1':
            opens[r['date']].append((float(r['el9']), float(r['pace'])))


def peer9(lst):
    if not lst: return ''
    return round(sum(any(j != i and abs(e - e2) <= .1 and abs(p - p2) <= .01 for j, (e2, p2) in enumerate(lst)) for i, (e, p) in enumerate(lst)) / len(lst), 2)


rows = []
for date in sorted(agg, key=lambda s: (s[-4:], s)):
    a = agg[date]; m = a['min']
    hum_e = int(a['0.6_elig_clean_hum']) if a['0.6_elig_hum'] or a['0.6_elig_clean_hum'] else ''
    rows.append(dict(date=date, role=ROLE.get(date, 'score'), tapes='+'.join(sorted(tapes[date])), groups=int(a['groups']), minutes=round(m, 2),
        ref_clicks_per_min=round(a['clicks_ref'] / m, 1), attributed=round(a['attr_w'] / a['clicks_ref'], 3), unattributed=round(a['unattr_w'] / a['clicks_ref'], 3),
        rapid_per_min=round(a['0.6_rapid'] / m, 2), rapid_clean_per_min=round(a['0.6_rapid_clean'] / m, 2),
        reach9=int(a['0.6_reach9']), elig=int(a['0.6_elig']), elig_clean=int(a['0.6_elig_clean']), elig_clean_strict=int(a['0.6_elig_clean_strict']),
        elig_clean_sil04=int(a['0.4_elig_clean']), elig_clean_sil10=int(a['1.0_elig_clean']),
        elig_clean_s0926=int(a['0.6_elig_clean_s0.926']), elig_clean_s097=int(a['0.6_elig_clean_s0.97']), elig_clean_s103=int(a['0.6_elig_clean_s1.03']),
        elig_clean_hum=hum_e, mono_elig=int(a['mono_elig']), peer9_share_clean=peer9(opens[date]),
        proj_matched_clean=round(a['0.6_elig_clean'] * R_MATCH12, 2), proj_matched_any=round(a['0.6_elig'] * R_MATCH12, 2),
        fourch_min_catalogue=FOURCH.get(date, ''), all_min=ALLMIN.get(date, ''),
        proj_clean_if_all_minutes=round(a['0.6_elig_clean'] / m * ALLMIN.get(date, m), 1)))
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
for r in rows:
    lam = r['ref_clicks_per_min'] * r['attributed'] / 60
    print(f"density {r['date']} lambda {lam:.2f}/s free share of a 0.37 s span {math.exp(-lam * 0.37):.3f}"
          f" observed clean/eligible {r['elig_clean']}/{r['elig']}")
sc = [r for r in rows if r['role'].startswith('score')]
tot = sum(r['elig_clean'] for r in sc); d5 = sum(r['elig_clean'] >= 5 for r in sc); d1 = sum(r['elig_clean'] >= 1 for r in sc)
print('SCORING DATES: clean eligible', tot, 'any-overlap eligible', sum(r['elig'] for r in sc), 'strict', sum(r['elig_clean_strict'] for r in sc),
      'dates>=5', d5, 'dates>=1', d1, 'proj matched (clean)', round(tot * R_MATCH12, 1),
      'clean extrapolated to all catalogue minutes at each date\'s own rate', round(sum(r['proj_clean_if_all_minutes'] for r in sc), 1))

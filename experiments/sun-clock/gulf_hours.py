"""Added on 25 December 2026 after the review of T-2808: the Gulf control as counts by labelled hour, for a reader who cannot get the archive.
python3 -I gulf_hours.py INPUTS    # results/gulf_hours.txt. Five-minute pieces with the kind, on the dates that sunclock.py uses. Hours as the table labels them."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sunclock as s

def raw(name, lat, lon, sign, cells, effort, per_hour):
    used = {d for d in s_series(name, lat, lon, sign, cells, effort, per_hour).day}
    n = np.zeros(24, int)
    for (d, c), v in cells.items():
        if d in used: n[c // 4] += v
    return name, len(used), n

s_series, s.to_series = s.to_series, raw
print('Gulf dolphins, table R6.x805.000:0016 (Hildebrand, Frasier and Wiggins 2021, CC0). Ssp: Stenella, Gg: Risso\'s dolphin')
print('series   dates  pieces | hour of the label, 0 to 23')
for name, dates, n in s.gulf(sys.argv[1], {'Ssp': 1, 'Gg': 1}):
    print(f'{name:7s} {dates:6d} {n.sum():7d} | ' + ' '.join(f'{v:d}' for v in n))

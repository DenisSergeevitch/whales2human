"""Move the hourly wind of T-2774 as if the click labels ran HOURS ahead of universal time: the wind of true hour t gets the label t + HOURS.

  python3 -I shift_wind.py WIND NEW_FOLDER HOURS      hours that fall outside the table take the nearest value
"""
import json, os, sys
import numpy as np

src, out, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(out)
for s in 'HZ OC NC BC WC NFC HAT'.split():
    d = json.load(open(f'{src}/{s}.json')); w = d['hourly']['wind_speed_10m']; n = len(w)
    d['hourly']['wind_speed_10m'] = [w[i] for i in np.clip(np.arange(n) - k, 0, n - 1)]
    json.dump(d, open(f'{out}/{s}.json', 'w'))

"""Chosen after the score. Did reading the companion from depth, and not from its clicks, lose the lead? old_dates.py clall.txt

T-1326's own dates and scorer. The companion's clicks are replaced by the stretch of each hunt that the depth rule of shorter_rest.py
calls hunting, taken from the depths listed with the clicks. The listener's rests stay exactly as T-1326 had them."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-wait"))
import companion_wait as w  # noqa: E402

lists = w.read(sys.argv[1])
whales, rest = list(w.stays(lists)), {}


def stretch(t, z, on=200., off=.66):
    first, last = w.hunts(t, z)
    out = []
    for a, b in zip(first, last):
        k = (t >= a) & (t <= b)
        s, d = t[k], z[k]
        out.append(np.arange(s[d >= on][0], s[d >= off * d.max()][-1] + 1))
    return np.concatenate(out)


by_depth = {k: (stretch(*v), None) for k, v in lists.items()}
same = total = 0
for date, i, table in whales:
    a, b = (w.cue(x, date, i, table[0, :, None], 0)[:, 0] for x in (lists, by_depth))
    ok = np.isfinite(a) & np.isfinite(b)
    same, total = same + (a[ok] == b[ok]).sum(), total + ok.sum()
print(f"rests whose cue is clear both ways {total}, the same cue in {same}")
for name, x in (("companion read from its clicks, as T-1326", lists), ("companion read by the depth rule used here", by_depth)):
    found = w.both(x, whales, w.true_clock, np.random.default_rng(2), 8000)
    value, chance, own, clocks = w.verdict(found)
    print(f"  {name:44s} share {value:.2f}, chance {chance:.2f}, p {own:.4f} / {clocks:.4f}, minutes"
          + " {:+.1f} ({:+.1f} to {:+.1f})".format(*w.minutes(x, whales, w.true_clock, found)), flush=True)

# A one-sample channel change can trigger the residual veto on one donor

An exact stereo copy added to a surviving solo caused **no new residual
rejections** on the [copy grid](id-bandcopy.md). Changing the right
copy by one additional sample (8.33 µs) did, even when the copy was
later and weaker. A residual veto on this recording cannot establish
that the mixture contains two different donors.

## Later, weaker copies

All 45 donor folds at +0.5 or +1 ms and −12 or −6 dB give 180 cases
per row. Existing M1 refusals remain withheld. New losses count only
copy offers rejected by the residual check whose underlying solo
also passed that check.

| Donor | Extra right shift | M1 holds | M1 offers | Vetoed | Retained | New losses | Affected donors with new losses |
|---|---:|---:|---:|---:|---:|---:|---:|
| W |0|0|180|0|180|0|0|
| W |−1|0|180|10|170|10|5|
| W |+1|0|180|47|133|47|5|
| O |0|60|120|20|100|0|0|
| O |−1|55|125|70|55|50|4|
| O |+1|60|120|90|30|70|5|

For the **30 folds with both original solos correct**, all six copy
arms and the original two-donor sums issued in all 120 later, weaker
settings before the residual veto. The veto removed **117/120** of
the two-donor offers. It removed 0, 10 and 32 W copies and 20, 70
and 90 O copies at extra offsets 0, −1 and +1 respectively. The
two-donor comparison always scales O relative to W. The copy arms
scale the repeat relative to its own unshifted donor.

## Original solos and reuse

In the unmodified recordings W retained 45/45 issued decisions
and O retained 25/30, with 15 further O holds before the veto.
All five losses were the same O click 10 repeated against different
held-out W clicks. This is one lost donor among 11 originally
answered donors, out of 14 tested. The same click supplies every
one of the 20 unperturbed O-copy vetoes above. When O10 is left
out of calibration the limit drops from 3.2935% to 2.6635%.
Removing O10 folds from the comparison also removes all ten new
later-weaker W losses at −1. At +1, 37–42 new W losses remain after
each donor omission. O new losses range from 30–50 at −1 and
50–70 at +1. These are omissions of scored folds with thresholds
held fixed. See [all omissions](id-bandcopy-residual-omissions.csv).

Across all 25 gain and offset settings, exact copies lose 0/1,125 W
and 95/780 O offers. All 95 repeat the O10 solo failure. With −1
and +1 respectively, W loses 157/486 and 215/522, O loses 255/380
and 175/340. The original two-donor gate removes 763/809. The
[grid](id-bandcopy-residual-grid.csv) also gives the intersections
where both constructions issued before the veto. These dependent
counts reflect chosen settings on two clips on March 2, 2015.
They cannot estimate real echo behavior or identify an emitter.

## Replay

[Plan](id-bandcopy-residual-plan.md) · [Code](id_bandcopy_residual.py).
Supply the [copy inputs](id-bandcopy.md) and the frozen
[residual tables](https://github.com/alitsvin/whales2human/blob/cfe8b258e9bcc075a4d272b3d50ce49a56e2aef0/experiments/id-bandnull-residual.md)
from cfe8b258e in the second argument. In a combined checkout use
Python with NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_residual.py ../inputs experiments
```

The replay checks original table digests, all solo and two-donor
scores, each held-out maximum over 12 clicks, M1 decisions and
all 6,750 copy scores using explicit interpolation and a second
least-squares calculation. The limits and M1 decisions stay frozen.
Credit to @egbred for M1, the Dominica Sperm Whale Project,
Paradise et al. ([S07](../SOURCES.md#s07-wham-clips)) and Assayag et al.
([S19A](../SOURCES.md#s19a-retagged-deployment)). Exploratory T-2538
control by @alitsvin with Codex.

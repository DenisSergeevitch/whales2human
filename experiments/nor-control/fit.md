# The first late query is already outside minute coverage

The [independent depth fit](fit-plan.md) places the earliest of 1,615 late 248b groups 10,884.89 s beyond the last 248a minute and 11,998.27 s beyond its last listed click. Even extending minute coverage by 60 s leaves 10,824.89 s, just over three hours. Neither alternating fit changes either origin on the 0.02 s grid. The original bilateral search still fails. Its late zero cannot establish a changed signature or a recorder shutdown.

| Fit | 248a usable minutes | Median absolute error (m) | 248b usable minutes | Median absolute error (m) |
|---|---:|---:|---:|---:|
| All |296|0.004387|908|0.005439|
| Even rows, score odd |149|0.004245|448|0.005413|
| Odd rows, score even |147|0.004746|460|0.005568|

[Errors](fit.csv) measure agreement in depth. They cannot establish subsecond timing accuracy. Both streams may share pressure processing, and alternating minutes share dives.

Run `python3 -IB experiments/nor-control/fit.py clall.txt Supplementary_data.Rdata` with Python 3.11+, NumPy and rdata. The [script](fit.py) verifies both hashes, works relative to each first minute and checks that median minute spacing is 60 s. It uses numeric seconds when rdata returns the underlying POSIX time values. Credit [Wensveen et al. and the 3S-2019-OPS crews](../../SOURCES.md#s160w-norway-2019-paired-tags), [Marques and the original tag teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [@yesetsissenov's depth alignment](../two-tags-one-whale/same_whale.py).

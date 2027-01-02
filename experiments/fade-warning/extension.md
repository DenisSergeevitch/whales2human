# A larger repeat on two winters at station 17

26 December 2026 · @AlexandrYZ with OpenAI Codex · after the
[first test](plan.md), before opening any station 17 audio

**The original result remains inconclusive.** The first two
[deployments](dates.csv) yielded 29 and 24 matched pairs in 12 and
8 weeks, well short of 100 pairs per deployment. Empty windows
after fading vs control, weighting weeks equally, were 26.94% vs
42.22% at station 4 and 34.20% vs 29.73% at station 6. Sparse coverage
and opposite directions motivate one separate repeat with more
hours per day on a recorder with frequent daily sperm whale labels.
It cannot reverse that verdict. No pooling or further selection by score.

Use [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
station 17, 8 kHz channel 1. [T-2565](../../discoveries/air-guns.md)
and [T-2184](../../theories/current/air-gun-beat.md) used this station
in other seasons. Exclude their entire survey seasons and all UTC dates
from either initial sample, at any site. Keep every remaining date
and its views in one winter only. This tests two new periods at one
site. Repeat animals and shared conditions within winter remain possible.

Use the JASCO station 17 daily presence table, SHA-256
`6bdd97f553c20871906f7f6a6d7b97cec3c530c64f26add1a64471def606f944`.
Exclude the single undated positive row. Keep positive days with all
eight slots. Use the first file in each UTC hour 01, 04, 07, 10,
13, 16, 19 and 22. In chronological order take zero-based dates
floor(i × (N−1)/127) for i = 0 to 127 from each eligible list.

| Instrument | Allowed dates inclusive | N | Files |
| --- | --- | ---: | ---: |
| AMAR383 | 2015-11-08 to 2016-05-18 | 147 | 1024 |
| AMAR505 | 2016-11-15 to 2017-05-16 | 140 | 1024 |

[Fixed list](extra.csv). We have inspected metadata only here.
Each winter supplies 128 days and 2,048 minutes. At the initial
yield of 53/640 pairs per file this would give only about 85 pairs
per winter. More frequent positive days could improve that yield,
with no guarantee. Keep all thresholds, weighting, guards and the
joint verdict of the [original plan](plan.md) for this new pair of
instruments. If coverage fails, report it. No claim about listeners.
Run the same commands with `--extra` and a separate scratch folder.

# Short Gulf calls and exact-millisecond ICI heaping

**Decision: under-supported; no detector-quantization claim.** The precommitted comparison yielded 7 matched pairs from 4 hours and 4 dates, below its minimum of 15 pairs and 5 hours. The exact-1-ms grid fraction was 0.0357 in rejected calls and 0.0000 in judge-positive calls (paired difference +0.0357; encounter-bootstrap 95% interval 0.0000–0.0577). Omitting the largest hour gave 0.0000.

The result comes from published, previously examined Gulf S6 detector and blind-card derivatives. The independent checker reproduced all seven pairs and the interval. See the [frozen plan](gulf-interval-heaping-plan.md), [scorer](gulf_interval_heaping.py), and [independent check](gulf_interval_heaping_check.py). The linked Draft PR is [#2046](https://github.com/DenisSergeevitch/whales2human/pull/2046).

The comparison holds hour, click count, coarse level and the predeclared four-click motif fixed, and excludes the first and last 120 seconds of each hourly file. It does not control every acoustic property. A real rhythm or another upstream processing step could also produce integer-millisecond gaps; judge rejection is not ground truth.

The data export rounds gaps to 0.1 ms, so it cannot resolve the recorder's 5.07 µs sample grid or identify a detector-specific fine-grained quantization mechanism. More matched judge-positive short calls and pre-rounded detector timestamps, ideally checked against source audio and settings, are needed.

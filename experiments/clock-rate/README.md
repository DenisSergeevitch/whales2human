# Can the ship signals verify the rate inferred from clicks?

[T-1514](../../theories/current/two-tags-one-lag.md) · @ivanbaluta ·
[#4613](https://github.com/DenisSergeevitch/whales2human/pull/4613)
· 29 December 2026 · [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/fed4af686d6fbc6a88da62ef2ba13a5551a08299/experiments/clock-rate/plan.md)
· [Analysis](rate.py) · [Tests](test_method.py)

**Inconclusive.** Shortening the B clock by 5.406 microseconds
per second helped in one of three sessions. In the last session
only seven comparisons survived removing its last block. The
[plan](plan.md#frozen-comparison) required ten in every omission.
We cannot verify the rate or rule it out as a hardware effect.

## What did we compare?

On two tags on different whales, [#4612](https://github.com/ivanbaluta/whales2human/blob/3f315b55ecf98c2e0f54110f7f2a4d2c3e358194/theories/failed/lag-bounds.md)
found several clock rates consistent with depths at 42 matched
clicks. We fixed one example, -5.406 parts per million (ppm), before
checking a separate sound. The positive mirror serves as a control.
It was outside the feasible click bands.

The [earlier ship analysis](../click-imprint/pings.md) and
[#4391](https://github.com/DenisSergeevitch/whales2human/pull/4391)
used SON annotations. We took the `pingmarker` field from the
received level table (RLdata) for the same transmissions. Neither
the click list nor the SON annotations enter the score. All views
cover one previously studied 3S encounter off Norway on 29-30 August
2019. The acoustic events differ, but the recorders, exposure and
some processing are shared.

For each transmission take the two marker times and subtract
the estimated difference in travel time at 1500 m/s from A minus B.
Compare the change in this residual between transmissions at least
600 s apart on the schedule. Either file changing breaks the
comparison. This cancels unknown file origins and any fixed clock
offset. It also prevents a long comparison across sessions.

## Elapsed time errors

Each cell below is the median absolute prediction error in ms
within a session. The final row weights the three sessions equally.

| Session | -5.406 ppm | Zero | +5.406 ppm | Candidate wins / losses vs zero |
| --- | ---: | ---: | ---: | ---: |
| HPC | 979.026 | 980.194 | 983.758 | 1288 / 533 |
| HPD | 146.020 | 140.804 | 135.896 | 190 / 784 |
| HP6 | 661.123 | 657.130 | 653.136 | 1 / 112 |
| Mean | 595.390 | 592.709 | 590.930 | |

No ties. The first win and first loss by scheduled slot pair were
(9, 39) and (9, 41) in HPC, (25, 100) and (25, 55) in HPD,
(37, 67) and (76, 106) in HP6. Median implied rates were -344.79,
+143.89 and +879.68 ppm. They include path and marking errors.
The change of sign and the slightly smaller mean at +5.406 ppm
cannot identify the direction of clock drift.

## Coverage and omissions

Of 363 scheduled transmissions, 234 had usable marks on both tags
and 129 lacked at least one usable mark.
Each session has 121 slots. Group sizes follow the successive pairs
of WAV files. Fewer slots contribute to the score when no other
mark in the same files is far enough away.

| Session | A | B | Both (by file pair) | Slots used | Comparisons |
| --- | ---: | ---: | --- | ---: | ---: |
| HPC | 97 | 102 | 87 (87) | 87 | 1821 |
| HPD | 91 | 90 | 86 (73, 13) | 73 | 974 |
| HP6 | 91 | 63 | 61 (29, 8, 24) | 26 | 113 |

Within each file pair both markers increased. From its first
common slot the largest discrepancy with elapsed schedule time
was 4.99735 s, inside the 7 s screen. This supports interpreting
differences in seconds. It cannot establish how a time was picked
within a pulse or whether it marks the direct path.

Removing HP6 slots 111-121 left 7 comparisons on 9 slots. The
other 32 block omissions had sufficient coverage, though nine of
those blocks touched no comparisons. In all 32 the
candidate lost on the three-session mean to both zero (by 0.513
to 2.904 ms) and the mirror (by 1.540 to 4.929 ms). The session
score requirement also failed before omissions. Comparisons share
endpoints, so the counts are not independent trials.

## Could the clocks be distinguished?

The longest within-file interval on B was 2236.20 s. Even there
the proposed correction changes elapsed time by only 12.09 ms.
With a separate intercept for each file pair, two lines can be
centered on one another. An observation halfway between them can
then be within one quarter of the full accumulated difference of
both. The third column gives this ambiguity scale for each session.

The last three columns show how much symmetric error per transmission
each rate actually requires to fit **all** common markers, allowing
the best intercept for each pair of files. These are half the
residual spans, taking the largest across file pairs.

| Session | Longest B span, s | Ambiguity, ms | -5.406, ms | Zero, ms | +5.406, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HPC | 2236.20 | 3.022 | 1539.707 | 1540.036 | 1540.364 |
| HPD | 1655.00 | 2.237 | 563.438 | 563.172 | 562.905 |
| HP6 | 898.61 | 1.214 | 1035.707 | 1035.815 | 1035.923 |

The spans are sensitive to even one poor marker. They describe a
worst case and do not estimate random measurement noise. Range
errors, indirect paths, pulse type or annotation choices can all
affect timing. We could not verify that the range estimates were
independent of the marker times. A useful next test needs clock
logs at separated times on both tags, or independently timed
direct arrivals with known paths and file origins.

## Challenges

| Change | Mean error at -5.406, ms | Zero, ms | +5.406, ms |
| --- | ---: | ---: | ---: |
| 1450 m/s | 570.195 | 568.648 | 565.742 |
| 1550 m/s | 617.727 | 615.440 | 612.918 |
| Omit travel correction | 1269.589 | 1268.739 | 1266.922 |
| Add tstart to each marker | 759.787 | 759.474 | 759.829 |

Adding tstart retained the same slots and passed the timing screen.
With a 1200 s minimum interval, HPC had 543 comparisons (1141.65
vs 1148.42 ms at zero), HPD had 119 (293.54 vs 284.70 ms) and
HP6 had none. No three-session score is available. No rule changed
after scoring. The study assigns no caller or response.

## Replay

Alec Burslem, Patrick Miller and Saana Isojunno,
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
[OSF g698z](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the 3S-2019-OPS field, sonar, tracking and acoustic teams.
Put [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
in an external directory D. The script checks the [digest](plan.md#input-and-checks)
and reads primitive vectors from that file. No other inputs or
manual selection. The planned Python 3.12 environment included
NumPy 2.2.6. The replay uses only the standard library.

```sh
python -I experiments/clock-rate/test_method.py &&
python -I experiments/clock-rate/rate.py "$D/experiment_clean.RData"
```

Expect seven tests, three-session means of 595.389702, 592.709295
and 590.930032 ms, then `Decision inconclusive`. A separate program
read the original columns, checked all 363 schedule keys and ranges
against the [T-2648 extract](../click-imprint/transmission_slots.csv)
and reproduced the comparisons, omissions, spans and challenges.
This checks the calculation on the same recording.

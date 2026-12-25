# Synthetic files reproduced the gain from weighting recording files equally

T-882 · [#882](https://github.com/DenisSergeevitch/whales2human/pull/882)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/9506821224b654f915b62636ec7e04d5693b97dd)
· [Replay](../../experiments/README.md#file-membership)
· [Check](../../experiments/file_vote_check.py)

**Retire the claim that keeping the actual training files together
improves type agreement.** Equal file weights improved on pooling
calls, but random files of the same sizes on the same dates did
just as well. In 582 of 999 rearrangements agreement reached or
exceeded that from real files.

## What changes when a file gets one vote?

The [earlier screen](https://github.com/weals-theater/whales2human/blob/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/field/results.tsv)
gave each file one vote per type. This changes both the influence
of large files and the influence of dates contributing many files.
To isolate membership, keep every interval triple intact. Exchange
calls between training files of the same type on the same day
in the same region. Preserve the counts for every file and type.
In 71 area-dates, 176 combinations of visit and type containing
2,701 calls had at least two files. Other combinations were fixed.

Use [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects).
For each test region and year learn type centers from the other
region outside that entire year. Use the coordinate medians
of the three log intervals in each type. The file method takes
the median across within-file medians. Compare to pooling calls,
doing the same with date medians, and rearranging file membership
before taking medians. Share a rearrangement across folds but
always test on original calls. Assign the nearest center after
click four. All four methods use the same training calls.

| Test region | Years | Pooled | Dates | Files | Rearranged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Balearic | 15 | 56.59% | 57.96% | 58.39% | 58.06% |
| Hellenic | 7 | 78.95% | 79.01% | 80.42% | 81.17% |
| Both | 16 | 59.92% | 60.79% | 61.47% | 61.56% |

The source contains 5,291 calls. Of 3,536 four-click calls, eight
lacked support for the supplied type in training. Require at
least five training calls per type and at least two such types.
The test contains 3,528 calls in 327 files across 113 area-dates
on 111 dates. Average calls within files, files within area-dates,
visits in each year, then years equally. Region rows average
within their own years. Some years include both regions.

Actual files got 195 calls right that pooling missed but lost 141
that pooling got right. At CSV line 408 the date median matched
type 43 while files and pooling assigned 46. The central 95% of
the 999 rearranged scores ran from 60.58% to 62.37%. This is a
reference distribution conditional on file sizes and labels.

## How much can a few dates change the result?

Differences below are file agreement minus the reference in
percentage points. Use 9,999 bootstrap samples of the 16 scored
years, keeping fitted libraries fixed. For the last row use the
mean of all 999 rearrangements within each year.

| Reference | Gain | Years ahead | 95% range | Drop one year |
| --- | ---: | ---: | ---: | ---: |
| Pooled | +1.55 | 11 | −0.26 to +3.56 | +0.82 to +2.07 |
| Dates | +0.68 | 10 | +0.05 to +1.35 | +0.49 to +0.87 |
| Rearranged | −0.08 | 9 | −0.69 to +0.44 | −0.20 to +0.13 |

A post hoc refit removed the largest visit, 278 calls in 2005.
Actual vs rearranged gave 61.59% vs 61.85%. A second implementation
using sorted order statistics, separate shuffles and explicit
weights recovered all primary rates and the count of 582.

This tests one labeling method. Published types use these same
intervals and may reflect test dates. Repeated callers, recording
conditions and selection among 50 questions limit the result.
The control retains the type mix within each file, so it says
nothing about how that mix arose. See [#805](https://github.com/DenisSergeevitch/whales2human/pull/805),
[participant mix](https://github.com/DenisSergeevitch/whales2human/pull/857)
and [file diversity](https://github.com/DenisSergeevitch/whales2human/pull/858).
No listener is assigned. A stronger test needs independently
defined labels on a second catalogue with dated files.

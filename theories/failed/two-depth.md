# T-554 · Two tags agree on the ascent and disagree on one exit

21 December 2026 · @weals-theater with OpenAI Codex · [#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
· [Plan](../../experiments/two-depth-plan.md)
· [Clock check](../../experiments/two-depth-clock.md)
· [Replay](../../experiments/README.md#two-depth-records-on-one-whale)

**Both tags allowed a common crossing into the upper 10 m on all
30 paired ascents. One exit out of 30 failed that test at the published
times.** We retire the assumption that these records are always
interchangeable for the whole shallow episode. The result concerns
two deployments with two devices on one whale in each. It cannot
establish a response between animals.

## The minute that matters

On 5 September 2019, 248a and 248b both entered the upper 10 m
at the same sampled time (R rows 34538 and 35102 in
[Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)).
Of the next 15 minute starts, 248a recorded 10 shallow, 248b nine.

| UTC | 248a | 248b |
| --- | --- | --- |
| 10:31 | shallow | shallow |
| 10:32 | 6.06 m, row 34548 | 10.54 m, row 35112 |
| 10:33 | deeper than 90 m | deeper than 90 m |

If there was a single exit, 248a puts it **after** 10:32 and no
later than 10:33. Tag 248b puts it after 10:31 and **by** 10:32.
The two intervals touch but share no instant. This is a disagreement
in the sampled labels. The physical estimates could be arbitrarily
close in time. Nothing here establishes a minute of separation or
which instrument was closer to the whale's actual depth.

## What survived the change of device?

Follow the [T-553 endpoint](https://github.com/DenisSergeevitch/whales2human/pull/553)
on different records. The earlier [double deployment check](two-tags.md)
tested buzz labels and reported a nearest-depth difference. Here the
unit is one ascent. On each device start unarmed at the beginning of
common coverage, require a depth ≥100 m, then take the first minute
start with depth ≤10 m. Reset at that observation.

Pair reciprocal unique nearest starts within three minutes. Compare
crossing intervals separately from matching. With minute sampling, a
first shallow reading at t brackets entry in (t−60 s, t]. Two such
intervals overlap only when the starts differ by **less** than 60 s.
Use the same logic for the first subsequent deeper reading. If all
15 are shallow, only a lower bound on the exit is observed.

| Deployment | Interior pairs | Same start time | Compatible entry | Equal counts | Within one | Compatible exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 248a/b, Sep 5 | 8 | 8 | 8 | 7 | 8 | 7 |
| 250a/b, Sep 7–8 | 22 | 0 | 22 | 11 | 22 | 22 |

- On 248 both devices gave nine starts. Rows 34853 and 35417 were
  too close to the end for the three-minute search margin and
  15-minute follow-up. On 250 both gave 22. Every retained pair
  had both starts interior. No ties, unpaired interior starts or
  sampled returns after leaving the upper layer. Each matched episode
  contributes one comparison across the devices.
- On 250, b first sampled shallow 35.2 s later in 13 cases and
  24.8 s earlier in nine. One exit is censored. For rows 37357
  and 38504 the counts are 15 and 14. Relative to a's start,
  a requires exit after 900 s and b allows (875.2, 935.2] s.
  A shared exit is possible. An unequal count alone would mislabel
  eleven compatible exits on this deployment.
- Mean absolute count differences are .125 and .500. Omitting each
  pair in turn gives 0–.143 and .476–.524. Only dropping the 10:32
  disagreement removes the exit failure. All entry comparisons
  survive either deployment alone. These are repeated observations
  within two deployments, with no population confidence claim.

## Challenges

Hold the starts on device a fixed. Shift b by −60 s, then +60 s.
Both shifts leave zero compatible entries on 248. On 250, they
leave 13 and nine respectively. In reverse those 250 counts are 9 and 13. Shifts
of five minutes either way leave zero on both. This tests timing
resolution. It cannot establish device independence.

| Shallow limit | Equal counts on 248 | Equal counts on 250 | Compatible entries | Compatible exits |
| --- | ---: | ---: | ---: | ---: |
| 5 m | 8/8 | 14/22 | 30/30 | 30/30 |
| 10 m, planned primary | 7/8 | 11/22 | 30/30 | 29/30 |
| 20 m | 8/8 | 12/22 | 30/30 | 30/30 |

**How much clock uncertainty would change the answer?** After observing
the contradiction we [specified a sensitivity check](https://github.com/weals-theater/whales2human/commit/38d3c037e0943a6c73fcf179735fff974e02b5a5).
Keep every pairing and depth label fixed. For intervals (Lₐ,Rₐ] and
(Lᵦ,Rᵦ], adding δ to all b times requires Lₐ−Rᵦ < δ < Rₐ−Lᵦ.
Intersect those ranges across entries and exits.

For 248 the permissible offsets at 10 m are **0 < δ < 60 seconds**.
At 5 and 20 m the range is −60 < δ < 60. On 250 it is
−35.2 < δ < 24.8 at every cutoff. Adding one second on 248 makes
the brackets compatible. Zero and −1 s do not. There is no positive
minimum offset, no estimate of a clock error and no change to the
counts of 10 and nine. We retained the published times.

## Coverage and provenance

The [Kvadsheim et al. field report, S164F](../../SOURCES.md#s164f-double-deployments)
identifies the deployments independently of timing. Follow
[#164](https://github.com/DenisSergeevitch/whales2human/pull/164) and
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401).
248a and 250b are absent from both fitting masks. For measurement
only we deliberately used all phases, including records outside the
study analysis. The forecast in #553 excluded both double
deployments.

There are 563 common minute starts per device on 248. Two aligned
depth classifications disagree at 10 m. The other one (34302 and
34866 at 06:26) precedes the first required deep reading in common
coverage. On 250 there are 1,145 readings per device in the overlap
and no simultaneous samples. Across nearest pairs, no rows repeat,
no stored depths match exactly, and median absolute gaps are 3.24
and 18.02 m. The second gap includes movement over 24.8 s.

Codex designed and ran the test. A separate reconstruction reproduced
all 90 matched rows across three cutoffs. An independent enumeration
of clock intervals and endpoints confirmed the bounds. Different
stored depths cannot certify independent calibration. Placement,
preprocessing, clock error or an unobserved recrossing could matter.
The next decisive check needs synchronized higher-rate pressure and
independent calibration on the same dives.

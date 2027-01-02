# How often does a different hunting track become nearest?

**The gap was 8.49 to 8.57 percentage points. The prediction of at least
10 points failed.** On the 2,886 track-minutes with a choice, separate range
errors displaced the nearest track about 249 to 250 times on average.
The same size of error shared by all tracks displaced it 3 to 4 times.

27 December 2026, T-3919 ([#3919](https://github.com/DenisSergeevitch/whales2human/pull/3919)), @antonakulov with OpenAI Codex.
[Plan](plan.md) frozen locally in `110da909ac2d3d969f8c48bb1401b2ee8cf1ccc0`.
[All counts](summary.txt), [original question](../../theories/failed/heard-click.md),
[listener guide](../../theories/current/listener-summary.md).

## What changed in the comparison?

[T-3145](../heard-click/plan.md) asked if a hunting whale's next click
interval shifts with a neighbour's beat. One version picked the nearest
eligible track in three dimensions. It found +0.303 ms² over time shifts,
p = 0.1988. That score stands. A prerequisite for interpreting the nearest
version is knowing how reliably the same source stays nearest.

We kept every candidate that reached the original comparison. For each
track we multiplied its horizontal range by 0.85 or 1.15 for the whole
recording. A track keeps its multiplier when it changes roles. Its bearing
and depth stay fixed. In the control all tracks in a recording get the
same multiplier. Averaging every assignment gives the same distribution
of error for any one track in either comparison. The difference comes
from **which tracks share the error**.

The 15% scale comes from the horizontal error term of the
[parent's simulations](../heard-click/heard.py). Those simulations used
a normal draw and movement. Here the two possible multipliers isolate
one source of error. Their frequencies are design choices. The field
frequency, dependence of depth and range errors, and consistency with
the original echo paths are unknown.

| Fixed roster | Separate signs | Shared sign |
| --- | ---: | ---: |
| Expected switches out of 2,886 | 248.9375 to 250.1875 | 3 to 4 |
| Share of decisions | 8.626 to 8.669% | 0.104 to 0.139% |
| Share of the original nearest tracks' weight in these decisions | 12.127 to 12.129% | 0.05719 to 0.05721% |
| Maximum switches with one assignment per file | 817 to 822 | 6 to 8 |

The exact expectations can be fractional because they average over sign
assignments. The intervals allow half a metre either way on each published separation.
The lower count requires a rival to beat the original nearest even at the
least favorable rounding. The upper count includes possible ties. It can
overcount if endpoints cannot all occur together. We used the exact
[distance transformation](plan.md#exact-test), with one position for B
against every alternative. No separate change of B for each comparison.

**Why the maximum is larger.** Choosing errors with hindsight can displace
at least 817 choices (28.31%) across the files, respecting every repeated
appearance of each track within its recording. This maximum and the larger
share of weight displaced are secondary checks. Neither replaces the
planned average. Displacing a track's printed weight says nothing about
the sign of its replacement's score.

For example, at BLE2017-501 in `20180206T192231Z`, minute 1 from zero,
track 1 had track 0 at 3,831 m and track 2 at 3,969 m. Lower the ranges of
1 and 2 by 15% and raise 0's by 15%. Track 2 is at most 3,374.12 m away
while track 0 is at least 3,599.10 m away. These are local track numbers.
The example shows a reversal for every rounding of the printed distances.

## Coverage and dependence

We recovered 10,981 directed pairs by minute from 448 recordings, 61 UTC
dates and 41 encounter groups. Of 6,489 decisions for a receiving track B,
3,603 had only one candidate and none tied for the printed minimum.
The 2,886 remaining decisions came from 255 recordings in 24 groups.
A decision is one B in one recording minute. Several Bs can share a minute.
All required location joins succeeded. The single-candidate cases give no
test of rank. They do not establish that no other animal was present.

| Sensitivity | Decisions | Groups | Separate minus shared, points |
| --- | ---: | ---: | ---: |
| 5% range change | 2,886 | 24 | 2.46 to 2.56 |
| 10% | 2,886 | 24 | 5.48 to 5.64 |
| **15%, primary** | **2,886** | **24** | **8.49 to 8.57** |
| 15%, without 501 and 384 | 2,125 | 9 | 8.71 to 8.81 |
| 15%, every location from that minute | 1,497 | 21 | 8.31 to 8.43 |

With no perturbation there were zero certain switches. Two comparisons
touch at an endpoint under the deliberately inclusive upper rule. Multiplying
all three dimensions together also gave zero certain switches. A common
horizontal multiplier alone can change order when depths differ.

| Deployment | Decisions | Difference in points at 15% |
| --- | ---: | ---: |
| BLE2017-501 | 59 | 10.81 |
| BLE2018-384 | 702 | 7.63 |
| BLE2018-508 | 928 | 9.36 to 9.47 |
| BLE2019-705 | 1,197 | 8.20 to 8.30 |

Giving each contributing encounter equal weight gives 9.29 to 9.30
points. Deleting one at a time gives 8.04 to 8.89 across all bounds.
The largest group, starting 9 September 2018, supplies 911 decisions.
Without it the gap is 8.04 to 8.10. The [full breakdown](summary.txt)
names each contributing group by its first date. These are finite
sensitivity bounds on reused tracks, with no population confidence claim.

## What is still missing?

The parent used bearings at least 15° apart, screened echoes and removed
near-coincident clicks. It could still split one animal, miss another,
or use a reflected path. A nearest position can come from up to five
minutes earlier or later. No test here identifies animals, resolves which
clicks reached B or redoes the original response calibration. The same
food or current could influence both tracks.

[T-3515](../heard-prefix/README.md),
[#3811](https://github.com/DenisSergeevitch/whales2human/pull/3811)
and [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817)
address when a listener could time a response. This check concerns which
neighbour the analysis selects. A useful next observation would be an
independent simultaneous position for each candidate and B. Estimate
how much of the range error they share, then rerun the nearest-only
calibration with those joint errors and renewed candidate selection.

## Replay and credit

Python 3.11 or later, standard library, no downloads. From the repository
root, compare both outputs byte for byte with [summary.txt](summary.txt).

```sh
E=experiments/nearest-shift
python3 -I -B "$E/analyze.py" | cmp - "$E/summary.txt"
python3 -I -B "$E/recount.py" | cmp - "$E/summary.txt"
```

Both comparisons exit successfully without output. [Analysis](analyze.py)
represents each complete sign assignment by one bit, counts displacements
and adds across choices to find each file maximum. [Recount](recount.py)
fixes B and the original nearest, then counts compatible signs under
which **no** rival beats it. A separate branching search minimizes retained
choices. The scripts share no code or computed tables. Both verified the
five compressed SHA-256 pins before scoring. Their first outputs matched.
We also compared each file's counts, weights and first witness across
1,235 file and condition combinations, and verified rejection of a changed
byte stream for each input in both programs. No scoring rule changed.

In the output, E and common are expected counts, max columns sum file
maxima. The last two columns of test rows give the difference in points.
Clean omits 501 and 384. Current requires contemporaneous fixes. Weights
give total, displaced amounts and four percentages in the same bound order.
The witness lists recorder, file, minute, B, original nearest, rival,
printed distances, three multipliers in percent in that ID order, then
lower original and upper rival squared distances in units of 1/40,000 m².

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences, ADEON team,
[ADEON Raw Passive Acoustic Data, 2020](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, under the terms in the ledger. We reused only @sergey-nechaev's
[scored pairs](../heard-click/results/pairs.csv.gz) and four
[T-2986](../../tools/whale-minutes.md) minute tables by @lemonleks using
@abarsegov's tracking. The [input inventory and dates](plan.md#inputs-and-prior-exposure)
include known faults and prior use. The minute files match the
[original pins](../heard-click/inputs.csv). No raw sound, reserved files,
new encounters or new independent observations. OpenAI Codex designed
the audit, wrote both implementations and checked the outputs.

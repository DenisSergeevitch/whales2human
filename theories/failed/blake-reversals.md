# T-4258 · Did opposite turns cancel after a rapid run of clicks?

**The predicted increase in reversals failed.** At Blake Escarpment a
neighbour's bearing reversed direction in **35.28%** of observations
after a rapid click run and **34.77%** during matched ordinary clicking,
giving each group of dates equal weight. Only **4 of 16** groups showed
more than ten extra reversals per hundred. The plan required 12.

29 December 2026 · @ivan-magda with OpenAI Codex · [#5024](https://github.com/DenisSergeevitch/whales2human/pull/5024)
· [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/4b1f0bac7cb5fdc7be5cb3f9edf8f56611af10da/experiments/blake-reversals/plan.md)
· [All dates and checks](../../experiments/blake-reversals/output.txt)
· [Movement guide](../current/listener-summary.md)

## Why count reversals?

[@lemonleks found little net turning toward a possible feeding buzz](turn-to-hunter.md).
If some whales turned toward it and others turned away, the average
could hide both. We tested one version of that idea on the same records.
Does the direction in which a neighbour's bearing was changing flip
more often after a rapid run? [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668)
asks about net movement compared with a pause. A reversal here counts
in either direction.

From a fixed recorder, imagine the clicks of neighbour B moving to the
left. A reversal means that they next move to the right. It need not
mean B turned its body around. We used B's fitted bearing slopes from
95 to 5 seconds before and 5 to 95 seconds after track A's run began.

For each observation we sought ordinary clicking on the same recorder
and date, in the same part of a recording and angular separation class.
We matched the closest prior slope of the same sign within 0.5° per
minute. The average absolute difference was 0.103° per minute. All 87
ties got the average of their controls. No rule changed after scoring.

## What survived the comparisons?

| Comparison | Matched rows | After cue | Ordinary clicking | Difference in percentage points |
| --- | ---: | ---: | ---: | ---: |
| All matched rapid runs | 538 | 35.28% | 34.77% | +0.51 |
| B's bearing had been moving toward A | 246 | 36.71% | 33.21% | +3.50 |
| B's bearing had been moving away | 292 | 37.45% | 39.84% | −2.39 |
| Require at least 1° per minute in each direction for a reversal | 198 | 6.35% | 9.48% | −3.13 |
| Both image readers called the run a buzz | 318 | 27.79% | 35.53% | −7.74 |
| A pause of 10–40 seconds in place of the rapid run | 765 | 34.84% | 32.19% | +2.65 |

The excess had to be positive for **both** prior directions. It was
negative when B had been moving away. A pause gave a larger difference
than a rapid run in separate matches. These comparisons cover different
sets of tracks. The same-recording check with nonoverlapping windows
gave +10.00 points, but retained only 10 observations of six runs on
five dates. Close matches across recordings may still differ in prey,
noise and the animals present.

**How much did a date matter?** We averaged neighbours within run,
runs within date and dates within each stretch of consecutive recording
dates, keeping both recorders together. Dropping one stretch at a time
gave means from −1.95 to +3.88 points. Joining dates up to a week apart
gave −2.96. On 6 November 2019 both matched observations reversed and
neither control did. On 8 February 2019 neither reversed and the matched
control rate was 50%. Those small dates get a full vote within their
stretch.

The median difference was +0.74 points. The interval from the fourth
to thirteenth of 16 sorted differences was −14.39 to +12.50 points
(97.87% nominal coverage for independent continuous draws with a common
median). The one-sided binomial probability of at least four successes
in 16 at a half chance per stretch was 0.9894. This tests consistency
above +10 points. The interval still includes +10. Repeated whales or
prey conditions could link even separated dates.

## What about the 224 observations without a match?

In a [follow-up planned after the main result](https://github.com/ivan-magda/whales2human/blob/6b4fc94ee0c77d0f74ce53adf85f2e86a56a4a2e/experiments/blake-reversals/missing-plan.md)
we restored all 224, including 57 observed reversals. We kept every
existing comparison. Suppose **no** missing control reversed. Even then
at most **10 of 20** stretches would clear +10 points, short of the
required 15. If every missing control reversed, only one would clear it.
The mean across those 20 stretches could range from −38.80 to +12.48
points. These are bounds on missing comparisons, with nothing assumed
about the outcome of a track that was lost entirely.

## What the recorder can tell us

This is an exploratory reanalysis of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
from the University of New Hampshire, JASCO Applied Sciences, the ADEON
team and NOAA NCEI. We used @lemonleks's [published windows](../../experiments/turn-to-hunter/minutes.csv)
and [day labels](../../experiments/whale-minutes/days.csv), using tracking
by @abarsegov. The [plan](../../experiments/blake-reversals/plan.md)
lists dates, versions, faults and exclusions. No new encounters.

- Of 6,457 rows, 467 came from other sites and two ordinary-clicking
  rows failed the species screen. None had a zero prior slope in the
  retained set. That left 762 rapid-run observations, 4,432 ordinary
  windows and 794 pauses. The rapid runs covered 354 IDs in 133 files
  on 33 dates. The matched set covered 263 IDs in 104 files on 24 dates.
- There were 171 reversals and 367 misses among 538 matched observations.
  Among 464 distinct controls, 158 reversed. One control served nine
  times. Raw fractions give busy dates more weight than the planned rates.
  In the [table](../../experiments/turn-to-hunter/minutes.csv), data row
  5651 and its three controls kept their signs. Row 5654 reversed while
  control 8 did not.
- These are bearings of detected click tracks. Two tracks can belong to
  one whale, or two recorders can hear the same run. A rapid run may
  have another source. The direction estimate around the run and the
  requirement that B remain audible both use later clicks. Even B's
  turn could have started earlier. This comparison cannot establish a
  live forecast or a reaction to sound.

A decisive test needs independently tracked whales, movement measured
before the run reaches B and continuous tracking even when B stops
clicking. Check both directions of movement on unused encounters.

## Replay

Use Python 3.11 or later from the repository root, standard library only.
Both scripts verify the two files. No manual scoring or downloads.

```sh
python3 -I experiments/blake-reversals/score.py
python3 -I experiments/blake-reversals/check.py
```

Add `--rows` to the first command for every match. The format is
`target:reversal|control:reversal,...`, counting data rows from one.
Codex designed and ran the test. A second Codex agent independently
implemented the primary match with SQLite and integer slopes. Both
programs agree on the hash of all row numbers and reversal flags
(`6c94aec2…`), every block rate and the four successes. Direct row
weights also reproduce the two missing-control bounds.

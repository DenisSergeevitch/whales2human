# Does an unusual last interval predict slower wearer entry?

**The prediction failed.** Adding where the unusual gap occurred raised
mean squared error from 1.77240 to 1.84253 s². A rotated cue scored
1.78051. Only one of seven training fits predicted longer waits for
greater final deviation. This is an exploratory test on reused dates.

## What was predictable

A coda is a series of clicks. Compare the first and last gaps by how
far each falls from the series' typical gap, in either direction.
Measure distance on a natural log scale from the median log gap.
With the sum of those distances already in the baseline, the update
adds last distance minus first. This compares placement at fixed
total endpoint deviation in a linear model. It measures within-call
irregularity. An unusual ending by this measure may be routine for
a particular call type.

The [plan](late-surprise-plan.md) froze the comparison before scoring.
Like the [return clock](../theories/current/return-clock.md), we ask
when an already documented return occurs. Unlike the
[ending test](../theories/failed/recipient-clock.md), both models know
duration. At 1.5 s after a nonwearer onset, estimate seconds until
the next marked wearer onset, conditional on one within six seconds.
Both models use the wearer's recent timing, local counts and call
shape as specified in the plan. Fit ridge on all other dates.
For the control, replace each contrast with the previous eligible
one in that recording, wrapping at the start. This offline control
changes 86 contrasts, leaves eight singleton recordings and one tie
unchanged and preserves the marked response rhythm. It can disrupt
associations with call shape too.

## Results

Each row holds out one date. Errors are mean squared seconds, lower
is better. Worse counts individual increases against baseline.
Slope is seconds per training standard deviation of contrast.

| Tag | Cases | Worse | Baseline | Updated | Rotated | Slope |
|---|---:|---:|---:|---:|---:|---:|
| sw061b | 52 | 21 | 2.43876 | 2.39928 | 2.49212 | −0.146 |
| sw078a | 8 | 4 | 3.78671 | 3.76710 | 3.77926 | −0.092 |
| sw085a | 14 | 6 | 2.77315 | 3.27161 | 2.77940 | +0.069 |
| sw090a | 7 | 2 | 0.87684 | 0.84669 | 0.87263 | −0.083 |
| sw106a | 5 | 4 | 0.41563 | 0.49658 | 0.40857 | −0.119 |
| sw114b | 3 | 3 | 0.69544 | 0.71762 | 0.68704 | −0.102 |
| sw119a | 6 | 2 | 1.42028 | 1.39881 | 1.44453 | −0.090 |

The update improved four date scores but lost heavily on sw085a.
Dropping one date score at a time gives baseline minus updated
from −0.08839 to +0.00127 s² and rotated minus updated from
−0.08783 to +0.00968. Omitting sw085a gives the small positive
gains. Omitting the largest sample sw061b still leaves a loss.
These ranges describe sensitivity, with overlapping training sets
and only seven dates.

For example, [S01](../SOURCES.md#s01-dominica-dialogues) lines
1760–1761 (header counts) show a 19-click series ending in a
194 ms gap after starting with 38 ms. The next wearer mark came
quickly. Direct subtraction gives 2281.2774 − 2279.4687 − 1.5 =
0.3087 s. The update moved 2.7223 to 3.3001 s. On lines 360–361
the first endpoint was more unusual and the update also overshot,
moving 1.7009 to 2.0140 s against 0.4439 s.

## Coverage and limits

Use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
with [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
for role checks on the same recordings. The [loader](masked.py)
requires a unique match within 1 ms on onset and each of two gaps,
role and focal agreement, increasing times and its disputed and
cross-tag credit screen. Keep one view per date. Of 2,491 codas
(13,973 clicks, 103 recording segments), 1,468 qualified as good
nonwearer calls with at least four clicks. In order, exclude

- 186 ending later than 1.3 s after onset and 745 with another
  marked series intersecting onset through the forecast,
- 19 with suspect history and 361 without a wearer start within
  ten seconds before onset in the same segment,
- one with suspect follow-up and 61 without a marked return in time.

That leaves 95 cues (494 clicks) in 28 segments and 90 distinct
targets. Shared targets stay within folds. A segment boundary can
truncate history or follow-up. The tables are partial and the
absence of marks cannot establish silence. Call boundaries and
role checks are retrospective. Local roles cannot resolve direct
paths, echoes, travel time, actual hearing or unmarked overlapping
activity. Microsecond rounding preserves arithmetic precision only.
Movement and shared behavioral state may explain timing. This
result concerns marked waits and cannot identify a listener response
or meaning. A next test needs continuous coverage and independently
localized speakers on new dates, comparing deviations from usual
timing learned for each call type before testing.

## Sensitivity to shared returns

After seeing the scores we kept one cue per return and rebuilt
the rotation. Keeping the earliest cue raised error from 1.61063
to 1.72971 s². Keeping the latest lowered it from 1.71331 to
1.69116 s², but all seven slopes then ran opposite to the prediction.
The error difference depends on which cue gets credit. Neither
check rescues the directional forecast. A separate implementation
using the pinned loader reproduced selection and the three primary
scores with augmented least squares.

The idea came from a brainstorming exercise on simultaneous
interpretation. Related work examines [entry after an ending](https://github.com/DenisSergeevitch/whales2human/pull/104),
[copying a slowdown](https://github.com/DenisSergeevitch/whales2human/pull/253)
and [closing length on repeats](https://github.com/DenisSergeevitch/whales2human/pull/512).
Here the comparison holds total endpoint deviation fixed and
requires no repeat.

## Replay

Save the two linked ledger versions as `S01/sperm-whale-dialogues.csv`
and `Assayag/roles.csv` under the input directory. The loader verifies
both hashes. Run from the repository root with Python 3.11+ and NumPy.

```sh
../inputs/env/bin/python -IB experiments/late_surprise.py ../inputs --all-misses
```

Expect 42 worse forecasts in the primary block, followed by two sensitivity runs. Without the flag the
script prints only the largest loss per date. A separate numerical
check solved augmented least squares with an unpenalized intercept
and square-root-of-ten diagonal penalty rows on the same features.
All three equal-date errors agreed to six decimals. This checks
the fit on the same observations. No alternative thresholds were tried.

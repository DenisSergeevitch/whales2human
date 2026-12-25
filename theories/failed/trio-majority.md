# Counting gaps or borrowing a triple beat the majority rule

T-915 · [#915](https://github.com/DenisSergeevitch/whales2human/pull/915)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/d7101124ff8296c6a1428f12759c78e91d4a56f6)
· [Replay](../../experiments/README.md#majority-above-the-first-gap)
· [Independent check](../../experiments/trio_majority_check.py)

**Retire general transfer.** In each of six transfers one of
two simpler predictions gave a lower Brier score. This persisted
after excluding series with an interval below 10 ms and refitting.
The separate requirement that the cue help more on real outcomes
than on substitutes also failed, by a very small margin in
Dominica. That sign changed on filtering.

## Why compare both triples to the first gap?

At click five we have gaps A,B,C,D in seconds. If at least two
of B,C,D exceed A, will at least two of E,F,G also exceed A?
The [screen](https://github.com/weals-theater/whales2human/tree/b5ffff127a4752c3e3705c36893d7f394f664942/experiments/response-screen/regions)
advanced just this question out of thirteen. Conditional on eight
clicks, the score fell from .126672 to .105796 in Dominica and
.242272 to .175406 in the Pacific.

A short A makes both majorities likely. A related problem arose
with a common reference ratio in
[#898](https://github.com/DenisSergeevitch/whales2human/pull/898).
The base used the four log gaps, log elapsed time and absolute
log ratio D/C. Give both regressions the three individual flags
for exceeding A and the log ratio of the median of B,C,D to A.
The majority indicator then asks whether a step at two adds
anything over these controls. Fit ridge on the training archive
with population SD scaling, free intercept and slope penalty 10.
Clip probabilities to [0,1].

**Count** groups training examples by how many of B,C,D exceed A.
Predict (events + 1)/(rows + 2) in that group. This distinguishes
two from three and zero from one. **Donors** selects 25 training
series on different dates by proximity of B,C,D alone in log
units scaled by training SD. Retain the closest per date, then
the closest 25 dates. Break ties by earlier CSV line. Apply the
actual test threshold A to each donor's E,F,G, predicting the
fraction of majority events. All comparisons are strict.

## What transferred

D, P, M and G mean Dominica, Pacific, Mediterranean and Galápagos.
Average Brier loss within each day, then average days equally.
Lower is better. All directions meet the support requirement.
The last two columns compare the stronger cue and the same
row's better standalone rival after the 10 ms restriction.

| Train → test | Initial | + majority | Strong | + majority | Count | Donors | Filtered cue | Filtered rival |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D → P | 0.2422722 | 0.1754057 | 0.1504565 | 0.1515710 | 0.1367676 | 0.2423370 | 0.1500223 | 0.1340482 |
| D → M | 0.0400180 | 0.0384411 | 0.0318024 | 0.0329339 | 0.0417270 | 0.0293745 | 0.0323462 | 0.0273481 |
| D → G | 0.2132443 | 0.1582729 | 0.1547394 | 0.1523467 | 0.1293429 | 0.1794864 | 0.1483796 | 0.1286936 |
| P → D | 0.1266717 | 0.1057960 | 0.0927589 | 0.0927585 | 0.1126444 | 0.0850405 | 0.0925131 | 0.0865062 |
| P → M | 0.0500966 | 0.0468158 | 0.0351102 | 0.0351116 | 0.0558482 | 0.0330258 | 0.0335168 | 0.0332758 |
| P → G | 0.1253147 | 0.1077741 | 0.1093087 | 0.1093018 | 0.1238318 | 0.1001158 | 0.1161689 | 0.1023863 |

Count wins after training on D and testing on P or G. Donors
win the other four comparisons. Neither rival wins everywhere.
For example, on P the donors score .242337 and count .136768.
Pacific line 9952 on 20 March 1999 has an event that the stronger
cue forecast at zero probability. Count lost .520 instead of 1.
On Dominica line 4911 on 3 June 2012 the event did not occur and
losses were .737 with the cue vs .102 for donors.

Subtract the stronger cue loss from the indicated rival loss.
The two rivals were fixed in advance. This table selects the
better one descriptively to show which comparison failed.
Central 95% ranges use 9,999 draws of dates at fixed predictions.

| Transfer | Rival | Difference | Central 95% | Omit one date | Dates favoring cue |
|---|---|---:|---|---|---:|
| D → P | count | -0.014803 | -0.022342 to -0.007808 | -0.015719 to -0.013783 | 71/184 |
| D → M | donors | -0.003559 | -0.012627 to +0.005290 | -0.005508 to -0.001088 | 10/32 |
| D → G | count | -0.023004 | -0.054002 to +0.004224 | -0.028077 to -0.012404 | 5/16 |
| P → D | donors | -0.007718 | -0.021022 to +0.006272 | -0.010113 to -0.005363 | 23/55 |
| P → M | donors | -0.002086 | -0.014973 to +0.015692 | -0.009141 to +0.000161 | 6/32 |
| P → G | donors | -0.009186 | -0.033673 to +0.015328 | -0.014933 to -0.002927 | 4/16 |

Only D → P has a range wholly below zero here. Omitting one
Mediterranean date can reverse the P → M comparison. These tests
reject the requirement to win every transfer. They cannot rank
the methods reliably across all populations.

## What if the future triple came from a different series?

Score the two stronger models on each of the 25 substituted
binary outcomes, then average within case. Compare the gain from
adding the majority flag on real outcomes to this substitute gain.
The rule required a positive excess in both original directions.

- For D → P the cue increased real loss by .0011145 and substitute
  loss by .0028470. The excess was +.0017325 (central 95% range
  −.0002844 to +.0037719), even though real loss rose.
- For P → D the gain on real outcomes was +.000000440, slightly
  below +.000000949 on substitutes. The difference of −.000000509
  (−.000006239 to +.000004007) failed the sign rule. Filtering
  flipped the difference to +.000008195, still uncertain.

This narrow miss retires the specified prediction of specificity.
It gives little evidence for an effect in either direction.
Substitute outcomes come from the training set, which can favor
the fitted models. The replay prints all six comparisons.

## Coverage and checks

Use the first seven positive finite intervals of series with at
least eight marks on dates with two or more eligible series.
Ignore later intervals, type and caller. Infer Galápagos support
from the intervals. Check dates first, accepting both separators
in Dominica. None of the Galápagos dates occurred in the Pacific
training archive. Events count late majorities.

| Source | Rows | Short or invalid gaps | Invalid date | Singleton | Events / used | Dates |
|---|---:|---:|---:|---:|---:|---:|
| [Sharma et al. D](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 8,153 | 0 | 7 | 296 / 559 | 55 |
| [Hersh et al. P](../../SOURCES.md#s02-pacific-codas) | 24,237 | 20,073 | 36 | 20 | 2,942 / 4,108 | 184 |
| [Hersh et al. M](../../SOURCES.md#s782m-mediterranean-dialects) | 5,291 | 5,030 | 0 | 8 | 217 / 253 | 32 |
| [Beguš G](../../SOURCES.md#s03-galapagos-codas) | 687 | 602 | 0 | 1 | 64 / 84 | 16 |

Checking length before date in the screen assigns 34 Pacific
exclusions to short series instead of invalid dates. Eligibility
is unchanged. Filtering dropped five and 33 series respectively
from D and P, none from M or G. A second implementation derives
events by counting raw comparisons, fits by QR and searches
separately within each date. It reproduced all 266,100 donor
positions across both runs and predictions within 1.3 × 10⁻¹³.

No multiplicity adjustment. Both fits on the same test archive
reuse its observations. Archives have been studied before and
dates may share groups. There is no identified recipient and
the test conditions on eight clicks. A new test could use a
threshold specified independently of the opening on fresh dates.

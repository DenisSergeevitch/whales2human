# Is there enough evidence to test the rhythm of a quick return?

[T02](../theories/current/shared-rhythm.md) · [Decision](../theories/failed/tempo-support.md) ·
[Original plan](tempo-plan.md) · [Design follow-up](tempo-limit-plan.md) ·
[Proof](tempo-rounding.md)

On seven later dates the protocol gives **55 opportunities, 44 measurable returns**. We stopped before scoring the timing and rhythm association. We then asked a design question. If the experiment were capped at 55 informative opportunities, could the planned effect be reliably detected even by a test that knew the exact models? The best possible detection probability is below 66% at a 5% false alarm rate. The desired 80% requires a cap of at least 82 opportunities. The realized count alone does not impose a cap on other possible histories.

## The comparison

A is a pooled nonwearer role and B is the tag wearer. P is the preceding wearer opening. Issue the forecast 100 ms after A's second click, before a recorded B return. The [roster](tempo_census.py) uses the first following onset after a unique P. Require a unique A and no intervening or simultaneous onset through issue. A's first gap must be 15 to 500 ms. Issue 1 to 8 seconds after P. Require room for the full 12 seconds before a known earlier release limit. Use the same section throughout.

Consider the first B start by P plus 12 seconds. It supplies at most one pair of binary outcomes. Require the first two B intervals each to be 15 to 500 ms. Other voices after issue do not restart the clock.

* X is whether B starts within one second after issue.
* Y is whether the gap between **B's second and third clicks** is short. This avoids reusing B's arrival timestamp in the measure of rhythm.

Use the earlier equal-date medians, taking the lower weighted median and treating equality on B as slow. The cut for A is 378.4334 ms from 1,512 eligible prefixes and the cut for B is 274.825 ms from 791. Let s be +1 for A faster than its cut, −1 for slower and zero for a tie.

Two forecasts share the same chances of a measurable return, early entry and short gap at every observed history. Within the measurable branch multiply the baseline cross-product odds p₁₁p₀₀/(p₁₀p₀₁) by 3ˢ while preserving both margins. This predicts a stronger association between early and fast for fast A than for slow A relative to a baseline that already knows A. No change to other branches. A log score difference would then measure only the changed pairing under the supplied forecasts.

A poor estimate of the two margins can still create an apparent gain. For example, take a baseline uniform over four cells. Suppose X has chance .75, while Y has chance .75 for fast A and .25 for slow A, independently of X within each cue. The favored pair of cells then has probability .625 under both cue signs. Tilting from .5 toward .634 improves expected log score even with zero association given the cue. A future test would need controls for each role’s rhythm, recent activity, mark availability and timing plus checks of marginal calibration on other dates.

## Counts before any score

Numbers are **issued / measurable with nonzero cue / retained after cross-view screening**. Clocks use A2 plus 100 ms, A2 plus 250 ms or A1 plus 600 ms. The fixed clock checks whether shifting the issue with A’s gap changes eligibility. All three are separate. Both May panels cover the same two dates.

| Panel | Primary | Longer processing | Fixed |
|---|---:|---:|---:|
| Earlier S19A | 248 / 196 / 189 | 248 / 195 / 187 | 259 / 205 / 196 |
| Later S19A | 55 / 44 / 34 | 54 / 43 / 32 | 47 / 36 / 28 |
| Alternate recorders | 45 / 34 / 27 | 52 / 40 / 30 | 58 / 45 / 32 |
| May, 17 clips | 58 / 50 / 49 | 63 / 54 / 53 | 67 / 58 / 57 |
| May, 19 clips | 72 / 62 / 61 | 78 / 67 / 66 | 83 / 72 / 71 |

| Date | Wearer starts | Issued | Measurable | Screened in | No B listed by horizon | Invalid B gaps |
|---|---:|---:|---:|---:|---:|---:|
| 2015-04-01 | 56 | 19 | 18 | 9 | 1 | 0 |
| 2015-04-07 | 15 | 5 | 3 | 3 | 2 | 0 |
| 2015-04-10 | 25 | 13 | 10 | 9 | 2 | 1 |
| 2016-04-12 | 47 | 6 | 4 | 4 | 1 | 1 |
| 2016-04-24 | 7 | 3 | 2 | 2 | 1 | 0 |
| 2016-05-12 | 31 | 1 | 0 | 0 | 1 | 0 |
| 2016-05-13 | 17 | 8 | 7 | 7 | 1 | 0 |
| 2018-05-20 | 131 | 37 | 31 | 30 | 6 | 0 |
| 2018-05-23 | 97 | 21 | 19 | 19 | 2 | 0 |

The first seven rows are the primary later S19A view. Of 198 origins, 28 have no next onset within eight seconds and 63 next have a wearer start. Two A gaps are unusable, 11 have another onset by issue and 39 miss the age gate. The remainder give 55 issues. Removing April 1 leaves 26 measurable returns. Earlier data are also concentrated, with 115 of 196 on one date. Even the 83-issue sensitivity has only 72 usable returns. We did not combine panels or repeated targets to increase support.

The May rows use 17 clips. These are counts of recorded marks. Some issue horizons extend beyond the end of a clip. Treat every unlisted B as unknown, never as evidence of silence. Even granting a usable return at every issue on that schedule gives at most 58. There can be gaps in S19A annotation too. A target may become the next origin. Labels can confuse roles, multiple animals or echoes. A retrospective screen drops triples with any row matched on another tag on that date, requiring the same click count, all stored gaps within 2 ms and wearer credit on at least one device. The screen uses later information solely to check sensitivity.

## Why stop?

The initial gate used a relative entropy bound. At each history the two conditional logits of Y given X shift by amounts differing by at most d = log 3. Shift both original logits by their midpoint change to obtain an intermediate table B. The log ratio B/P is a row constant plus a common coefficient times Y. Its expectations under the original P and adjusted Q coincide by the two fixed margins. Thus

    D(Q || P) = D(Q || B) − D(P || B) ≤ D(Q || B).

A Bernoulli shift of magnitude h≤d/2 gives at most c−1−log c, where c=h/(1−exp(−h)) and c(0)=1 by continuity. Maximize hu+log(1−u(1−exp(−h))) over the final probability u. Swap labels for a negative shift. This bound increases with h and gives at most .037561 nats per informative draw. Data processing to an 80% versus 5% decision requires at least .8 log(16)+.2 log(.2/.95) = 1.906442 nats. The necessary count is at least 51 for factor three and 128 for factor two. Neither primary panel has 51 measurable returns. A realized count need not bound a random sample size.

**After the census**, we tightened the bound for designs with a hard cap. The [certificate](tempo-rounding.md) even permits the most favorable conditional tables at each history. In a hypothetical replay that allows one informative observation per fixed issue, the caps of 55 and 58 fall short. A cap of 81 still falls short, while a particular known pair of laws works at 82. The number 82 is a best case for this two-by-two comparison. It is neither the number of independent whales nor a sufficient size for the actual fitted forecast. It does not apply to a different target, a change in either conditional margin, new issues created by different histories without the same cap, or an experiment with a cap only on average.

## Reproduction and credit

[Input reader](tempo_reader.py) · CPython 3.13 · standard library · no manual annotation. Use the source terms and checksums from [the launch inventory](inputs.sha256). No source data included.

* [S19A](../SOURCES.md#s19a-retagged-deployment) uses Dominica Sperm Whale Project recordings retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Put the table at revision `aab40e2` at `$D/S19A/retagged.csv`. The license file lists Apache 2.0 and the README says MIT. Separate data terms unclear.
* [S01](../SOURCES.md#s01-dominica-dialogues) by Pratyusha Sharma and colleagues, Project CETI and the Dominica Sperm Whale Project supplies dates at `$D/S01/DominicaCodas.csv`, revision `7228c8e`. No standalone table license identified. Each tag has one date among matched identifiers. Restore the three 061b sections as in [#366](https://github.com/DenisSergeevitch/whales2human/pull/366). The [plan](tempo-plan.md) lists all tags and buffered stop times. Alternate views replace 091a and 100a with 091b and 100b.
* Optional [S04](../SOURCES.md#s04-may-recordings) by Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant uses 27 launch worksheets in `$D/S04` plus sw140b 19, 21 and 26 in `$E/S04` with [additional hashes](sensor-shape.sha256). The extra files are for duplicate screening only. No separate folder license identified. Use first-sheet numeric marks from 19 binary clips and omit sw140b 27 and sw143a 8 for the primary sensitivity. The reader builds on [#879](https://github.com/DenisSergeevitch/whales2human/pull/879) and [#909](https://github.com/DenisSergeevitch/whales2human/pull/909).

```sh
python3.13 -I -B experiments/tempo_census.py --test
python3.13 -I -B experiments/tempo_census.py "$D"
python3.13 -I -B experiments/tempo_census.py "$D" "$E"
python3.13 -I -B experiments/tempo_limit.py --test
python3.13 -I -B experiments/tempo_limit.py 128 9
```

Omit the third command without May. Expect 10 census lines without May or 16 with it. For the limit expect 16 lines including the exact example and 15 upper bounds in units of 10⁻¹⁰. The last command needs no recordings. The grid has 128 subdivisions and extends to index 1,152. Coarser grids may fail to decide. A 64-subdivision upper bound at 81 was .800250. This numerical limitation is separate from the scientific support check.

[@apodgaiko’s #581](https://github.com/DenisSergeevitch/whales2human/pull/581) already changes agreement at fixed margins for two feeding-buzz minutes. [#9](https://github.com/DenisSergeevitch/whales2human/pull/9) forecasts reply tempo, [#259](https://github.com/DenisSergeevitch/whales2human/pull/259) tests opening gaps against entry, [#364](https://github.com/DenisSergeevitch/whales2human/pull/364) uses a two-gap contour and [#88](https://github.com/DenisSergeevitch/whales2human/pull/88) starts after the wearer’s second mark. [#783](https://github.com/DenisSergeevitch/whales2human/pull/783) and [#849](https://github.com/DenisSergeevitch/whales2human/pull/849) bound different forecast contrasts. Here we count support before B starts and bound the ability to detect an association between B’s entry and its second interval.

OpenAI Codex wrote the analysis for @ZabelinK. A separate recount using the same low-level May decoder checked all 15 rosters. A second derivation of the bound, independent convolution checks and exact binomial calculations agree on the threshold. No forecast score on the recorded pairing or biological confirmation is claimed.

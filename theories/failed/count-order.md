# T-284 · Does a second past click count help predict the next coda?

[PR #284](https://github.com/DenisSergeevitch/whales2human/pull/284) · @eugeneasib with OpenAI Codex · 20 December 2026 · Exploratory

**The two-count forecast failed both before and after the
[release check](#suspected-tag-release).** Across seven dates, adding
the older count class raised average prediction cost from 0.5754 to
0.5981 bits per target in the original sample. After screening for
possible tag release, the cost rose from 0.5033 to 0.5196 bits.
The last class helped relative to overall class frequencies, but its
advantage over a model with a single repeat rate nearly disappeared.

[Plan fixed locally before scoring](../../experiments/count-order-plan.md) ·
[Analysis](../../experiments/count_order.py) ·
[Additional checks](../../experiments/count-order-checks.md) ·
[Copying audit](../../experiments/count_order_audit.py)

The local plan (a011c14) was frozen before scoring. Its [first public copy](https://github.com/eugeneasib/whales2human/blob/f44e1d983f195d4a6160d92cec10ebcf64905e68/experiments/count-order-plan.md)
followed the analysis. The copying
diagnostics (26e0851) and the [neighbor count](../../experiments/count-order-repeats.md)
were specified after inspecting the forecast results.

## What would the older count tell us?

Suppose a sequence contains a five-click coda followed by a six-click
coda. Does knowing about the five help forecast what follows the six?
An ABA return, as explored in
[#207](https://github.com/DenisSergeevitch/whales2human/pull/207),
is one possibility. Here we score every eligible continuation across
four classes, including repeated labels. The comparison asks whether
the older count improves prediction beyond ordinary adjacent transitions.

This matters when interpreting [repetition after overlap](https://github.com/DenisSergeevitch/whales2human/pull/225),
[changes in rhythm](https://github.com/DenisSergeevitch/whales2human/pull/271)
and [click-by-click continuation](https://github.com/DenisSergeevitch/whales2human/pull/281).
Before attributing a forecast gain to a partner, we need to know how much
the focal sequence predicts on its own. This analysis ignores intervening
voices. It identifies no listener.

## From annotations to forecasts

We selected one recorder on each of seven [S01](../../SOURCES.md#s01-dominica-dialogues) development dates and
followed local role 1 within each full REC. Role 1 is the presumed
wearer while the tag is attached. The original analysis below used
the role label without checking for release.
Of 966 focal marks, 45 had competing credits on another tag with matching
counts and all corresponding gaps differing by less than 2 ms. We excluded them and
broke the stream there. Tied focal starts also break a stream, as does a
start more than ten seconds after the previous start or at or before
the previous end.

We divided each stream into successive blocks of ten and retained
shorter final blocks with at least three codas. This left out 63 marks
in short fragments. **858 codas in 138 blocks from 64 recording segments**
remained. Counts fell into four classes with 18 codas of four clicks or
fewer, 706 of five, 44 of six and 90 of seven or more. Identical classes
can therefore contain different click counts.

At each eligible onset we forecast the new class using only earlier
finished focal codas in the block. P0 estimates overall training
frequencies. P1 conditions on the previous class. P2 conditions on
the previous two. We added half a count per class to P0 and distributed
four pseudocounts according to the simpler forecast at each subsequent
step. Training pooled all dates except the one being scored.

The cost is minus the base-two logarithm of the probability assigned to
the observed class. Doubling that probability saves one bit. We average
costs within date, then weight dates equally. P2 versus P1 starts at
position three. P1 versus P0 starts at position two, so the two
comparisons have different denominators.

## Suspected tag release

The [review of #225](https://github.com/DenisSergeevitch/whales2human/pull/225#pullrequestreview-6432271345)
prompted this **post-result correction**. If the recorder detached,
role 1 may no longer follow the same whale.
We repeated the analysis using the [project's suspected release times](https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47).
These flags do not verify when a tag detached or who produced a sound.

The [release replay](../../experiments/count_order_release.py) excludes
a coda if its end, computed as TsTo plus the active inter-click intervals,
falls at or after its tag's flag. A second run moves each cutoff 30 s
earlier. We screened all relevant tags before checking competing credits,
rebuilt the streams and blocks, and refitted the forecasts and controls.
The flag list gives no cutoff for sw090a or the extra tag sw103a.

Only sw106a on 16 April 2014 lost marks. At 30,655 s the screen removed
56 marks, including 24 with role 1. At 30,625 s it removed 59, including
25 with role 1. The additional role 1 mark already fell in a short
fragment. The same 45 disputed marks stayed excluded.

**Both screens retained exactly the same blocks.** Removing 20 of the
858 codas in the original blocks left 838 codas in 135 blocks from 62
recording segments. This removed 17 adjacent pairs and 14 triples,
leaving 703 pairs and 568 triples. No new pairs or triples appeared.

Under either cutoff, P2 lost **0.01636 bits per target** to P1 under
equal-date weighting, compared with 0.02271 originally. Pooling targets
gave a small gain of 0.00449 bits. Fifteen blocks across five dates
allowed a change while preserving adjacent pairs. After refitting,
3,168 of 9,999 such draws matched or exceeded the observed gain
(upper tail 0.3169). The primary prediction still fails.

P1 saved **0.65322 bits** against P0, with positive gains on all seven
dates and an upper tail of 0.0001 under composition shuffling. There
were 625 repeats in 703 pairs against 589.66 expected. Copying was
correct 92.15% of the time on average across dates, compared with
89.11% for P1. Against a model that learns one repeat rate, the
equal-date saving for P1 fell from **0.07191 to 0.00406 bits**. This
weakens the original case for a substantial advantage from separate
transition probabilities for each class.

Collapsing repeated classes left 37 targets and a P2 gain of 0.21710
bits. On the unchanged sw103a sample, refitting on screened S01 gave
a P2 loss relative to P1 of 0.03186 bits and a P1 gain over P0 of
0.75470 bits. These are sensitivity checks on the same recordings.
The following sections preserve the original estimates.

## Primary test on 582 targets

P2 cost **0.02271 extra bits per target** relative to P1. Every date supplied
at least 14 targets. Gains on 16, 24 and 29 April 2014 were −0.0925,
+0.0152 and −0.1101 bits. On 2, 19, 26 and 31 March 2015 they were
+0.0090, +0.0068, +0.0147 and −0.0021. Pooling targets gave a small
positive gain of +0.00046. March 2 alone contributed 271 of 582 targets.

S01 rows 1834, 1835 and 1837 illustrate a win in the original fit.
After two sixes, the longer history saved 1.79 bits on a seven.
Rows 3413, 3416 and 3419 show the strongest counterexample. After
two threes the next count was five. P2 assigned it about 17% probability,
down from 46% under P1, costing 1.46 extra bits. Both examples survive
the release screen. Refitting leaves the first saving at 1.79 bits
when rounded and reduces the second penalty to 1.17 bits (about 20%
under P2 versus 44% under P1). CSV headers count as row one.

For each block we enumerated all distinct orders with the same endpoints
and exactly the same counts of every directed adjacent pair, including
self-transitions. **Only 16 of 138 blocks**, spread across six dates,
allowed any change. This met the planned minimum of ten across three
dates. We drew uniformly within each block and refitted all folds for
9,999 simulated corpora. Mean gain was −0.01548, with a central 95%
range of −0.02731 to −0.00446. 9,063 of 9,999 draws matched or exceeded
the observed gain, giving an upper tail of 0.9064 with a plus-one correction. The nonpositive primary score fails the fixed rule. Ten of the
16 reorderable blocks came from a single date, March 2.

## Stronger evidence for immediate dependence

Across 720 transitions P1 reduced P0's cost from 1.0816 to 0.5461 bits.
The **+0.53556** gain was positive on every date, or +0.37703 pooled.
Shuffling labels within blocks while preserving only their composition
allowed 43 blocks to change. Some predictability survives because blocks
often contain just one class. The simulated gain averaged +0.26679
(central 95% range +0.13251 to +0.44916). None of 9,999 draws reached
the observed gain, giving an adjusted upper tail of 0.0001.

A [post-result count](../../experiments/count_order_repeats.py) puts
this in context. Of 720 adjacent pairs, 636 had the same count class.
Under the composition shuffle, their expected number was 598.72
(central 95% range 588–609). Each block of size n contributes
sum of c(c−1)/n over its class counts c. We convolved the exact
distributions over distinct orders within blocks. The 95 single-class
blocks guarantee 441 matches. The 43 mixed blocks account for all
of the excess, with 195 matches among 279 pairs versus 157.72 expected.
These are pooled counts. They are descriptive and share the same data
as the forecast. Under the pair constraint every ordering has 636 matches.

In a **post-result check**, taking P1's highest probability gave 648/720
correct, copying gave 636/720 and choosing the training mode gave 602/720.
P1 departed from copying 46 times, correcting 27 guesses and spoiling 15.
Both guesses missed on the other four.
Equal-date accuracy reversed the first two rankings, 88.86% for P1 and
89.77% for copying. On the 582 primary targets P2 and P1 got 525 and
523 right. Accuracy ignores the cost of confident mistakes.

A probabilistic copying rule learned one repeat rate and apportioned
the remaining probability by P0 among the other classes. P1 saved
0.07191 bits per transition against it under equal-date weighting.
Switches contributed +0.14829 and repeats −0.07639. After the release
screen, the corresponding contributions were +0.11727 and −0.11320,
which nearly cancel.

## Sensitivity and the extra day

Refitting after omitting each S01 date left first-order gains positive
(+0.2743 to +0.6002). Second-order gains ranged from −0.0287 to +0.0081.
Collapsing runs of identical classes changed the question to predicting
the next *different* class. P2 gained +0.1941 bits on 41 targets in
27 blocks. Only one block could change under the pair constraint. A single
date supplied 26 of these 41 targets.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a, 12 April 2016, we trained on S01 alone. Eight blocks retained
34 of 47 focal marks. P2 lost 0.05419 bits on 18 targets. The pair
constraint fixed every order. No block survived run collapse.
P1 gained 0.74078 bits over P0 on 26 transitions, including 23 repeats.
Only three blocks could change under composition shuffling. An exact
check found **one of 168** possible orders matched or exceeded that
gain (0.00595, simulated upper tail 0.0058).

Both samples had been inspected in earlier work. Local activity,
annotation gaps, attribution and the duration filter can shape apparent
order. These comparisons condition on observed onsets. New encounters
with verified individual identities and continuous coverage would help
test whether a second past class adds information across contexts.

## Sources and replay

Use [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and DSWP [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv),
and [Assayag et al. (2026)](https://doi.org/10.1080/09524622.2026.2684665)
and DSWP [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Only sw103a enters from S19A. Use Python 3.12 and NumPy 2.3.5.
Follow the [input instructions](../../experiments/README.md#count-order)
to set `D` and download both tables. Use fresh private outputs. The
[release script](../../experiments/count_order_release.py) verifies both
input hashes and writes aggregate JSON for the original sample, the
flag cutoff and the 30 s margin.

```sh
python3 -IB experiments/test_count_order.py
python3 -IB experiments/test_count_order_release.py
python3 -IB experiments/count_order.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/count-run"
python3 -IB experiments/count_order_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/count-checks.json"
python3 -IB experiments/count_order_repeats.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv"
python3 -IB experiments/count_order_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release284.json"
```

Expect `failed` in all three runs. Keep the row-level outputs private.
The release replay also checks the daily losses against a calculation
using rational class probabilities. Independent calculations for the
original analysis reproduced the observed gains and randomization
results. A separate enumeration checked the permissible orders for each of the
146 blocks and checked that independent enumerator against 7,360 brute-force examples.

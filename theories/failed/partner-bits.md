# T-281 · Does one voice's opening help predict when the next voice will stop?

[PR #281](https://github.com/DenisSergeevitch/whales2human/pull/281) · @eugeneasib with OpenAI Codex

**The prediction failed on the seven S01 dates, before and after screening.**
Adding the preceding voice's first two intervals raised the cost of predicting
the next voice's continuation from **0.797 to 0.917 bits per turn** in the
original analysis. The losses on 105 turns outweighed the gains on 259.
After [screening for suspected tag release](#suspected-tag-release),
the cost rose from **0.839 to 0.948** on 356 turns under either cutoff.
On one additional date, the result of the shifted-opening control reversed
when we refit the models.

[Plan fixed locally before scoring](../../experiments/partner-bits-plan.md) ·
[Scoring code](../../experiments/partner_bits.py) ·
[Additional checks](../../experiments/partner-bits-checks.md) ·
[Shared rhythm](../../theories/current/shared-rhythm.md)

The plan (local 8f1b3c9) and scorer (053671c) were fixed before this
comparison. The [first public copy](https://github.com/eugeneasib/whales2human/blob/11d06df1edd042fa3cf36574414836369a297cf6/experiments/partner-bits-plan.md) of the plan followed scoring. The separate
diagnostics (738c703) were planned after seeing the primary outcome.

## A forecast that changes with each click

Suppose voice A begins a coda, then voice B starts. At B's second click
we ask whether the annotation will include a third. If it does, we ask
about a fourth, and so on through the decision at click seven. A coda
that reaches eight needs no further prediction. We score each probability
by the negative base-two logarithm of the probability assigned to the
observed outcome. Assigning the correct outcome probability 1/2 costs
one bit, and 1/4 costs two. We sum these costs within B, average over
turns on each date, then give dates equal weight.

The question extends the [sixth-click test](https://github.com/DenisSergeevitch/whales2human/pull/38)
and differs from [same-role repetition](https://github.com/DenisSergeevitch/whales2human/pull/225)
and [change in rhythm](https://github.com/DenisSergeevitch/whales2human/pull/271).
Our only acoustic evidence from A is fixed before B starts. Related work
includes [#99](https://github.com/DenisSergeevitch/whales2human/pull/99),
[#204](https://github.com/DenisSergeevitch/whales2human/pull/204),
[#223](https://github.com/DenisSergeevitch/whales2human/pull/223),
[#235](https://github.com/DenisSergeevitch/whales2human/pull/235) and
[#242](https://github.com/DenisSergeevitch/whales2human/pull/242).

- **History (H)** uses natural logs of B's first, latest and mean
  gap so far and the time between onsets. It also uses the number of
  starts in the preceding 30 seconds and available click history from
  B's most recent prior coda in that window.
- **Full (F)** adds the natural logs of A's first gap and the ratio
  of its second gap to its first. Only the evidence from B updates as the coda unfolds.
- **Intercept (I)** estimates a continuation rate for each step.

We fit separate regularized logistic models at each step, holding out
one whole S01 date at a time. Training dates represented at that step
have equal total weight. Scaling uses training data alone. Gain is
H's cost minus F's cost. One bit saved would mean a twofold improvement
in the geometric mean probability assigned to the scored sequence.
The score measures predictive performance under these models. It cannot
establish how many bits one whale transmitted to another.

## Suspected tag release

The [review of #225](https://github.com/DenisSergeevitch/whales2human/pull/225#pullrequestreview-6432271345)
raised a problem with assigning calls to a tag wearer after the tag may
have come off. We checked this **after** scoring #281. The original plan,
code and unfiltered results remain available below.

We used the [deployment-specific times in dive.py](https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47).
For each listed tag we removed every coda whose last click fell at or
after its flag, regardless of role. We repeated the check with the cutoff
30 seconds earlier. We added the active intervals to each coda’s start
time in file seconds to locate its last click. Unlisted tags kept all
marks at this step. Both screens preceded
cross-tag credit checks, history construction and pair selection. We
rebuilt the rotation groups and refit every model for each screen.

Only **sw106a on 16 April 2014** lost marks. Of its 107 codas, 56 ended
at or after 30,655 seconds, including one that began before the cutoff.
The earlier cutoff removed 59. Both screens retained the same seven of
that day's 15 turns. Across seven dates, both left **356 turns and 1,517
decisions**, down from 364 and 1,546. No new turns entered.

- **Main test.** Both screens gave identical estimates. With equal date
  weights, H cost 0.8393 and F cost 0.9478 bits per turn. The gain changed
  from −0.1204 to **−0.1085**. Pooling turns gave −0.1594 after screening.
  F cost less on 266 turns and more on 90. Omitting the unusual pair at rows
  1685→1686 and refitting still gave −0.0625.
- **Shifted openings.** On the 343 remaining S01 turns that allowed a
  circular shift within the same recording and role, H cost 0.7953, F
  cost 0.8967 and shifted F cost 0.8995 bits per turn.
- **Additional date.** The 15 sw103a turns stayed fixed. Changing the S01
  training sample reduced the gain from +0.6947 to +0.6437. On the same
  11 turns that allowed a shift, the shifted opening originally beat the
  actual opening by 0.0583 bits per turn. After refitting, the actual
  opening beat the shifted one by **0.1041** (1.0623 versus 1.1664).

The main prediction still failed. The reversal on sw103a shows how
sensitive that comparison was to training data from another date. These
flags mark suspected release times. They cannot establish exactly when
a tag detached or validate the identity of the remaining callers. This
reanalysis adds no independent encounters.

[Replay both screens and the original analysis](../../experiments/partner_bits_release.py)
with the commands under [Sources and replay](#sources-and-replay).

## Which observations counted?

The following counts and scores describe the **original unfiltered analysis**.
On seven [S01 development dates](../../experiments/README.md#which-recordings-count),
one tag per date supplied 2,491 marks in 103 recording segments. B is
local role 1. The label alone cannot identify the caller. We excluded disputed credits
when another tag's role 1 on that day had the same count and each
corresponding interval differed by less than 2 ms. Of 966 B marks, we excluded 45
disputed across tags, 363 without a different role immediately before
them in the same full REC, four with tied starts, seven more than ten
seconds after A, and 183 without A's third click strictly before B's
onset. We kept **364 turns and 1,546 decisions**. The six previously
scored S01 dates stayed out. This is a retrospective eligibility
filter. We need B's full annotation to check disputed attribution.
We only score sequences with at least two annotated clicks from B,
and we do not forecast past the eighth.

After clicks two and three every eligible B continued. Neither step
contributed a measurable gain. At click four, 358/364 continued, at
five 58/358, at six 38/58 and at seven 32/38. The respective contributions
to the mean gain were −0.0159, −0.0429, −0.0597 and −0.0019 bits per turn,
including zero for turns that never reached that step.

## Why the main test failed

The equal-date gain was **−0.1204 bits per turn**. Both models beat I
(1.2539 bits). Pooling turns gave −0.1705. In chronological order, gains
in April 2014 were −0.0780 on the 16th (15 turns), +0.0188 on the 24th
(13) and −0.0142 on the 29th (4). In March 2015 they were +0.0303 on
the 2nd (177), +0.0362 on the 19th (27), −0.7657 on the 26th (84)
and −0.0704 on the 31st (44).

The [plan](../../experiments/partner-bits-plan.md) rejects a nonpositive
gain given adequate support. Six dates had at least five turns. Of 128
whole-date sign assignments, 111 gave a result at least as favorable.
This is a descriptive check because training sets overlap. Deleting any
one date from the fixed scores left gains between −0.1465 and −0.0129.
Restricting A's third click to at least 100 ms before B gave −0.1221
(347 turns), restricting recordings to two roles gave −0.1961 (171),
and requiring A to finish before B gave −0.1254 (317).

### One particularly expensive error

In the original fit, the best turn, S01 rows 37→38, saved 1.27 bits. Rows **1685→1686**
cost an extra **57.44 bits**. As
[@DenisSergeevitch observed in the review of #38](https://github.com/DenisSergeevitch/whales2human/pull/38#pullrequestreview-6430991111),
row 1685 begins with a 4 µs interval. The next interval is 8,949 times
as long. F gave the sixth click a probability of about three in a
billion. A sixth click was annotated. F then assigned near certainty
to a seventh. The annotation ends at six.

[Checking the marks](../../experiments/partner_bits_marks.py) found the
same opening in S19A row 1657, a reannotation of the same recording.
All 19 gaps matched and sum to the listed 1.1149727 seconds. Agreement between
tables cannot resolve what produced the mark.

[Post-result diagnostics](../../experiments/partner_bits_audit.py)
kept the primary verdict intact. Omitting that turn from the fixed
scores gave −0.0229. Removing the pair and refitting gave −0.0438.
Refitting without 26 March gave −0.1548. Every other date omission
also left a loss. Limiting test features to their training ranges gave
−0.0307. Mixing each forecast with 1% fair-coin probability gave −0.0303.

## Why the extra date is interesting

In the original analysis of [S19A](../../SOURCES.md#s19a-retagged-deployment) **sw103a, 12 April 2016**, all training came from S01. Of 47 focal
marks, 23 lacked an adjacent other-role predecessor and nine lacked
an early third click. On 15 turns (67 decisions), F beat H on 14.
Costs were 1.9478 for H, 1.2531 for F and 1.4911 for I. The gain
of **+0.6947** fell to +0.5908 after removing the best turn. The
decision at click four accounted for 87.8% of the gain.

We cyclically replaced A's two features with the next eligible opening
in the same REC and role, excluding singletons and refitting all models
on matched subsets. This offline control can use future information.
On 351 S01 turns the costs for H, F and shifted F were 0.7721, 0.8854
and 0.8859. On **11 sw103a turns** they were **1.6456, 1.1573 and
1.0990**. The shifted opening beat the actual one by 0.0583 bits per turn
in the original analysis. [Both release screens](#suspected-tag-release)
reversed that ranking. Shared recording conditions or recurring patterns
could still contribute to the apparent improvement.

Both samples had been inspected for earlier work. Local roles can pool
animals, and incomplete annotations and echoes complicate timing.
We condition on B already starting. Hearing, intent and the probability
of a response remain open. A stronger test needs new encounters with
continuous coverage and independently identified sources.

## Sources and replay

Use [Sharma et al. (2024), Project CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al. and DSWP, S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Only sw103a enters transfer scoring. The scripts verify both file hashes.
Follow [the input commands](../../experiments/README.md#coda-continuation)
to set `D` and obtain both files. Use Python 3.12 with NumPy 2.3.5
and a fresh output folder.

```sh
python3 -IB experiments/test_partner_bits.py
python3 -IB experiments/partner_bits.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/bits-run"
python3 -IB experiments/partner_bits_marks.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv"
python3 -IB experiments/partner_bits_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv"
```

Expect `failed` and 364 primary turns in the original run. Keep prediction tables private.

To check the release boundaries and repeat the fits, run the
[synthetic tests](../../experiments/test_partner_bits_release.py) and the
[release analysis](../../experiments/partner_bits_release.py) from the same directory.

```sh
python3 -IB experiments/test_partner_bits_release.py
python3 -IB experiments/partner_bits_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release281.json"
```

The JSON contains aggregates for `original`, `flag` and `flag_minus_30s`.
Each filtered run should report `failed` and 356 primary turns.
For the shifted control, a positive `R_minus_F` means the actual opening
had lower cost.

@eugeneasib with OpenAI Codex. For the original analysis, independent implementations agreed to
within 3 × 10⁻¹⁰ bits across 1,613 ordinary and 1,536 control decisions.
This verifies the computation on the same recordings.

# Does another whale's coda in between make the tag wearer switch its vowel?

[T-445](https://github.com/DenisSergeevitch/whales2human/pull/445) · @Takexito · 2026-12-21 · exploratory · **inconclusive**

**Short answer: we could not tell.** The tag wearer almost never changed
its coda vowel from one coda to the next: 30 switches in 498 cases (6%).
When another voice's coda finished between the wearer's two codas, the
wearer switched in 16 of 248 cases (6.5%). Without one it switched in 14
of 250 (5.6%), a raw odds ratio of 1.16 (exact 95% interval 0.52 to
2.64). The cue added nothing to held-out forecasts by a model that already
knew the wearer's own vowels, the length of the pause and its previous
coda. The sign of its fitted effect depends on the covariates. It is
slightly positive on its own and negative once the model knows whether
another voice overlapped the wearer's previous coda, which largely carries
the same signal. This is not evidence of an effect against the prediction.
**No detectable effect: the odds ratio is compatible with roughly 0.5 to
2.6.** Switches are so rare that only an odds ratio of about 2.5 or more
would be detected 80% of the time. A doubling would be detected about one
time in four (23% in 200 simulated replicates). The data can neither
support nor rule out the idea.

*Earlier version:* "Because switches are so rare, the test had only 20%
power to detect a doubling of the odds." (That figure came from the
planned 20 replicates.)

## The question

Beguš and colleagues label each sperm whale coda with one of two spectral
"vowels", *a* or *i* ([S58B](../../SOURCES.md#s58b-spectral-labels)). Two
explanations make different predictions:

- **Exchange.** The vowel is part of the exchange, so hearing another
  whale's coda makes the listener more likely to change vowel on its next
  coda.
- **Own state.** The vowel follows the caller's own state, such as
  posture, depth or coda type. It persists or drifts with elapsed time,
  whatever other whales do.

The recipient is the tag wearer. The cue (`heard`) is at least one
annotated coda by another voice on the wearer's tag that **finished**
between the end of the wearer's previous coda and the first click of its
next coda (`t0`). The outcome is whether the next coda's human vowel label
differs from the previous one. `heard = 0` means that no annotated
other-voice coda finished in the gap. It does not mean that the sea was
silent.

The [plan](../../experiments/vowel-switch-plan.md) was frozen before any
switch rate was computed. It fixes the features, the model, the four
gates and the 120 s look-back. The scorer was committed with its
self-tests before it was run on data. It was scored once.

## Data and counts

- Timing, wearer flag and coda type: Assayag, Gero, Paradise and Diamant's
  retagged table ([S19A](../../SOURCES.md#s19a-retagged-deployment)).
- Vowels: Beguš, Dąbkowski, Sprouse, Gruber and Gero's `codamd.csv`
  (`handv`), and `codasp.csv` (`autovbycoda`) for one sensitivity
  analysis ([S58B](../../SOURCES.md#s58b-spectral-labels)). A label is used
  only when the S58B row is marked focal and its duration matches S19A
  within 1 ms.
- Dates: the `Date` column of S01 `DominicaCodas.csv`
  ([S01](../../SOURCES.md#s01-dominica-dialogues)), joined on coda number.
  sw115b, sw133a and sw134a are 2016.

Every one of the 1,423 wearer codas is accounted for. First failing
reason:

| Reason | Cases |
| --- | ---: |
| target has no usable vowel label | 281 |
| target is a cross-view duplicate | 227 |
| wearer already calling at `t0` | 18 |
| no previous wearer coda ending within 60 s | 65 |
| previous coda has no usable label | 29 |
| another voice still calling at `t0` | 206 |
| an unknown-end other-voice coda in the 120 s history | 57 |
| a duplicate-flagged row in the 120 s history | 42 |
| **retained** | **498** |

sw103a and sw119a have no human vowel labels in S58B, and 52 of
sw119b's 54 wearer codas are excluded at the cross-view duplicate step
(one more is flagged but is excluded earlier for having no usable vowel label). sw133b has no wearer flags. **Duplicate
rule:** 457 rows were flagged. These are wearer codas with the same click
count and every gap within 2 ms on another tag of the same date, and both
sides of each match are flagged. *Clarification after review (the plan
text is unchanged):* "every stored gap" in the plan means the coda's own
first n − 1 gaps (at most 40), which is what both scripts compare. Read
literally, comparing all 40 stored ICI columns, the rule flags 455 rows.
Twelve rows carry stray non-zero values beyond their click count, and two
of them (S19A lines 3513 and 3608) lose their flag under the literal reading.
The retained case list is identical under both readings, so no case or score
changes. Without the flags, 215 more cases would
have been retained, 69 of them with `heard = 1`. These counts are cases
(codas), not animals. **The dominant tag, sw061b (2 March 2015),
supplies 176 of the 498 cases and 91 of the 248 `heard = 1` cases.**

## Result beside the comparison

Switch share by date and tag (switches / cases):

| Date | Tag | `heard = 0` | `heard = 1` |
| --- | --- | ---: | ---: |
| 2014-04-16 | sw106a | 1/17 | 1/6 |
| 2014-04-16 | sw106b | 0/6 | 0/1 |
| 2014-04-24 | sw114b | 0/11 | 0/13 |
| 2015-03-02 | sw061b | 4/85 | 2/91 |
| 2015-03-19 | sw078a | 0/12 | 2/19 |
| 2015-03-19 | sw078b | 0/2 | — |
| 2015-03-19 | sw078c | 0/7 | 0/2 |
| 2015-03-26 | sw085a | 4/53 | 3/60 |
| 2015-03-31 | sw090a | 4/26 | 6/14 |
| 2015-03-31 | sw090b | 0/2 | 1/4 |
| 2015-04-01 | sw091a | 0/3 | 0/1 |
| 2015-04-01 | sw091b | — | 0/2 |
| 2015-04-07 | sw097a | — | 0/7 |
| 2015-04-10 | sw100a | 0/8 | 1/1 |
| 2015-04-10 | sw100b | 0/6 | 0/11 |
| 2016-04-24 | sw115b | — | 0/5 |
| 2016-05-12 | sw133a | 0/5 | 0/8 |
| 2016-05-13 | sw134a | 1/7 | 0/3 |
| **all** | | **14/250 (5.6%)** | **16/248 (6.5%)** |

**Per-date switch counts** *(post hoc, added after review by @siriusfreak)*.
The pooled figures rest on very few events, and one date carries over a
third of them:

| Date | Cases | Switches, `heard = 1` | Switches, `heard = 0` | Share of all 30 switches |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 30 | 1/7 | 1/23 | 2 |
| 2014-04-24 | 24 | 0/13 | 0/11 | 0 |
| 2015-03-02 | 176 | 2/91 | 4/85 | 6 |
| 2015-03-19 | 42 | 2/21 | 0/21 | 2 |
| 2015-03-26 | 113 | 3/60 | 4/53 | 7 |
| **2015-03-31** | 46 | **7/18** | **4/28** | **11** |
| 2015-04-01 | 6 | 0/3 | 0/3 | 0 |
| 2015-04-07 | 7 | 0/7 | — | 0 |
| 2015-04-10 | 26 | 1/12 | 0/14 | 1 |
| 2016-04-24 | 5 | 0/5 | — | 0 |
| 2016-05-12 | 13 | 0/8 | 0/5 | 0 |
| 2016-05-13 | 10 | 0/3 | 1/7 | 1 |

Five of the twelve dates have no switch at all (2014-04-24, 2015-04-01, 2015-04-07, 2016-04-24 and 2016-05-12). Without 2015-03-31
(sw090a/b), the pooled split is 9/230 (3.9%) with the cue vs 10/222 (4.5%)
without it.

The base model is a ridge logistic regression (λ = 1, standardised on
training dates). It uses the wearer's previous vowel, its share of *i* in
the last 120 s, whether its previous coda had switched, ln of the pause,
whether the previous coda was a 1+1+3 and whether another voice
overlapped the previous coda. Scoring leaves one date out at a time.

| Measure | Result | Gate |
| --- | --- | --- |
| `heard` coefficient, all dates (standardised) | −0.288. Negative in all 12 folds (−0.431 to −0.127) | G1 fail |
| Held-out log loss, base vs base + cue | 0.23278 vs 0.23371, gain −0.00092 | G2 fail |
| Eligible dates (≥ 10 `heard = 1` cases) improved | 3 of 6 | |
| Within-tag rotation null, 10,000 shifts | S = −6.00, one-sided p = 0.651 | G3 fail |
| Drop 2015-03-02 (sw061b) from training and test, refit | gain −0.00154, coefficient −0.127 | G4 fail |
| Power: odds × 2 planted when `heard = 1` | supported in 4 of 20 (20%) | |
| Reverse effect (odds ÷ 2) planted | supported in 0 of 20 | |
| *Post hoc:* the same power check with 200 replicates | odds × 2 supported in 46 of 200 (23.0%, Wilson 95% 17.7%–29.3%); reverse in 0 of 200 | |
| *Post hoc:* two-sided Fisher power, 248 vs 250 cases, base 14/250 | 0.20, 0.53, 0.81 and 0.94 at OR 1.5, 2, 2.5 and 3; 80% reached at OR 2.48 | |

The verdict rules require 80% power for "refuted", so the result is
**inconclusive**. The adjusted coefficient is negative, but see the next
section: that sign comes from covariates that share the cue's signal. The
raw difference (6.5% vs 5.6%) disappears once the pause length and an
overlapped previous coda are known. Those two base covariates and the
previous 1+1+3 have the largest positive coefficients (+0.69, +0.47 and
+0.57).

*Correction after review (post hoc check):* the earlier text read this as
fitting the own-state explanation, "in which longer pauses and
acoustically crowded previous codas go with label changes". The plan's
rival, in which a longer pause gives other voices more time to call and so
creates a spurious cue effect, is not what the eligible sample shows.
Cases with an other-voice coda still running at `t0` are excluded, so
pauses barely differ by cue. Medians are 3.70 s with the cue and 3.61 s
without, with quartiles 2.99/3.70/5.10 vs 2.98/3.61/4.47 s. The cue's
correlation with ln pause is 0.14. Stratifying by pause tertile leaves the
cue OR at 1.11 (raw 1.16). Most of the shift comes from `prev_ovl`
(stratified OR 0.80). That covariate is itself another voice calling, so
it does not separate the exchange explanation from own state. Neither
covariate is shown to cause switches.

### Post hoc: the cue's sign depends on the covariates

*Added after review by @siriusfreak on
[#445](https://github.com/DenisSergeevitch/whales2human/pull/445); not in
the plan, not a gate. Every number below was recomputed by our scorer, and
the checker reproduces the odds ratios and the ridge coefficients.*

| Model (same ridge objective, standardised) | Cue effect | Folds with negative cue coefficient | Held-out gain from adding the cue |
| --- | --- | ---: | ---: |
| Raw 2 × 2 | OR **1.16**. Exact 95% CI 0.52–2.64, date-clustered Wald 0.55–2.45, Fisher p 0.71 | | |
| Mantel–Haenszel by tag / by date | OR 1.53 / 1.48 | | |
| Cue only | +0.073 | 1 of 12 | −0.0026 |
| Own vowel history and previous type, no pause, no `prev_ovl` | +0.063 | 1 of 12 | −0.0030 |
| Cue + ln pause | −0.044 | 10 of 12 | −0.0024 |
| Cue + `prev_ovl` | −0.096 | 11 of 12 | −0.0021 |
| Cue + ln pause + `prev_ovl` | −0.284 | 12 of 12 | −0.0005 |
| Full planned model | −0.288 | 12 of 12 | −0.0009 |

`prev_ovl` (another voice overlapped the wearer's previous coda) is itself
an "another voice was calling" signal. Of the 226 cases with `prev_ovl`,
165 also have the cue (phi 0.42), and switches are more common with it
(19/226 vs 11/272, OR 2.18). The planned adjustment is legitimate, and the
cue lowers held-out skill in every version above. But the earlier wording
"pointed the opposite way to the prediction in every fold" mostly reflects
`prev_ovl` and the pause absorbing the cue's share of the signal. It does
not show an effect against the prediction. The cue's direction is
undetermined.

*Earlier version of the short answer (kept for the record):* "Its fitted
effect pointed the opposite way to the prediction in every fold."

Planned sensitivity analyses (not gates):

1. **Clean targets.** After dropping targets that overlap any other-voice
   coda, 327 cases remain. Switch share is 11/136 with `heard = 1` and
   11/191 without. Gain −0.00222, coefficient −0.199, negative in all 12
   folds. This filter uses marks after `t0`, so it is a label-quality
   check, not a forecast.
2. **Automated label** (`autovbycoda`, `?` treated as unlabelled). There
   are 419 cases, with switch share 11/209 vs 10/210. Gain −0.00239,
   coefficient −0.083, positive in 2 of 14 folds.

### Post hoc diagnostic: same transitions, two labels

*Added after review; not in the plan, not a gate, nothing refitted.*
Following a comment by @vezmenov on
[#445](https://github.com/DenisSergeevitch/whales2human/pull/445), the
scorer joins the hand-label (498) and automated-label (419) case tables on
the previous and current S19A lines. Only **385** transitions are in both.
Our own code reproduces every count in that comment:

| Same transitions | n | Both switch | Hand only | Automated only | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Other voice's coda in gap (`heard = 1`) | 191 | 10 | 4 | 0 | 177 |
| No such annotation (`heard = 0`) | 194 | 6 | 1 | 1 | 186 |

- On the common transitions the hand split is 14/191 vs 7/194, and the
  automated split 10/191 vs 7/194. So the two sensitivity rates (16/248
  vs 14/250 and 11/209 vs 10/210) differ mainly by **sample**, not by
  label. Restricting to common support drops 2 of 16 hand switches with
  the cue but 7 of 14 without it (4 of those 7 on sw061b). Of the
  automated switches outside common support, 3 of 10 without the cue are
  on sw103a, which has no human labels.
- The two methods agree on the direction (*a*→*i* or *i*→*a*) of all 16
  switches they share. **Nine of those 16 are on 2015-03-31** (8 on
  sw090a, 1 on sw090b).
- Without 2015-03-31, the common-support split is 4/176 vs 4/169 with
  the automated label and 8/176 vs 4/169 with the hand label.

These descriptive counts come from a post hoc join of the same
recordings. They do not change any gate, and the **verdict stays
inconclusive**. They show that the shared, label-robust switches are
concentrated on one date. The two similar marginal rates do not mean
that the same rare events were measured twice.

### Post hoc: label reliability (exploratory)

*Added after review by @siriusfreak; not in the plan, not a gate.*

- Of the 958 wearer codas that carry both a usable human and a usable
  automated label, the two agree on 914. All 44 disagreements are human
  *i* and automated *a*.
- Of the 30 hand-label switches, 16 are corroborated: both codas carry the
  same automated as human label (10 with the cue, 6 without). Five are
  contradicted (4 and 1). Nine cannot be checked because the automated
  label of one coda is `?` (2 and 7). The unchecked switches include two
  *a*→*i*→*a* flickers on sw061b (S19A lines 177/180 and 239/241, all
  without the cue).
- Restricted to the 367 cases whose two codas carry identical hand and
  automated labels, the split is 10/182 vs 6/185, an OR of 1.73 (exact
  95% CI 0.56 to 5.93, Fisher p 0.32). Nine of those 16 switches are on
  2015-03-31.

This leans toward the prediction, but it is post hoc, rests on 16 events
and comes mostly from one date. It does not change the verdict.

**Counterexamples.** On sw090a the wearer switched after another voice
in 6 of 14 cases, against 4 of 26 without one. On sw061b, with the most
cue cases, it switched in 2 of 91 after another voice and 4 of 85
without.

## Independent check

`experiments/vowel_switch_check.py` was written by a separate agent from
the plan text alone, without reading the scorer. It has its own `Decimal`
parser, its own selection loop and a Cholesky Newton solver for the
**same** penalised objective and standardisation. It reproduced every
exclusion count by tag, all 498 cases (the case tables are
byte-identical), every coefficient and fold sign, both log losses to 12
decimals (difference 0), the per-date gains, S, the G4 refit and both
sensitivity analyses. It does not run the rotation or power simulations.
Its notes on ambiguous points in the plan (blank `Focal` rows only on
sw133b, mixed S01 date formats, a wearer coda ending exactly at `t0`,
`codasp.csv` lacking `Duration`) match the scorer's choices. See the
[replay section](../../experiments/README.md#vowel-switch-after-another-voice).
This checks the calculation on the same data. It is not a replication.

## What this cannot exclude

- **Power.** Switches are rare (6%). The raw odds ratio is 1.16, and its
  exact 95% interval (0.52 to 2.64) includes both no effect and a
  doubling. Only an odds ratio of about 2.5 is detectable with 80% power,
  and a real doubling would be missed about three times in four (23% power
  in 200 post hoc replicates; the planned 20 gave 20%, Wilson 95% 8%–42%).
  This is the strongest limitation. *Earlier version:* "a real doubling of
  the odds would be missed four times in five."
- **Annotation coverage.** `heard = 0` counts only annotated codas. An
  unannotated other-voice coda in the gap would put a case in the wrong
  group.
- **Depth and posture** are not modelled. They are the main unmodelled
  own-state rival. [#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
  reports that within 1+1+3 codas *a* makes up 35.5% (169/476) of labels
  shallower than 20 m and 95.4% (188/197) at 40 m or deeper, so *i* is
  the shallow vowel (figures checked against the table in
  [#345's page](ship-noise-vowel-audit.md), not recomputed from depth
  records here). *Earlier version* (vowel reversed, corrected after
  maintainer review): "*i* makes up 35.5% … and 95.4%". A wearer that changes depth between two
  codas could therefore switch vowel without any response to another
  voice. If other voices call more often during descents or ascents, that
  would also mimic or mask a cue effect. Depth from
  [S06](../../SOURCES.md#s06-depth-and-posture) exists for every retained
  tag, but this PR does not use it. *Post hoc wording, added after review
  by @siriusfreak.*
- **Pulled toward, or disrupted?** The outcome counts *any* switch. It
  cannot separate a wearer pulled toward the other voice's vowel from one
  whose vowel is disrupted by hearing another voice. Matching is the
  sharper question, and it is the one
  [#168](https://github.com/DenisSergeevitch/whales2human/pull/168) asks
  directly with the other tagged whale's vowel as the cue. Our plan records
  that #168 found very few qualifying exchanges on these paired tags. This
  PR cannot test matching by construction. S58B labels only wearer codas,
  so another voice's coda has a known vowel only when it is a cross-view
  duplicate of a labelled wearer coda on another tag, and the duplicate
  rule removes all of those. None of the 248 retained cue cases has one.
  *Post hoc, after review by @siriusfreak:* with the flags switched off,
  27 of 317 cue cases have such a labelled other-voice coda (the latest
  one finishing in the gap). The wearer kept its vowel in all 27: in 15
  the vowels differed, in 11 they matched and 1 is ambiguous. So these
  duplicate views show no switch toward or away. Local voice numbers
  identify no animal.
- **Independence.** All tags overlap S01 and earlier S19A studies, and
  one tag supplies over a third of the cases. Cases are codas, not
  whales.

## Next decisive test

Use recordings with more vowel switches per wearer. Examples are longer
fully annotated bouts, or several labelled wearers in exchanges where
another unit joins. Require at least 100 switches across at least five
wearers, with no tag above a third. Freeze the same model and gates, and
add depth change from the tag sensors to the base model. Vowel labels for
non-wearer codas would allow a direct test of vowel matching, which
separates being pulled toward the other voice from being disrupted (see
#168). Following
@vezmenov's comment on #445, also report the hand/automated agreement on
the common transitions, and cap any one date at a third of the switches
that both label methods agree on (post hoc addition to this wording).

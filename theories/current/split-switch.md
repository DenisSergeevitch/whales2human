# T02 · Does a split opening precede a switch by the tag wearer?

**The test was inconclusive.** Would a whale that had clicked evenly switch to
two long gaps followed by two short ones after another voice used that rhythm?
Neither of the two qualifying split cues preceded a switch. There were none
in five comparisons either. One apparent switch in the excluded calls began
**569 ms before the fifth click arrived**.

In a broader sample, the tagged whale used the split rhythm after 7 of 24
split openings and 10 of 81 other openings. Five of those seven matches
repeated the tagged whale's own last rhythm. Adding the cue to a forecast
based on recent calls and tempo **worsened predictions on both dates where
the two kinds of cue could be compared**. With earlier movement included, the
[cue still gave no reliable gain](#does-prior-movement-explain-the-forecast-gain).
In [five overlapping repeats](#could-the-fifth-click-guide-a-call-already-in-progress),
the first short gap ended before the other voice's fifth click arrived.
The tests reuse the dialogues annotated by Sharma et al., Project CETI and
the Dominica Sperm Whale Project ([S01](../../SOURCES.md#s01-dominica-dialogues)).

Owner @storozhukkk · [PR #16](https://github.com/DenisSergeevitch/whales2human/pull/16) ·
[T02 parent](shared-rhythm.md) · [W03](../../discoveries/paired-starts.md).
OpenAI Codex chose the question, froze the analysis, implemented and scored it,
and independently checked the cases and predictions.

## Prediction before the return

The previous wearer opening was regular by W03's definition. At the arrival of
the fifth click of the first qualifying incoming opening, predict a subsequent
split opening in the wearer's next annotated coda. The split definition uses
two long (200–320 ms) followed by two short (100–200 ms) gaps, with the former
pair at least 1.4 times as long as the latter. Additional clicks are allowed,
so the cue is available at click five. Compare other valid five-click openings.
Require more than 250 ms and no more than 8 s to the observed return start.

The tagged animal's previous rhythm, local repertoire, rhythm of the caller,
and shared activity could account for a subsequent similarity. The history
forecast uses recent wearer and non-focal annotation counts and split fractions,
the wearer's last span, elapsed time, and the incoming span. The second forecast
adds the split indicator. Each is fit using only other recording dates. The
[plan](../../experiments/split-switch-plan.md) was committed as `89bb342` before
outcomes, followed by scorer `06b7efa`. No cutoff was selected on the scores.
We measure the squared error of each predicted probability (Brier loss,
lower is better), average within each date, then give each date equal weight.
The planned minimum improvement was 0.01.

This study asks a different question from [#8](https://github.com/DenisSergeevitch/whales2human/pull/8)
(first-gap adjustment), [#9](https://github.com/DenisSergeevitch/whales2human/pull/9)
(opening tempo) and [#12](https://github.com/DenisSergeevitch/whales2human/pull/12)
(duration and time reversal). The source recordings overlap those studies.
[#17](https://github.com/DenisSergeevitch/whales2human/pull/17) examines
near-simultaneous starts on the six later dates. Here the receiver must start
after the fifth click, and we exclude all six of those dates.

## Coverage and selection

Of 3,030 codas on the seven development dates across all tags, 104 rows were
flagged by conservative timing and cross-tag attribution checks. One fixed tag
per date provided 2,454 codas (13,895 clicks) including 865 wearer starts
and 1,589 non-focal codas. We treat role 1 as the tagged animal following
the local convention in [W02](../../discoveries/dive.md). Other roles may
group different animals. We did not independently reassign the acoustics.
Timing and gap checks help flag disputed calls.
Arrival at the tag approximates receipt by
its wearer, with the 250 ms lead serving as a timing guard on annotation and
propagation uncertainty. We cannot verify a direct sound path, hearing,
or full annotation coverage. The six spent dates were excluded entirely.

| Disposition of each wearer start | Regular prior (planned) | Any valid prior (sensitivity) |
| --- | ---: | ---: |
| Last in REC, no next start in that file | 72 | 72 |
| Prior opening ineligible or invalid | 753 | 19 |
| No qualifying incoming annotation | 23 | 499 |
| Ambiguous prior, cue or target | 0 | 3 |
| Target already started by fifth arrival | 8 | 119 |
| Target starts within 250 ms of fifth arrival | 2 | 19 |
| Return after 8 s | 0 | 28 |
| Target lacks five positive clicks | 0 | 1 |
| Scored | 7 | 105 |
| Total wearer starts | **865** | **865** |

Each interval between consecutive annotated wearer starts supplies at most one
opportunity. The no-cue and no-follow-up rows are abstentions. Missing markings
cannot measure silence. We condition on a positive observed return, with valid
first-five timing, and therefore do not predict the probability of any return.
The attribution checks use complete annotations, including later clicks.
Only the forecast features are limited to what was recorded by click five.
In the tables a dash means no eligible returns in that group.

## Primary result

| Date | Split next after split cue | Split next after other cue |
| --- | ---: | ---: |
| 2014-04-29 | 0/2 | — |
| 2015-03-26 | — | 0/4 |
| 2015-03-31 | — | 0/1 |
| Total on 3 dates, 4 REC | **0/2** | **0/5** |

The equal-date Brier losses are both zero because all observed outcomes are
non-split and all training outcomes are zero. Whole-date sign flips are tied
(8/8). No recording had both cue classes for the planned rotation. Both split
cues came from the same recording. The wearer started more than two seconds
after the fifth arrival and kept a regular rhythm in each case.

| Prior wearer / cue / next wearer (CSV row) | Lag from fifth arrival | Prior / next form |
| --- | ---: | --- |
| 3442 / 3443 / 3444 | 2.049 s | regular / regular |
| 3444 / 3445 / 3447 | 2.558 s | regular / regular |

Those two counterexamples disprove an obligatory switch for those recorded
returns only. The two examples share row 3444. In the second, another
incoming call (3446) had already begun before the wearer returned. The
forecast always uses the first qualifying cue. Raising the margin to one
second removed one comparison and left both misses. All six alternative
same-date tag substitutions had zero split outcomes. The sample falls well
below the planned support of 30 per class and
four dates with both classes.

## Broader sensitivity

The first score motivated the single broader rule in
[`8e58cdb`](https://github.com/storozhukkk/whales2human/commit/8e58cdb)
([sensitivity plan](../../experiments/split-switch-sensitivity.md)). Include any
valid previous wearer opening and add its regular and split indicators to both
models. This admits repetition as well as switching. All other primary settings
were retained. Score once, then check the non-split prior subgroup, one-second
margin, and same-date tag substitutions.

| Date | After split cue | After other cue | Baseline Brier | + cue Brier |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | — | 0/6 | .07243 | .06994 |
| 2014-04-24 | — | 0/4 | .00000 | .00000 |
| 2014-04-29 | 0/2 | 0/1 | .00001 | .00063 |
| 2015-03-02 | 7/22 | 6/33 | .14196 | .14772 |
| 2015-03-19 | — | 3/13 | .06649 | .06781 |
| 2015-03-26 | — | 0/20 | .00647 | .00483 |
| 2015-03-31 | — | 1/4 | .26332 | .25162 |
| Total on 7 dates, 29 REC / equal-date losses | **7/24** | **10/81** | **.07866787** | **.07750676** |

Five of seven exposed successes were repetitions of a previously split wearer
opening (5/6 after a split incoming cue versus 7/11 after other cues). With a
non-split prior the raw comparison is 2/18 versus 3/70. In both apparent
switches after a split cue, rows 581/583/586 and 613/615/616, the first pair
of preceding wearer gaps already lasted much longer than the second pair
(about 2.19 and 2.79 times as long). Those openings met neither the regular
nor the split rule. All seven exposed successes are from March 2.
One counterexample on that day, 994/996/997, increased predicted split risk
from about .33 to .49, but the next opening did not meet the split rule. The
forecast with sound performed worse overall on that date.

The simple previous-form persistence forecast gives Brier .10060. Both fitted
models improve on it, but adding the cue gives only **+.00116111** equal-date
gain despite positive cue slopes in all seven held-date fits. The losses grew
by .00062 on April 29 and .00575 on March 2. Every positive date gain came
from a date with zero split cues. The extra predictor can change the other
fitted coefficients and the intercept even for those forecasts.
The sign-flip tail is 42/128. This is descriptive because the training sets
overlap and there are only seven dates. March 31 contributes the largest
gain (.01170). Omitting its loss gives −.00059587. Refitting after dropping
March 2, March 26 or March 31 individually also reverses the gain.
There are just two dates with both cue classes, and the 19 mixed-block
rotation cases all belong to March 2,
so the prespecified rotation check is unavailable.

| Sensitivity | Scored returns | Split cue vs other | History Brier | + cue Brier | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Non-split prior only | 88 | 2/18 vs 3/70 | .04363 | .04182 | +.00182 |
| More than 1 s margin | 80 | 4/16 vs 8/64 | .07709 | .07982 | −.00272 |

With non-split priors, the sign-flip tail is 26/128. The 16 movable cases are
again a single date. Same-date tag substitutions of the broader sample gave
gains from +.00027 to +.00531, all below .01. These are sensitivity checks on
the same archive. None is independent replication.

## Could shifting the cue produce just as many matches?

After seeing the broader result, we recorded a [descriptive check](../../experiments/split-switch-sensitivity.md#post-hoc-check-of-the-seven-matches)
in [`66a8ed0`](https://github.com/storozhukkk/whales2human/commit/66a8ed0).
We retained the planned groups with both cue types, defined by recording,
annotated caller role and 200 ms opening-span interval. Within each group,
we shifted the sequence of split indicators cyclically against the same
wearer returns. We counted raw matches without fitting a model. The planned
multi-date model check remains unavailable.

Only **one of the seven matches** fell in these groups. The other six had
no alternative cue type in their group. Three groups of 3, 5 and 2 returns
had no split returns at all. Only the fourth group could change the count.
In `sw061b003`, role 2, 800 to under 1,000 ms, six of nine cues were split
and two wearer returns were split. The sole match (1172/1173/1174) repeated
the prior form. The other split return (523/524/526) followed a different cue.

The nine possible alignments gave zero matches once, one match four times
and two matches four times. **Eight of nine tied or beat the observed one**,
equivalently 240 of 270 combinations across the four groups. The expected
count is 6 × 2 / 9 = 1.33. We independently verified the distribution by
shifting the returns and combining the four frequency tables. These shifts
are dependent comparisons on one date. The informative group spans 2,550 s,
so even matching recording, role and tempo may mix different activities.
Neither apparent switch after a split cue was testable by this control.

## Had the return already started?

We [planned this audit](../../experiments/split-switch-sensitivity.md#timing-audit-of-excluded-starts)
in [`3064087`](https://github.com/storozhukkk/whales2human/commit/3064087)
after seeing the scores. We checked the same [S01](../../SOURCES.md#s01-dominica-dialogues)
sequences just before the timing exclusions. Each cell counts split openings
among valid wearer returns. Only the last row enters either forecast.

| Wearer start relative to click five | Regular prior, split cue | Regular prior, other cue | Any prior, split cue | Any prior, other cue |
| --- | ---: | ---: | ---: | ---: |
| By click five | 1/3 | 0/5 | 23/30 | 11/88 |
| More than 0 through 250 ms later | — | 0/2 | 1/6 | 5/12 |
| More than 250 ms through 8 s later | 0/2 | 0/5 | 7/24 | 10/81 |

The only match after a regular opening was the **same March 26 example as
[W03](../../discoveries/paired-starts.md)**. After row 1783, the wearer
started row 1785 just 235.8 ms after row 1784 began. Click five of 1784
arrived 804.57 ms into that call. The return was already 568.77 ms underway
and had even started before click two. W03 flags the source assignment as
weaker here. Given correct roles and direct paths, the wearer could not have
waited for the complete pattern to start. Earlier cues, a shared schedule
or adjustments after starting remain possible.

In the broader sample, 20 of the 23 matches already underway repeated a
split prior. The 23 came from March 2, 19 and 26 (16, 4 and 3 respectively).
One additional target in each time band lacked a valid opening and is omitted
from the broader denominators above. The two samples overlap. Timing groups
can differ in tempo and activity, so these counts cannot measure an effect
of waiting longer. The [replay](../../experiments/README.md#split-switch)
lists the excluded matches and independently checks the timing counts.

## Could the fifth click guide a call already in progress?

**Five pairs rule out waiting until click five to complete the first short
gap**, conditional on the labels and direct paths. In all five the second voice
repeated its prior rhythm. They tell us about timing during repeats. They cannot explain
a change of rhythm.

We [planned this check](https://github.com/storozhukkk/whales2human/commit/9435d51)
after seeing the 23 early matches. Call the incoming voice A and role 1 B.
In the annotated split pattern B3 completes the two long gaps, B4 completes
the first short gap and B5 the second. If A5 guided B4, the sound travelling
via B to the recorder could arrive no sooner than A5 arriving directly.
We counted B4 earlier by more than 2 ms. We use the annotation screening
tolerance for every column. Actual timing uncertainty is unknown.

| Matches already underway | B2 before A5 | B3 before A5 | B4 before A5 | B5 before A5 | B3 before A4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 23 | 19 | 14 | 7 | 0 | 6 |
| 15 after screening | 11 | 10 | 5 | 0 | 5 |
| 3 screened outside March 2 | 3 | 3 | 1 | 0 | 1 |

We excluded eight pairs with an opening click within 2 ms of a mark in a
different coda in the same recording. No further pair had overlapping calls
assigned to the same role. For instance, A5 and B5 at rows 1787/1788 differ
by only 0.0072 ms. We cannot tell whether this is one click marked twice.

| Date in 2015 | B4 early / screened matches | A/B rows and lead in ms |
| --- | ---: | --- |
| March 2 | 4/12 | 521/522 (87.28), 781/782 (35.30), 783/784 (46.53), 789/790 (49.02) |
| March 19 | 0/1 | None |
| March 26 | 1/2 | 1923/1924 (35.26) |

The same five had B3 before A4. Neither of the two screened changes from a
non-split prior had B4 before A5. In the [W03](../../discoveries/paired-starts.md)
example 1784/1785, B3 came **35.30 ms before** A5 but B4 came **126.65 ms
after**. An adjustment to the first short gap remains possible there.
Every scored return starts after A5 by design. We keep these 23 overlapping
pairs outside both forecast models. Overlapping histories, uncertain
attribution and unverified paths preclude a population frequency estimate.

## Does prior movement explain the forecast gain?

**Adding the split indicator slightly increased error after accounting for
motion.** The original individual sensor requests failed (HTTP 403/401).
We later retrieved seven processed tags from [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
via the archive. We [froze the motion comparison](https://github.com/storozhukkk/whales2human/commit/43ad5e9)
before calculating these scores. The [S01](../../SOURCES.md#s01-dominica-dialogues)
outcomes were known. This tests a rival explanation on the same dates.

Each model now also knows the recipient tag's depth, vertical speed, pitch and
pitch change. Use trailing medians of five 10 Hz samples ending one and six
seconds before the first incoming click. See the [alignment and coverage rules](../../experiments/split-switch-sensitivity.md#does-the-cue-add-anything-over-prior-motion).
The input series are processed. Filter lag and alignment to the tag clock
remain uncertain. Role 1 is a working assumption, especially given the
[cross-tag warning in #21](https://github.com/DenisSergeevitch/whales2human/pull/21).
The tag measures one animal's motion. It cannot establish who heard the cue.

All seven primary cases survived, still with no split outcomes. Three broader
cues (3231, 3233, 3235) fell after the suspected release of tag sw106a.
They remain in the earlier S01 analysis. On the remaining 102
returns, 7/24 versus 10/78 were split. Each row compares identical returns
with and without the split indicator. Positive gain means less error.

| Broader sample | Baseline Brier | Plus cue | Gain | Date sign flips at least as favorable |
| --- | ---: | ---: | ---: | ---: |
| 102 covered | .07945199 | .07886328 | +.00058871 | 46/128 |
| Same 102 with motion | .07107497 | .07200714 | −.00093217 | 68/128 |
| 80 screened | .09260061 | .09047303 | +.00212758 | 38/128 |
| Same 80 with motion | .08694207 | .08698232 | −.00004024 | 68/128 |

On the two dates with both cue types among the 102 returns, gain with motion was −.00867
(April 29) and −.02056 (March 2). Across seven refits dropping one date it
ranged from −.01576 to +.00487, including −.00129 without March 2. The sign
is unstable. The data cannot establish that motion accounts for the effect.

A [final attribution check](https://github.com/storozhukkk/whales2human/commit/f563cc8)
extended the same click and role checks to all three calls. It removed
21 triples with competing marks. Two histories contained flagged starts
(cues 918 and 971), one already excluded, for 22 exclusions in total. This left 6 primary cases
(0/2 vs 0/4) and 80 broader cases (6/20 vs 6/60). Of the two apparent
switches, 581/583/586 lost eligibility because rows 585 and 586 have
competing marks. In the remaining 613/615/616, the cue helped (probability .26 to
.39 with motion), but at 994/996/997 it raised the probability from .10 to
.29 before a non-split return. No comparison met the planned .01 gain and support rules.

## Reproduce and move the question forward

[Replay commands](../../experiments/README.md#split-switch) regenerate the
selection and both fitted forecasts from the checksum-pinned S01 table.
A separate Decimal timestamp search and augmented-matrix least-squares solver
matched all 7 and 105 cases and both sets of probabilities to eight printed
decimal places. It also found no equal-gap, same-tag duplicate rows within
2 ms across different REC labels. The source row locators above were checked
directly. The detailed scorer prints every eligible triple, lag, binary
outcome and both predictions. No source data are bundled.

The independent implementation also agreed on all 115 signed margins
to 0.001 ms, the eight disputed pairs and both motion-adjusted predictions
to eight decimals for every covered and screened return. These are checks
on the same recordings. The next decisive test would apply the frozen
regular-to-split forecast to new paired tags with independently identified
callers. It needs both cue types across encounters, sound-path checks,
prior movement and verified coverage even when the wearer stays quiet. Retain W03's timing constraint
and its original examples. No new discovery is proposed.

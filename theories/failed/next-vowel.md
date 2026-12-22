# T-56 · Can one whale's opening gap predict the sound of another's next call?

**Adding the gap made the probability forecast slightly worse.** On 104
eligible exchanges, the tagged whale's next recorded call had the same
spectral category as its previous one 103 times. Even rotating outcomes
within five-minute stretches gave **100.5 repeats** on average. There was
little room to distinguish a response to a particular call from a
persistent local pattern.

[Plan before scoring](https://github.com/DenisSamilton/whales2human/blob/9872ef325002784bedbe3d47afdb88e7ad973f7d/experiments/vowel-plan.md) · [Replay](../../experiments/README.md#next-coda-spectrum) · [PR #56](https://github.com/DenisSergeevitch/whales2human/pull/56) · @DenisSamilton with OpenAI Codex

## What was predicted

[Beguš et al.](../../SOURCES.md#s58b-spectral-labels) describe two patterns in
the frequency spectrum of a group of clicks, or coda. They call the pattern
with one prominent band *a* and the one with two *i*. These are acoustic
labels. The authors found *i* more often in some rhythms than others within
the same call. We asked whether the timing of **one voice** helps forecast
the spectral category of **a different voice**, before that voice enters.

At 320 ms from the start of a non-focal call, predict *i* for the next
recorded focal call starting within ten seconds. The baseline knows the
tag wearer's previous category, duration, first gap and time since that
call, recent activity of both sides, and the wearer's depth and pitch
history. The second model adds whether the other voice's first gap was
at least 200 ms. We expected a higher probability after a long gap.

Raw counts looked promising. The target was *i* after **32/67** long gaps
and **11/37** shorter gaps. But one date supplied 64 of the 67 long gaps.
We trained on other dates and averaged each model's squared probability
error (Brier score) equally over dates with targets. Lower is better.

| Date | Scored | Long | Prior behavior and context | With gap | Fitted long effect |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 0 | 0.001471 | 0.001254 | +0.008771 |
| 2014-04-24 | 0 | 0 | — | — | — |
| 2014-04-29 | 0 | 0 | — | — | — |
| 2015-03-02 | 80 | 64 | 0.039132 | 0.039610 | −0.011930 |
| 2015-03-19 | 4 | 3 | 0.008961 | 0.010715 | +0.019397 |
| 2015-03-26 | 14 | 0 | 0.079957 | 0.079591 | +0.005787 |
| 2015-03-31 | 3 | 0 | 0.002644 | 0.003135 | +0.015289 |
| **Five scored dates** | **104** | **67** | **0.026433** | **0.026861** | |

The fitted effect is the change in predicted probability before clipping,
learned on the other dates. It reversed when March 2 was held out. The
extra feature helped on 50 cases, hurt on 43 and tied on 11. The size of
the errors and the date weights matter. The gain of **−0.000428** fails
the [planned test](../../experiments/vowel-plan.md). This rejects the
specific forecast here. One change of category provides little evidence
about what predicts a switch.

## How hard was it to overturn?

- We rotated long and short labels within five-minute blocks and refit
  the models 999 times. Only 62 cases in 13 blocks could change labels.
  Mean gain was −0.000483 (SD 0.000118), upper tail 0.442. Flipping whole
  date effects gave 27/32 at least as favorable. Shared training sets and
  few dates limit these comparisons.
- Removing March 2 and refitting gave −0.004624. Removing March 19 instead
  changed the sign to +0.000154, well below the planned +0.005 threshold.
  The other deletions were negative. The small difference is fragile.
- Requiring 250 ms from forecast to target gave −0.000339 on 91 cases.
  Requiring the other call to end before the target started gave −0.000391
  on 82. These checks reduce overlap concerns. Neither can establish when
  the animal started preparing its call.
- Both models missed the same single case at a probability threshold of
  0.5. On March 26, the wearer's **6769** was *a*. After **6780** opened
  with a 44.47 ms gap, **6770** was *i*. The baseline gave *i* probability
  0.1666 and the gap reduced it to 0.1625. These are Assayag coda IDs,
  ordered by time. The automated label for 6770 is ambiguous. Rescoring
  the 91 definite automated targets gave −0.000422 but omitted this switch.
- [After seeing 103 repeats](https://github.com/DenisSamilton/whales2human/commit/30b40d81ca4ef2aede83c15b635594954223dc63),
  we held prior labels fixed and rotated targets instead. Across a whole
  date the expected repeat count was 58.18. Restricting rotations to the
  local blocks raised it to 100.5. Only six cases had a different target
  available in their block. This describes local prevalence. In 44 cases
  a target also serves as a later predictor, so these are dependent observations.

## Could it transfer to April 12, 2016?

**Unknown.** This [additional recording](../../SOURCES.md#s19a-retagged-deployment)
is absent from [S01](../../SOURCES.md#s01-dominica-dialogues). We
[froze the code](https://github.com/DenisSamilton/whales2human/commit/772acc3c9e65f3be9c6eb50ed785f81c596f9efa)
before checking it. All 47 focal IDs joined, but every manual label was blank.
Of 87 other calls, 24 failed the gap window, two had competing marks, six
already had a focal start and 45 lacked a suitable prior call. The ten
remaining opportunities lacked a prior label.

We then [specified an exploratory check](https://github.com/DenisSamilton/whales2human/commit/c4cabeb2873d958d9d5883a8b55cf2feba639608)
using automatic labels throughout, including training. This changed the
development sample to 90 cases on six dates. All 90 repeated, with error
0.015631 versus 0.018813 with the gap. Of the 47 transfer labels, 12 were
*a*, nine *i* and 26 ambiguous. Of ten possible cues, seven lacked a usable
prior label and one reused a prior call. Both remaining gaps were long.

| Prior → cue ID | Baseline P(*i*) | With gap | Next focal start after cutoff |
| --- | ---: | ---: | --- |
| 8050 → 8060 | 0.091244 | 0.100719 | 757.066 s, different segment |
| 8091 → 8092 | 0.765517 | 0.771764 | 19.579 s, different segment |

Neither forecast had a recorded target in the same segment within ten
seconds. Missing annotations cannot demonstrate silence. Both transfer
scores are undefined. Treat this date as examined.

## Sample and checks

We combined [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) timing
and focal flags, [Beguš et al.](../../SOURCES.md#s58b-spectral-labels)
spectral judgments and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
pressure and pitch on one tag per [development date](../../experiments/README.md#which-recordings-count).
All six previously scored later dates stayed out. Of 2,462 calls (14,007
available marks), 955 were focal. The 1,507 others gave the following flow.

| Stage | Excluded | Remaining |
| --- | ---: | ---: |
| First gap outside 15–320 ms | 823 | 684 |
| Competing mark within 5 ms | 30 | 654 |
| Focal call already started during opening | 47 | 607 |
| Missing, unfinished, distant or unsuitable prior call | 377 | 230 |
| Unknown prior label or disputed credit | 37 + 1 | 192 |
| Another cue already selected for this prior call | 64 | 128 |
| Missing sensor coverage | 0 | 128 |
| No eligible next start or missing target label | 18 + 6 | 104 |

We use the source teams' acoustic assignments, independent of the future
label. We require agreement between the focal flag and role 1 and screen
for duplicate focal credits on simultaneous tags. Other roles can pool
animals. The archive has at most 40 gap columns, even for one 54-click
record. We screen available marks only. The forecast assumes the released
segmentation and previous category are available. Timing is at the sensor.
We cannot verify direct paths, hearing, source identity or an intended reply.

A [post-score audit](https://github.com/DenisSamilton/whales2human/commit/08c16bba7fd0306e8251f5cc1f6bc8508f207fb6)
found eight focal IDs with unequal timing and spectral click counts. Only
5092 entered either scored sample (eight versus five clicks). Removing it
and refitting gave gains of −0.000442 manual and −0.003230 automated.
Holding March 19 and March 26 out together because the metadata name the
same wearer gave −0.000159 and −0.002414 respectively.

Codex designed the test and prepared the replay. A second implementation
used direct scans and augmented least squares. It matched all 104 manual
and 90 automated cases, both probabilities within 0.000000001 and zero
scorable transfer cases. This checks the calculation on shared recordings.

The next test needs new encounters with both gap classes, continuous
coverage, independently assigned callers and enough within-bout category
changes to challenge persistence.

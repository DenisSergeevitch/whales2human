# Five timing cues did not transfer consistently to click six

T-893 · [#893](https://github.com/DenisSergeevitch/whales2human/pull/893)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/26470e85f8cfaefd27ed0b2cfcdb1207fc9fa141)
· [Replay](../../experiments/README.md#five-forecasts-at-click-five)
· [Check](../../experiments/crossings_check.py)

**Retire the five transfer claims.** Trained in the Pacific,
each rule lost to a rival in both Dominica and the Galápagos.
Four lost to simply borrowing the next interval from similar
openings. The fifth lost to a model without the proposed feature.
Changing the training archive sometimes reversed the comparison.

## One rival for five targets

At click five we know four intervals. For each test opening find
the 25 training calls with the closest four log intervals in
standard deviations of the training archive. Borrow just their
fifth intervals. Combine each borrowed value with the actual
test opening and recompute the target. Predict the median of
the 25 answers or the fraction positive for a binary event.
This keeps the dependence of the target on timing already observed.
It differs from [#885](https://github.com/DenisSergeevitch/whales2human/pull/885)
in matching all four positions and testing five other outcomes.

The [corrected screen](https://github.com/weals-theater/whales2human/blob/97639483678c911d4da0b50276bd02feb87e31c3/experiments/cue-tests/all.tsv)
left these five tests open. Write a through e for log intervals.
Each original regression used a through d and log elapsed time.
The stronger one also has all three absolute changes between
consecutive observed log intervals. Add one specified cue to each.
Use ridge penalty 10 after training standardization. A second
rival always uses training median or event frequency. Binary
outcomes use clipped Brier loss. Others use absolute error.
Average cases within date, then dates equally.

| Key | Cue | Question about the fifth interval |
| --- | --- | --- |
| Wave | closeness of a and d | How close is e to b? |
| Even | d−b | Does e exceed both a and c? |
| Hollow | lower outer minus higher inner gap | How close is e to the average of b and c? |
| Hinge | distance between a and d | Do b→c and d→e change in the same direction? |
| Horizon | larger inner minus larger outer gap | How much closer is e to the first pair's mean than the second pair's? |

Even is an exact linear combination of existing columns. Adding it
can change the ridge penalty but supplies no new measurement.

## The five failures with Pacific training

Here are all scores on Dominica, smaller is better. The first
two columns of losses reproduce the earlier comparison. Bold
indicates the lowest loss in each row.

| Key | Original | With cue | Stronger | Stronger + cue | Donors | Constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wave | .26443 | .22088 | .24405 | .20504 | **.15742** | .19278 |
| Even | .21401 | .21390 | .21388 | .21379 | **.18897** | .28646 |
| Hollow | .21069 | .17714 | .20297 | .17389 | **.14129** | .15216 |
| Hinge | .25941 | .25914 | .26322 | .26366 | .29365 | **.25520** |
| Horizon | .23173 | .21503 | .21700 | .15700 | **.12600** | .20920 |

For each key below, subtract the stronger cue loss from one
rival's loss. Negative favors the rival. The same rival beats
the cue on both sets of recordings. Central 95% ranges use
9,999 resamples of scored dates holding fitted forecasts fixed.

| Key | Rival | Dominica gain [95%] | Galápagos gain [95%] |
| --- | --- | ---: | ---: |
| Wave | Donors | −.04762 [−.06850, −.02683] | −.06311 [−.12139, −.00649] |
| Even | Donors | −.02481 [−.03765, −.01218] | −.00838 [−.04413, .02658] |
| Hollow | Donors | −.03260 [−.04513, −.01975] | −.01667 [−.06652, .03048] |
| Hinge | Stronger | −.00044 [−.00092, −.00005] | −.00001 [−.00043, .00046] |
| Horizon | Donors | −.03100 [−.04690, −.01795] | −.07911 [−.11320, −.04820] |

In Dominica every shown gain stayed negative after dropping
any date. Small differences are uncertain. On Galápagos CSV
line 140, Hollow missed by .719 vs .064 with donors. Pacific
training gave a .22759 Hollow loss there, compared with .21091
for donors. A Dominica fit instead gave .41570 vs .52293.
The local advantage reversed while both absolute errors grew.

## All six directions

Each cell shows stronger cue loss minus donor loss. Positive
numbers favor the donors. Two evaluations on a common test
archive use exactly the same targets. Other rivals also count
toward the decision.

| Train → test | Wave | Even | Hollow | Hinge | Horizon |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 → S02 | -0.00797 | +0.00813 | -0.03444 | -0.14628 | +0.00503 |
| S01 → S782M | -0.09845 | -0.08516 | -0.06355 | -0.29701 | +0.02841 |
| S01 → S03 | -0.02928 | -0.03168 | -0.10723 | -0.26014 | -0.00852 |
| S02 → S01 | +0.04762 | +0.02481 | +0.03260 | -0.02998 | +0.03100 |
| S02 → S782M | -0.01023 | +0.01471 | -0.01660 | +0.01203 | +0.05907 |
| S02 → S03 | +0.06311 | +0.00838 | +0.01667 | -0.00289 | +0.07911 |

None passed the full rule. Hollow cleared the planned floor against
all three rivals with Dominica training in each test archive.
Reversing direction is enough to stop a general transfer claim.

## Coverage

No type or spectral label enters the models. We used valid dates
with at least two calls and five finite positive gaps. Earlier
work reused these catalogues for other questions. The two external
collections supplied separate recordings for this comparison.

- [Sharma et al. Dominica S01](../../SOURCES.md#s01-dominica-dialogues).
  Of 8,719 records, 7,320 were short, three had invalid gaps
  and five remained alone on a date. Retain 1,391 on 71 dates,
  including 373 Even and 689 Hinge events. Read both date separators.
- [Hersh et al. Pacific S02 v2](../../SOURCES.md#s02-pacific-codas).
  Of 24,237, exclude 36 invalid dates first, then 14,551 short
  rows and seven singletons. Retain 9,643 on 220 dates, including
  5,907 Even and 5,243 Hinge events.
- [Hersh et al. Mediterranean S782M](../../SOURCES.md#s782m-mediterranean-dialects).
  Of 5,291 remove 4,529 short and nine singletons. Retain 753
  on 47 dates with 638 Even and 575 Hinge events.
- [Beguš Galápagos S03](../../SOURCES.md#s03-galapagos-codas).
  None of the 2023 test dates occurred in S02. Of 687 calls,
  480 lacked five valid intervals and one was alone on its date.
  Retain 206 on 21 dates with 158 Even and 135 Hinge events.

A separate calculation used raw-unit least squares, alternative
target expressions and a full donor sort with explicit CSV order.
All 323,800 donor positions agreed, and the maximum discrepancy
over predictions and outcomes was below 4 × 10⁻¹².

These selected tests share calls and some cues. No adjustment
for selection, independent whale identification or verified
audibility. The verdict concerns timing within annotated calls
of at least six clicks. Testing continuation or a listener's
response would require new, independently bounded observations.

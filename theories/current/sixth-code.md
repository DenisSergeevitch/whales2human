# Can timing predict a sixth spectral label beyond the first five?

T-886 · [#886](https://github.com/DenisSergeevitch/whales2human/pull/886)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

**Update.** [Nested selection](#selecting-a-rival-inside-training) defeats the original alignment. The general timing question remains open.

**Initial result.** Retire the longest-gap rule. Keep the minority question open.
Once the model knew the exact five-letter prefix and gap positions,
a label change across the longest gap made the forecast worse. The
mean gap before the minority letter helped by 0.35% against that
richer history, below the 1% requirement. Omitting 1 May erased
the advantage. The initial screen used one archive. [The transfer](#dominica-transfer-has-twelve-calls-on-four-dates) added 12 Dominica cases, below the support threshold.

[Plan before stronger comparisons](https://github.com/weals-theater/whales2human/commit/a243b90b45dfd47c7ea541f816a200aa038aad28)
· [First 50 questions](https://github.com/weals-theater/whales2human/tree/92849d7544da059ff29b9086e06ce9f4912a5601/experiments/cue-tests)
· [Replay](../../experiments/README.md#sixth-automatic-label)

## Two conditional predictions

We selected two apparent gains among 50 screens on reused data.
In Gašper Beguš's [Galápagos table S03](../../SOURCES.md#s03-galapagos-codas)
each mark has an automatic a/i code. At mark five condition on at
least six marks. #560 forecast continuation, #639 and #679 tested
earlier label switches and #692 located a given switch. Here both
the outcome and the added timing cue differ.

- **Switch.** Does a change across the longest of the first four
  gaps predict a change from letter five to six? Use the first
  maximum on ties. Of 687 records, 207 had six or more marks with
  complete positive gaps and matching binary strings. Removing
  the single one-case date left 36 switches in 206 rows on 21 dates.
- **Minority.** Does a longer mean log gap before the less frequent
  of the first five letters predict that letter at mark six? Require
  both letters and at least one gap ending in the minority. This
  left 93 rows. Two one-case dates dropped out, leaving 35 returns
  in 91 rows on 17 dates.

## What stronger histories explain

Fit ridge separately per outcome. Leave one date out, clip predictions
to [0,1], average squared errors within date then weight dates equally.
Lower Brier loss wins. The original baseline had four log gaps, log
elapsed time and five letter indicators. The stronger version adds
a separate indicator for each prefix, all four switches, trailing
run length, number of occurrences of the final prefix letter, first
maximum position indicators and log-gap range. Each column uses
training mean and population SD, scale one below 1e−12. Use a free
intercept and slope penalty 10.

| Outcome | Initial base | Initial + cue | Strong base | Strong + cue | Prefix rate | Rotated cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Switch | .146620 | .133253 | .130862 | .133352 | .119096 | .130763 |
| Minority | .230615 | .223670 | .198330 | .197639 | .229178 | .199611 |

The prefix rate adds five observations at the training event frequency
to each prefix's training counts. The last column averages losses
over all four cyclic alignments between times and letters, including
the original, while holding the stronger history fixed. This is a
stress test. Some alignments conflict with the known gap positions.
It supplies no null probability.

Both added terms had positive mean standardized slopes, .0114 and
.0530. The switch fit beat strong history on 8/21 dates. On every
single-date omission the average loss increased by .001893 to
.002693. At CSV line 348, including the header, a repeat cost
.237998 with the added cue versus .186428 without.

Minority won on 11/17 dates. Its mean gain .000691 ranged from
−.000837 to +.002095 on date omissions, keeping predictions fixed.
Removing the largest date (24 March, 11 records) gave +.000755.
Line 483 was a minority return. Adding the cue raised the loss from
.412280 to .529905. The planned rule retires the cue if it loses
to any main rival or the average slope is nonpositive. Minority
beats all three overall but misses both the size and stability tests.

## Earlier dates only

Refit on strictly earlier eligible dates once at least 30 training
cases and five training dates exist. Advancement also requires
positive gains over every rival here. No new encounter was collected.

| Outcome | Rows / dates | Strong base | Strong + cue | Prefix rate | Rotated cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Switch | 143 / 16 | .132696 | .134519 | .115134 | .131887 |
| Minority | 61 / 12 | .233027 | .232268 | .225899 | .232879 |

Minority beats strong history on only four later dates and loses
to the prefix rate overall. A separate CSV reader and augmented
least-squares solver reproduced all 16 stronger comparisons to nine
decimal places. No two selected records had identical complete
label strings and timing vectors. Shared animals, repeated encounters
and dependence within dates remain possible. There is no correction
for selecting among 50 questions.

## Can a fifth-click observer use these labels?

Reversing every hidden a/i assignment and doubling all unseen gaps
leaves every input unchanged on retained rows. Code uses only the
prefix of autovpkcodastr. In particular the call-level label
autovbycoda and full duration never enter. This check starts with
already assigned codes. The CSV supplies no assignment timestamps
or prefix-only classifier. We could not verify that the original
procedure would reproduce letters one through five without later
audio. Eligibility itself uses the whole record. The result concerns
catalogue prediction only. It identifies no listener, behavior or
auditory distinction. The next test needs independent recordings
with the first five codes assigned from truncated audio by a fixed
classifier before the sixth mark is revealed.

## Dominica transfer has twelve calls on four dates

**Still open.** There were five returns to the minority letter.
Timing beat the richer history but lost to the smoothed frequency
of the outcome for the first five letters. Twelve cases on four dates
fell short of the planned minimum of 20 on five. No threshold was
relaxed. The earlier switch rule remains retired.

[Transfer plan before scoring](https://github.com/weals-theater/whales2human/commit/45c2f03749b7343b29cfddb79d347ffb0ce61463)
· [Commands](../../experiments/README.md#sixth-label-transfer).
This is a new recording set for this outcome. The archive was
already used for other questions, including #58 and #597.
The screening results above are unchanged.

Train once on the original 91 [S03](../../SOURCES.md#s03-galapagos-codas)
cases with no Dominica calibration. After mark five the target is
the minority label returning at mark six, conditional on six marks.
Join Beguš et al.'s [S58B](../../SOURCES.md#s58b-spectral-labels)
automatic strings and coda metadata by unique number to Assayag et al.'s
[S19A](../../SOURCES.md#s19a-retagged-deployment) timestamps, gaps and
wearer credits. Both tables use Dominica Sperm Whale Project recordings.
An independently recorded population does not establish that labels
were generated before the sixth click or from independent algorithms.

Of 1,375 automatic rows, 153 had six or more binary letters. Role
and recording requirements excluded 25. Names disagreed on four
more. Another tag with a matching focal sequence excluded four.
Matching requires equal length and all intervals within 2 ms.
We checked the declared count and summed intervals against S58B
duration within 1 ms. Of the remaining 120, only 14 had a minority
letter arriving in positions two through five. Dropping two dates
with one case each left these four days.

| Date | Cases | Events | History | Added timing | Prefix rate | Rotation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 April 2014 | 2 | 1 | .769939 | .704459 | .505069 | .721550 |
| 19 March 2015 | 4 | 2 | .123856 | .130340 | .189446 | .126349 |
| 26 March 2015 | 4 | 2 | .170077 | .179688 | .235177 | .173126 |
| 31 March 2015 | 2 | 0 | .099732 | .088314 | .154643 | .086596 |
| Equal-date Brier | 12 | 5 | .290901 | .275700 | .271084 | .276905 |

The timing feature averages the log gaps before the minority letter.
The history already includes prefix and switch indicators. History
minus added loss ranged from −.001559 to +.023471 on date omissions.
On line 595 of codasp.csv (header included) the minority returned.
Adding timing raised the loss from .223388 to .249635.

A separate control kept the history fixed and substituted each S03
timing feature with the same five-letter prefix. Average losses over
donors within each test row, then over rows within date and across
dates. One unseen prefix required abstention. On the other 11 cases
the added loss was .281878 versus .323595 with donors. Donors come
from a different recording set, so timing distributions may differ
even within a prefix.

FORK supplied eight cases. Dropping that wearer left four rows on
three dates within the original panel. Added timing scored .286500,
history .302120, prefix .249755 and rotation .294270. The donor
comparison on these four gave .321858. A separate decimal join and
raw-scale least-squares fit reproduced all 12 aggregate values to
nine decimal places. More mixed openings from additional wearers
and dates, classified from truncated audio, are needed. No inference
about perception or a recipient follows from this small panel.

## Does gap placement matter?

**Open.** In both collections a fixed swap of the last two intervals
in the cue outperformed the original alignment. This winner emerged
from the [24-order check](../../experiments/sixth-alignment-plan.md).
It needs testing on fresh dates. These are the same records used above.

At mark five predict whether the sixth automatic label is the minority
of the first five, conditional on six labels. Hold all history features
fixed, including actual gap order. Reassign the four log gaps to the
four positions before labels two through five in the minority cue.
Refit for each global assignment. Leave one S03 date out for testing
and separately train on all S03 to predict Dominica. The ensemble
averages the other 23 clipped predictions before scoring.

| Data | Events / cases | Dates | History | Original 1234 | Ensemble | Best 1243 |
|---|---:|---:|---:|---:|---:|---:|
| Galápagos | 35 / 91 | 17 | .198330 | .197639 | .199333 | .191915 |
| Dominica | 5 / 12 | 4 | .290901 | .275700 | .287247 | .268987 |

Equal-date Brier loss is lower for more accurate forecasts. The table
below gives reference loss less original loss, with 9,999 resamples
of scored dates and the range after omitting one date at a time.

| Reference | Gain | Central 95% | Omission range | Dates won |
|---|---:|---:|---:|---:|
| S03 history | .000691 | −.004782 to .005838 | −.000837 to .002095 | 11 |
| S03 ensemble | .001694 | −.003030 to .006176 | .000274 to .002959 | 13 |
| Dominica history | .015201 | −.008047 to .047489 | −.001559 to .023471 | 2 |
| Dominica ensemble | .011547 | −.007416 to .036427 | −.001359 to .018644 | 2 |

On 22 March 2023, case 483 returned to the minority and the original
lost .529905 versus .427210 for the ensemble. Dominica case 595 on
26 March 2015 did too (.249635 versus .227242). Both comparisons
beat the two planned references overall, so the retirement rule
does not fire. S03 gains are below 1% and the original is never
uniquely best at collection level. Dominica misses both the 20-case
and five-date minima. Rank is descriptive. Recheck the locked
orders on new dates with at least four outcomes per class, labels
derived from truncated recordings and independent source assignments.
The catalogue alone cannot establish availability at mark five or
what any animal heard.

## Selecting a rival inside training

**Retire the advantage of the actual gap assignment.** Previously
1243 had won after looking at all 24 assignments. Could that advantage
survive choosing a competitor without the test date? Under the
[frozen rule](https://github.com/weals-theater/whales2human/commit/cd343048702675449f97b23048865c01149fdb62)
it did. The broader question of timing beyond history stays open.

At mark five, predict the rarer prefix letter at six on the same
eligible records as above. On each outer Galápagos split, select
one of 23 alternative cue assignments by withholding each of the 16
training dates in turn. Refit on all 16 and score the omitted date.
History always retains the actual order. The gap order 1243, which
exchanges the last two gaps in the cue, won selection 16 times.
For 30 April, the selection was 3241. That alternative lost .220829
versus .179558 with the original. For Dominica, select once using
all 17 Galápagos dates. The same assignment 1243 applies throughout.

| Test | Events / cases | Dates | History | Original | Selected | Original wins vs selected |
|---|---:|---:|---:|---:|---:|---:|
| Galápagos | 35 / 91 | 17 | .198330 | .197639 | .195245 | 7 |
| Dominica | 5 / 12 | 4 | .290901 | .275700 | .268987 | 1 |

Lower equal-date Brier loss wins. The gain of original over selected
was −.002394 in Galápagos. With 9,999 resamples of fixed date scores,
the central 95% interval was −.009110 to +.005353. Omitting each date
gave −.005123 to −.001200. On 22 March 2023 line 483, a minority
return, the original incurred .529905 against .356594. In Dominica
the mean gain was −.006713 (interval −.026610 to +.011672, omissions
−.015285 to +.002866). On line 1161 in codasp.csv the original lost
.811513 against .754608 on another return.

The original lost to a predeclared comparison on the supported
Galápagos panel despite beating history. Dominica fell short of 20
cases and five dates. The interval permits a reversal. All dates
and the original ranking informed the decision to test selection,
and the inner comparisons share training data. No particular substitute
order is confirmed. To distinguish timing from assignment effects,
freeze both rules before collecting fresh dates, and generate labels
from truncated audio. [Commands](../../experiments/README.md#minority-timing-with-nested-date-selection).

# T02 · Did an ongoing click train change pace across a coda?

**In two examples on one day, the change was no larger on average than
across nearby windows without a marked coda.** The most striking slowdown
was already visible before the coda began. Both clocks support that
timing. Neither identifies the animal producing the train.

@artkruglov with OpenAI Codex · [#1209](https://github.com/DenisSergeevitch/whales2human/pull/1209)
· [Shared rhythm](shared-rhythm.md) · [Plan before the wider comparison](https://github.com/artkruglov/whales2human/blob/d9989f8d5589fbb4780f20f6207f127b3ded7072/experiments/ongoing-rhythm-plan.md)
· [Reproduce](../../experiments/README.md#ongoing-click-rhythm)

## A train already in progress

[The earlier SNR test](paired-snr.md) had no marked reply to score.
We had also inspected the continuing peaks in both examples. This
**exploratory** test asks whether the ongoing rhythm shifted, even when
no new coda was marked. [T-11](../failed/overlap.md) tested the next
gap during an overlap. [T-435](../failed/overlap-tempo.md) tested the
tempo of a coda starting into other clicks. Here we track peaks on two
recorders across the entire intervening coda.

At the last local mark we expect a larger absolute change in median
inter-click interval than around a nearby time on the same recordings.
Use the absolute natural log of after divided by before so reciprocal
changes count equally. Also show direction. This is a retrospective
comparison conditional on keeping a track and having no other
intersecting annotation, including during follow-up.

### Two recordings of each event

For Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings), 20 May
2018, 675 series on 21 excerpts yielded 25 candidate pairs and 19
reciprocal unique matches passing the offset check. Both worksheets
credit the wearer on nine, one does on eight and neither does on two.
Only those last two qualify as possible outside codas. Both are seven
clicks long. The roles are local annotations. Neither a third caller nor
an identified listener is established.

A is `sw140a_Coda_15` and B is `sw140b_Coda_19`. Sheet rows include the
header. Zero is the final marked click on each local clock. Compare
2 s to 10 ms before **onset** with 0.3 to 3 s after **end**. Take the
first eligible shift of the whole coda and both windows in the order
−8, +8, −16, +16 s. Require no intersecting mark and a prior median
within a factor of 1.25. A missed annotation remains possible.

| Rows A / B | Paired peaks before / after | A before → after, ms | Change | Control shift | A control, ms | Control change |
| --- | --- | --- | ---: | ---: | --- | ---: |
| 2 / 2 | 5 / 7 | 408.233 → 424.308 | +3.938% | +8 s | 411.742 → 402.275 | −2.299% |
| 6 / 6 | 5 / 6 | 395.567 → 401.433 | +1.483% | −8 s | 393.933 → 408.392 | +3.670% |

On A the two mean absolute log changes were **0.026672 vs 0.029653**.
The excess was +0.015361 for row 2 and −0.021323 for row 6, averaging
−0.002981. The signed difference was +0.020279. On B the absolute
comparison was **0.022446 vs 0.027644**. The excess changes sign depending on which event we retain.
Removing the date leaves nothing to estimate.

**A check prompted by the first slowdown.** Split the four preceding
intervals into two pairs. Their medians on A were **395.067 → 424.108 ms**
before row 2, almost reaching the later 424.308 ms already. B gave
395.192 → 424.225 ms before and 424.292 ms after. For row 6 the first
two medians on A were 397.983 → 393.508 ms. The two examples have
different histories. These earlier changes do not locate the first
possible arrival of sound at any particular whale.

### How fragile is a track?

We used the [same coda alignment](paired-snr.md) and 60 kHz mono
waveforms. The [plan](../../experiments/ongoing-rhythm-plan.md) specifies
the energy detector, reciprocal peak matching and two-channel correlation.
The relative lag centers from earlier peaks were +5.700 and +6.467 ms
on B after aligning the coda ends. No later gap length was required.
Moving one clock by ±1 s removed both earlier lag estimates. Tightening
absolute correlation from 0.40 to 0.50 retained both cue estimates but
lost two peaks in the second control. Its later median jumped from
408.392 to 606.483 ms. The stricter mean control score was 0.227378.
A missed peak can look like a pause.

Only row 6 has an earlier outside match for checking relative clock
offset. Direct arrivals, delay drift, echoes, masking, common noise,
source geometry, attachment and movement are unresolved. Even a coherent
lag need not trace one animal. The earlier train cannot have begun in
response to the later mark at that recorder. The animal's reception time
is unknown. There are **zero confirmed listener outcomes**.

As a post hoc coverage check, none of the eight single-credit matches
passed. Five had another mark, two lacked a reference lag and one
lacked four earlier peaks. Two of nine double-credit matches retained
a train and a control (0.039386 vs 0.059020). The disputed credits
exclude them from the outside-cue comparison.

## What survives on one recorder?

We screened 847 first-sheet rows across 30 May recordings and 1,184 across 33
[remote recordings](../../SOURCES.md#s62r-remote-codas) from Project
CETI, DSWP and the Haifa annotation team. The 89 marks on overlapping
May views b19, b21 and b26 stay out of these totals. The comparison uses
one channel and a template chosen by earlier waveform similarity. It
requires 3 s each side and at least four similar peaks per side. A
track can disappear or switch sources. We cannot assign a remote caller.

| Input and local credit | Marks | Earlier track | Retained after | Also matched to a retained control |
| --- | ---: | ---: | ---: | ---: |
| May 20, nonfocal | 186 | 3 | 2 | 0 |
| May 23, nonfocal | 55 | 2 | 2 | 0 |
| May 20, focal | 157 | 11 | 6 | 2 |
| May 23, focal | 117 | 13 | 10 | 2 |
| May 20, unknown | 243 | 6 | 6 | 0 |
| Remote, unknown | 1,184 | 24 | 15 | 1 |

Of 241 nonfocal marks, 5 were short, 5 at an edge, 200 intersected
another annotation and 26 failed the earlier peak or template screen.
One of the five earlier tracks was lost. Only one of the four remaining
had an eligible earlier control and its later track disappeared. At
0.55 instead of 0.45 correlation there were still zero comparisons.
The four focal controls address a different role.

Of 1,184 remote marks, 2 were short, 51 at an edge and 1,015 intersected
another mark. Of the 116 left, 92 failed the earlier screen. Only
`CETI23-223` row 6 scored against a control (0.004016 vs 0.203900).
It failed at 0.55. Channel one only, including the stereo file.
Uncertain dates stay together. [T-126](coda-sonar.md) explains why
matching filenames alone cannot supply another whale.

## A different measurement inside annotated codas

Here we compare two consecutive codas credited to the same local role
with either one fully intervening other coda or no intervening mark.
This conditions on the role returning within 10 s and keeping the same
click count. It measures **within-coda tempo**, with no observation of
continuous clicking in the gap. It cannot establish a reply. This also
differs from [forecasting the next five-click pace](../failed/recipient-pace.md)
or [the next start](../failed/pace-following.md).

We exclude cross-tag focal disputes before matching and use exact
sections, including the [sw061b00 split](half-second.md). A control
shares no rows with its own case. Different matches can reuse rows.
Average matched differences within each date and give each date equal
weight. The last column counts sign assignments to the date differences
at least as large as observed. This is a one-sided sensitivity reference,
with no randomized exposure.

| Source | One / no intervening mark eligible | Matched / distinct controls | Dates | Absolute log change vs control | Excess | Range deleting one date | Sign flips |
| --- | ---: | ---: | ---: | --- | ---: | --- | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | 66 / 234 | 23 / 20 | 7 | 0.043552 vs 0.042364 | +0.001188 | −0.003938 to +0.009541 | 58/128 |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | 66 / 233 | 24 / 21 | 8 | 0.039120 vs 0.038640 | +0.000479 | −0.004016 to +0.007538 | 122/256 |
| S04 launch | 22 / 56 | 16 / 9 | 2 | 0.046430 vs 0.039666 | +0.006764 | −0.005095 to +0.018624 | 2/4 |

The first two series reuse the Dominica encounters. Do not add them.
Eleven matches in each come from 2 March 2015. The S01 excess was
−0.048935 on 31 March and +0.031943 on 1 April 2015. May 20 and May
23 also disagree. Signed contrasts were −0.033966, −0.032304 and
−0.004838 respectively. Average pauses were longer in exposed matches
(4.264 vs 3.883 s, 4.186 vs 3.819 s, 4.181 vs 3.943 s). Selection and
prior pace can affect the direction, as [#1181](../failed/tempo-sign-bridge.md)
illustrates. Restoring disputed credits gives excesses of −0.000569,
−0.001058 and +0.006764.

Two post hoc checks used the same rule. Gero and DSWP's earlier
[S81A workbook](../../SOURCES.md#s81a-april-annotations) gave 24 matches
from 65 eligible cases and the same eight-date scores as S19A.
Excluding the two source-uncertain May files b27 and sw143a 8 flagged
in [#33](https://github.com/DenisSergeevitch/whales2human/pull/33)
left 12 matches with excess +0.008435. The dates still disagreed.

**Verdict.** The predicted larger change failed in the two paired
examples. The question about a listener remains open. On new dates
seek independently localized callers and a continuing train, with
uninterrupted coverage on both sensors. Forecast from the earlier
slope as well as the earlier median. Test changes only after the
earliest plausible arrival and retain losses of track as a separate outcome.

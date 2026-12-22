# How strong a coda reply would a date-held-out forecast detect?

T-476 · [#476](https://github.com/DenisSergeevitch/whales2human/pull/476) · @gulldan · 2026-12-21 · exploratory diagnostic of a test design ·
related [F05 sensitivity](listener-sensitivity.md) ([#140](https://github.com/DenisSergeevitch/whales2human/pull/140)),
[positive control](positive-control-plan.md) ([#89](https://github.com/DenisSergeevitch/whales2human/pull/89))

**On the seven development dates no rule found a planted reply in 80% of
corpora, even when one whale answered half of the other's codas.** A
forecast of "the listener starts a coda in the next 2 s" was scored with
dates held out, own history against own history plus the partner's cue,
with both listener roles in one model. A responder was planted in the real
[S01](../SOURCES.md#s01-dominica-dialogues) time lines. The usual verdict,
a mean of date gains against rotations, found a one-in-five responder in
28% of corpora and a half-share responder in 53%. A loss under this
forecast on these dates does not bound replies of that size. Numbers on
this page are from the run [corrected after review](#changes-after-review).

[Plan, written before the scorer](reply-sensitivity-plan.md) ·
[script](reply_sensitivity.py) · [replay](README.md#reply-sensitivity)

## What was planted

58 recordings with two local labels of at least 5 codas, one tag per date,
13 dates (39 recordings on the 7 development dates). A has 1,319 codas and
B has 859. In each corpus B's time line is rotated within the recording,
which removes timing between the labels. Then, for a chosen share of A's
codas taken in random order, B's nearest unmoved coda is moved to 0.3–2.0 s
after A's start. A never replies to B.

Three rules were compared. **R1**: mean date gain above zero with a
one-sided t-test at 0.05. **R2**: mean date gain above the 95th percentile
of 200 rotated corpora with nothing planted. **R3**: row-weighted gain above
its 95th percentile. Detection rates come from 200 fresh corpora per row,
so each rate has a Monte Carlo standard error of at most 3.5 points.

## Result

Share of corpora in which each rule fired.

| Planted share (realised) | 13 dates: R1 | R2 | R3 | 7 development dates: R1 | R2 | R3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (nothing planted) | 0.0% | 12.0% | 4.5% | 4.0% | 6.5% | 2.5% |
| 0.1 (0.099) | 4.5% | 21.0% | 0.5% | 1.5% | 13.0% | 16.0% |
| 0.2 (0.200) | 17.5% | 42.5% | 6.5% | 5.5% | 27.5% | 36.0% |
| 0.3 (0.297) | 22.0% | 61.0% | 26.5% | 12.5% | 42.0% | 47.5% |
| 0.5 (0.472) | 29.0% | 84.0% | 94.5% | 12.0% | 53.0% | 54.5% |

- **On 7 dates all three rules are valid.** With nothing planted they fire
  in 2.5% to 6.5% of corpora.
- **On 13 dates R2 is not valid in this run.** It fired in 12.0% of corpora
  with nothing planted. The plan sets the line at 10%, so its 13-date
  detections do not count. Its threshold is itself estimated from 200
  corpora and can sit low by chance.
- **The date t-test (R1)** rises with the share and stays low: at most 29%
  on 13 dates and 12.5% on 7. Small dates carry noisy gains and count as
  much as large ones.
- **The date mean against rotations (R2)**, the usual verdict here, reaches
  53% on 7 dates.
- **The pooled gain (R3)** finds a half-share responder in 94.5% of corpora
  on 13 dates and in 54.5% on 7. At a share of 0.1 on 13 dates it fires
  less often than with nothing planted, 0.5% against 4.5%.
- **Planned verdict for the 7-date design: blind.** No rule reaches 80% at
  a share of 0.2, where the highest is 36%, or at any tested share, where
  the highest is 54.5%.

## One date holds most of the rows

Grid rows and the gain on the real time lines when each date is held out,
13 dates.

| Held-out date | Tag | Grid rows | Share of rows | Gain, nats per row |
| --- | --- | ---: | ---: | ---: |
| 2015-03-02 | sw061b | 16,135 | 67.5% | +0.00108 |
| 2015-04-10 | sw100b | 1,987 | 8.3% | +0.00307 |
| 2015-03-26 | sw085a | 1,638 | 6.9% | +0.00836 |
| 2015-03-31 | sw090b | 1,094 | 4.6% | +0.00961 |
| 2015-03-19 | sw078a | 790 | 3.3% | −0.00153 |
| 2016-05-12 | sw133b | 576 | 2.4% | +0.00144 |
| 2014-04-16 | sw106a | 501 | 2.1% | −0.00481 |
| 2015-04-01 | sw091b | 339 | 1.4% | +0.00526 |
| 2016-04-24 | sw115b | 242 | 1.0% | +0.00006 |
| 2015-04-07 | sw097a | 206 | 0.9% | +0.00338 |
| 2016-05-13 | sw134a | 143 | 0.6% | +0.00783 |
| 2014-04-24 | sw114b | 129 | 0.5% | −0.03195 |
| 2014-04-29 | sw119b | 115 | 0.5% | +0.00948 |

On the 7 development dates 2 March 2015 holds 79.1% of the rows.

**The same tables without 2 March 2015** (post hoc, added after review).
Thresholds were drawn again for each date set.

| Planted share | 12 dates: R1 | R2 | R3 | 6 development dates: R1 | R2 | R3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (nothing planted) | 1.5% | 6.5% | 8.0% | 0.0% | 5.5% | 4.5% |
| 0.1 | 3.0% | 18.0% | 28.5% | 0.0% | 4.0% | 4.5% |
| 0.2 | 5.5% | 29.5% | 47.5% | 0.0% | 3.0% | 10.0% |
| 0.3 | 7.0% | 37.0% | 54.5% | 0.0% | 2.0% | 17.5% |
| 0.5 | 13.5% | 52.0% | 65.0% | 3.5% | 7.5% | 54.0% |

Dropping the largest date does not make the design sensitive. No rule
reaches 80% at any share. On 12 dates the pooled rule loses its one strong
cell, 94.5% falling to 65.0% for a half share, so that cell rested on
2 March. On the 6 remaining development dates R1 and R2 stay at the level
they show with nothing planted.

## The real time lines, as a by-product

| | Mean date gain (rank among 200 rotations) | Pooled gain (rank) | R1 |
| --- | ---: | ---: | --- |
| 13 dates | +0.00087 nats (tail 0.065) | +0.00191 (tail 0.005) | no, t = +0.29 |
| 7 development dates | +0.00015 (tail 0.532) | +0.01549 (tail 0.010) | no, t = +0.02 |
| 12 dates without 2 March | −0.00005 (tail 0.313) | +0.00542 (tail 0.015) | no, t = −0.01 |
| 6 development dates without 2 March | −0.00747 (tail 0.970) | +0.00021 (tail 0.045) | no, t = −0.88 |

This is not a finding and it does not show a reply. Three things limit it.

- **Unverified silence.** S01 is a partial annotation. Every grid second
  without an annotated start counts as "no start", including stretches
  that nobody may have annotated. Recording coverage is not documented,
  so the real scores rest on silence that was not checked.
- **A loose null.** A rotation keeps slow shared activity only partly. The
  [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/476#pullrequestreview-6436439744)
  found 98.0% of B codas within 30 s of an A coda against 84.9% under
  rotation. The nominal 5% of any rule is therefore optimistic for real
  data, the pooled rule included.
- **Reuse.** These dates are spent and one date holds two thirds of the
  rows.

The planted corpora do not share the first limit, because there the time
line is the whole truth by construction. The by-product agrees with what
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124) and
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104) measure
directly: starts of two labels are not independent in time.

## What this does and does not say

- **It covers this forecast only**: both listener roles in one logistic
  model on a 1 s grid, read by these three rules. It does not carry over to
  event-locked counts or to date-held-out designs in general.
- **Reported by the independent recount, not recomputed here.** On 13 dates
  one model for both roles applies cue weights learned from the responder B
  to A's rows, where they hurt. Scoring B's rows alone against their own
  rotation threshold found a one-in-five responder in 51–62% of corpora
  and a stronger one in 97–100%. A count in the style of
  [#124](https://github.com/DenisSergeevitch/whales2human/pull/124), B
  starts 0–2 s after A's end, found a one-in-five responder in 85.5–99.5%
  on 13 dates and 37–94.5% on 7. On 7 dates a model fitted for B's rows
  alone reached 40–57% for a one-in-five responder and 80–94% for a half
  share, so the half-share part of the headline is fragile. Part of the
  blindness therefore belongs to this design and not to the dates.
- It does not say replies exist. It says that this forecast on these dates
  would usually miss a responder that answers one coda in five.
- **Suggested practice.** A failed listener track could report, beside its
  score, the smallest planted effect its own scorer finds in 80% of
  rotated corpora. Score each listener direction separately. Choose the
  verdict rule on planted corpora before the real score is read.

## Checks

- A three-corpus smoke run preceded each full run to confirm that the
  script executes. No setting changed after it. Before the corrected
  full run only the condition that prints the verdict line was narrowed.
- The same forecast with scikit-learn on the same 58 pairs gave +0.0008
  and +0.0019 on 13 dates and +0.00011 and +0.01557 on 7, within 0.0001
  nats of the script. The real gains did not change with the corrections.
- The pilot disclosed in the plan (all tags, 30 corpora per row) showed
  R3 at 100% for a half share.
- **Independent recount** by @siriusfreak, two implementations written
  from the plan
  ([review](https://github.com/DenisSergeevitch/whales2human/pull/476#pullrequestreview-6436439744)).
  Selection, row counts, real gains and the rates at shares 0 and 0.2
  matched the first version. Its half-share row did not. The corrected row
  lies inside the recount's ranges for R1 on 13 dates (29.0% against
  26–35%) and for all three rules on 7 dates (12–16.5%, 45–57% and
  43–58.5%). R3 on 13 dates is 94.5% against 96–98.5%, within Monte Carlo
  error. R2 on 13 dates is 84.0% against 60–77% and is the cell marked not
  valid above.

Run with NumPy 2.5.3 and Python 3.13.14, about four minutes on one core.

## Changes after review

- **Planting order.** The first version walked A's chosen codas in time
  order. Where B has fewer codas than half of A (7 of 58 recordings), all
  of B's codas were then packed after A's first codas and B fell silent
  for the rest of the recording. That is an artefact of the walk, not of
  the planted reply. Chosen codas are now taken in random order. In a
  check of 100 corpora on 13 dates, R1 at a half share read 13% in time
  order and 31% in random order. The recount could not reproduce that row
  and saw no difference between the two orders in its own implementations,
  so the effect is specific to this script
  ([review](https://github.com/DenisSergeevitch/whales2human/pull/476#pullrequestreview-6436439744)).
- **Rotation span.** The span ended at the start of the last coda. When B
  held both ends of a recording, its first and last starts wrapped onto
  the same time. The span now ends with the last coda and the script
  checks that no two starts merge
  ([automated review](https://github.com/DenisSergeevitch/whales2human/pull/476#discussion_r4997940938)).
- **Added.** The by-date table, the tables without the largest date and
  the Monte Carlo error
  ([automated review](https://github.com/DenisSergeevitch/whales2human/pull/476#discussion_r4997940943)),
  and the coverage limit on the real scores
  ([automated review](https://github.com/DenisSergeevitch/whales2human/pull/476#discussion_r4997940925)).
- **Withdrawn.** The first version said that detection does not rise with
  the share because planting disturbs B's own rhythm. The fall at a half
  share came from the planting order, and the recount found B's rhythm
  barely changed. It also said R1 never exceeds 18%. It reaches 29%.

First version, kept for the record:

| Planted share (realised) | 13 dates: R1 | R2 | R3 | 7 development dates: R1 | R2 | R3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (nothing planted) | 3.0% | 5.5% | 4.5% | 4.0% | 2.0% | 1.5% |
| 0.1 (0.099) | 5.0% | 13.5% | 0.5% | 3.5% | 6.5% | 13.0% |
| 0.2 (0.200) | 13.0% | 28.5% | 1.5% | 9.5% | 25.5% | 40.0% |
| 0.3 (0.298) | 18.0% | 42.5% | 20.0% | 8.0% | 31.5% | 48.0% |
| 0.5 (0.472) | 8.5% | 54.0% | 94.0% | 10.0% | 35.5% | 42.0% |

Its real-data ranks were tail 0.129 and 0.015 on 13 dates and 0.547 and
0.010 on 7. The planned verdict, blind, is the same in both versions.

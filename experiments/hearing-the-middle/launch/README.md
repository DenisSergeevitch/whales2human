# Launching a forecast from continuous coda recordings

29 December 2026 UTC. Exploratory extension of the [three-click forecast
(HTM)](../stream-plan.md).
All clips and reference populations have already been studied. No
reserved encounter or new biological inference.

**Short answer.** It is possible to issue a relatively small number
of alarms from sound alone, with many corresponding to three marked
pressures. One low-volume example recovered **173 of 1,618**
selected openings on **190** alarms across 60 clips. Its May recall
was 19.3%, its Remote recall 4.9%. Ordered timing forecast pressure,
but so did a clock that knew only the total duration between clicks
one and three. The Remote pressure effect disappears for this rule
after removing a linked set of recordings. No fixed policy passed the
two-panel detection target. None established a reliable advantage
of ordered timing over span.

## What changed

The [original stream](../stream.py)
required three consecutive strong peaks. The same 44,009 alarms
(43,900 with enough future) here recover just 110/647 May and 208/971
Remote reference triples. On a noisy overlap, a single intervening
maximum can displace the real opening. Instead, every eligible local
maximum can be a third. Consider multiple earlier starts and find
the strongest interior pulse for each. Compare the levels, shape,
preceding activity and resemblance of the two gaps to S01 openings.
A classifier trained on different recordings scores the hypotheses.
Keep a single best start per third and never revise an alarm. The
decision uses PCM through 4.5 ms after that third frame's center.
This is a causal data cutoff, with no measured live CPU or transport
latency. The new front end has 668,180 possible triples before ranking.
**602 May and 873 Remote** reference rows occur in that pool. That
is a ceiling conditional on these signals and references, at a cost
far beyond any plausible alarm budget.

The [original plan](plan.md) predates the calculation. The first
cross-collection attempt failed on Remote. The [additional fits](addendum.md)
followed inspection of its rank curves. [Waveform tests](waveform-plan.md)
followed the initial forecast scores. Later sensitivity checks are
[background and linked records](noise-plan.md) and [deadline bounds](deadline-plan.md).
Scores of .50, .90 and .99 name classifier cutoffs, with no calibration
as probabilities. The chronology and failures matter when choosing
among many examples.

| Fixed trigger | May matches / alarms | May extra/h | Remote matches / alarms | Remote extra/h |
|---|---:|---:|---:|---:|
| Original transfer .90 | 197/338 | 136.2 | 5/7 | 1.9 |
| No detector labels, S01 gate | 522/7,770 | 7,003.2 | 526/6,335 | 5,645.3 |
| Portable transfer .90 | 171/277 | 102.4 | 28/33 | 4.9 |
| Within collection .99 | 125/134 | 8.7 | 48/56 | 7.8 |
| Within collection .90 | 214/256 | 40.6 | 117/153 | 35.0 |
| Waveform transfer .90 | 263/364 | 97.6 | 3/4 | 1.0 |
| Waveform plus other periods .90 | 298/402 | 100.5 | 88/93 | 4.9 |

All alarms, including incomplete tails, count. Extra/h means alarms
without a reference match per hour of released audio (1.035 May,
1.029 Remote). Unmatched events can have genuine pressure, and one
match cannot establish an individual source. No source was assigned.
These clips were already selected for codas. The actual open-ocean
false-alarm rate is unknown. A match needs all three acoustic centers
within 3 ms of independently tabulated peaks in the same file, a
single use per reference and alarm. The reference itself is selected
from human endpoints, coverage, gap, energy and duplicate filters.
It uses the same strongest-interior assumption, potentially flattering
the new method. The `raw` column additionally requires the three
original human times, including the middle one, all within 3 ms.

* Transfer uses 27 May recordings to score Remote and all 33 Remote
  recordings to score May. Portable removes relative-to-noise levels
  and individual spectra. The no-label score still has an S01 prior.
* Within collection holds out whole days for May and whole years
  for Remote. No 2023 clip trains any 2023 alarm. The stricter .99
  example fires zero times in 2022 and 56 times in 2023, having
  learned that later leg from a single 2022 file. May 20 contributes
  58/512 recoveries, May 23 contributes 67/135. Only the later day
  and year are calendar-forward training checks. A [fresh process](forward.txt)
  without any XLS, TSV or private-event access at prediction reproduced
  72 May 23 and 56 Remote 2023 alarms and their acoustic forecasts.
* Waveform adds lagged correlation of the three pulses and two
  competitors. Adapt adds opposite-period labels within collection
  to both cross-collection fits, holding out all clips of a given
  date or year. It recovers 386/1,618 in 495 alarms at .90. Remote
  contributes 28/79 in 2022, 60/892 in 2023. Same whales, instruments,
  annotation conventions and broad seasonal conditions may recur.
  These are grouped replays on spent data.
* [All 20 policies](policies.tsv) include the less selective rules
  and token caps. No chronological rule attained both ≥25% recall
  and ≤223.496 unmatched/h **on each collection**. The stricter cap
  of 223.496 on *all* launches could never reach 25% of 971 references
  in only 1.029 hours. The cap comes from the earlier
  [two-peak study](../../s04-s62r-causal-first-click/results.md)
  with other deadlines and a different subpopulation.

### Matched retrospective budgets

The following rows spend the same ≤223.496 unmatched/h allowance.
Rank by confidence within each panel, keep complete ties and one
start per third, omit chronological suppression. These cuts use test
labels. They only diagnose ranking and cannot support prospective
threshold choices. Counts are matches at 231 extra May and 229
extra Remote. The consecutive baseline receives the same classifier.

| Score | May | May consecutive | Remote | Remote consecutive |
|---|---:|---:|---:|---:|
| [Transfer](transfer/frontiers.tsv) | 275 | 83 | 123 | 62 |
| [Adapt](adapt/frontiers.tsv) | 349 | 102 | 268 | 104 |

Adapt could reach 53.9% May and 27.6% Remote this way, but the
estimated score cuts were .758 and .106. Even at 60 extra/h it
ranks 218 and 197 matches. The no-label score at 223.496/h ranks
125 and 77, and weakest amplitude alone ranks 76 and 32. Score
transfer across recording systems remains the main obstacle.

## Can one forecast pressure on every launch?

Freeze the [S01 clocks](../clock.py)
before the detector study. O uses the ordered gaps, M only the full
span, R repeats the last gap, clipped to 50–450 ms. The same 1,724
S01 opening donors feed the estimates. A hit is a one-ms running
sum of squared first differences reaching max(10N, weakest/16)
within ±12 ms of the predicted center, where N is the preceding
100-frame median. The contrast is center hit minus the mean hit at
two flanks 30 ms to either side. Reverse the search before the first
pulse for a backward control. Main pressure scores require 510 ms
at both ends, weight the two May dates equally and pool Remote.
They include unmatched launches. The detector never sees this score.

| Rule | Panel | Alarms scored | O center hit | O contrast | M contrast | R contrast |
|---|---|---:|---:|---:|---:|---:|
| Within .99 | May | 134 | .628 | .468 | .375 | .097 |
| Within .99 | Remote | 56 | .446 | .223 | .214 | −.018 |
| Adapt .90 | May | 401 | .446 | .255 | .173 | .032 |
| Adapt .90 | Remote | 93 | .602 | .371 | .333 | .000 |

The .99 within-collection O contrast after backward subtraction was
.468 and .170. Omitting one Remote key at a time kept it at least
.140. Omitting **all** linked-key candidates 203, 205 and 221–225
as a sensitivity left just 23 alarms and [zero contrast](within/linked.tsv)
(−.065 after backward subtraction). For Adapt .90 the same [linked-family exclusion](adapt/linked.tsv)
retained 47 matches among 49 alarms, with O contrast .153 and M
contrast .031. That subset includes all 29 alarms from the 2022
recording and remains concentrated. The .99 advantage over M on
Remote was .009 and the Adapt .90 advantage was .038. Across
[all comparisons](tests.tsv), no O−M difference reached .05 on
both collections while remaining positive on each May day, each
Remote key omission and after backward subtraction. The acoustic
result can reflect the overall cadence, other trains and reverberation.
It does not identify a fourth pulse from a particular source.

### Background, clipping and timing

Remote .99 recovery fell from 25/243 to 15/242, 7/243 and 1/243
across the four ascending quartiles of reference-side background
energy. May yielded 40/161, 29/161, 26/163 and 30/162. See
[reference-side sensitivity](within/noise.tsv). N is an uncalibrated local measure that mixes environmental,
recorder and biological noise. Noise and recording
families are confounded. [Adapt .90](adapt/noise.tsv) recovered just 2/243 in the loudest
Remote quartile. All strict May alarms had weakest-pulse
energy at least 40 dB above their local N. After removing alarm
windows with |PCM| ≥32760 within ±3 ms of any pulse, May retained
59 matches out of 64 alarms, with O contrast .508. All 56 Remote
alarms survived. This is a local rail test and cannot rule out other
distortion.

Exactly 122 May and 48 Remote strict triple matches also agree with
all three original marks. A positive fixed HTM fourth-mark check
with delay ≥50 ms bounds that fourth mark at least 38 ms after
the reference third. Since the detected third is within 3 ms and
issuance costs 4.5 ms, it proves ≥30.5 ms lead over that mark.
This certifies **at least 86 May and 30 Remote** raw triples before
a marked fourth, including 45 and 30 free of local rail contact.
The other alarms have no such guarantee. This uses later marks for
an audit and selects for favorable timing, so all pressure comparisons
above use the full alarm sets.

[Stricter audit](within/deadline.tsv) intersects the existing
positive HTM ±12 ms bands. It counts only cases where the resulting
entire interval for the marked fourth is inside the new forecast's
own ±12 ms band **and** pressure crosses threshold in that band.
For O these conservative counts are 38 May and 13 Remote, including
22 and 13 without local saturation. M yields 35 and 9. They are
lower bounds with different coverage for different clocks. They
cannot determine which clock is better. Co-occurrence in the band
does not identify the source of the burst.

## Reproduction and credits

Use the [main replay](../README.md#replay) and [input credits](../README.md#originals).
The five fits all require the same 60 audio files and S01 dictionary.
Two local, worksheet-derived tables from the endpoint phase supply
reference labels. [The detector script](launch.py) verifies both hashes.
It does not read the spreadsheets. Labels from training files select
positive examples. The Remote training labels use the alternative mask
(973 rather than 971). The full-row mask still selects Remote evaluation
references retrospectively. No class uses fourth-click outcomes as
training labels. Keep the two event tables and model file local.

In a separate process [forward.py](forward.py) fits the earlier day/year
only and exports numeric tree thresholds and weights to temporary JSON.
The scoring process accepts the numeric trees, S01, text manifests and
later audio. A file-open check blocks XLS, private references and TSV
during scoring. See [the forward check](forward.txt). All five runs write
their complete tables to the output path. We include the two summary
tables and selected diagnostic tables here.

* [Feature construction](base.py), [waveform scores](waveform.py),
  [training and alarm generation](launch.py), [tables](summary.py),
  [summary checks](review.py), [deadline check](deadline.py).
* Each generated method directory has per-recording `coverage.tsv`, rank
  `frontiers.tsv`, count `alarms.tsv`, full and sensitivity
  `pressure.tsv`, Remote single-key `omissions.tsv`, linked-family
  `linked.tsv`, background `noise.tsv` and `replay.log`. Q0 is
  quietest. Weak bins start at 0, 25 and 40 dB. Blank support
  produces NA. Root coverage and frontier tables retain the initial
  partial run before adding the independent pressure checks.
* Prefix replays use a two-thirds cut plus the sample at and just
  before a representative issue when available. They compare all
  policies and all retained triples. A direct sum checks all 18
  clock, direction and flank decisions at one eligible full issue
  per file. Across the five fits there were 780 prefix checks
  and 240 direct-sum audits, with reused files. The verification
  tests chronology and implementation. Replaying all five fits reproduced
  their main tables and logs byte-for-byte, with background and linked
  diagnostics added on replay. The within fit reproduced again with
  the deadline audit added. See the [comparison code](review.py).
  None of these replays constitutes an independent biological sample.

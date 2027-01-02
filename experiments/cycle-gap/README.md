# T-3222 · How to reproduce the timing audit

[Question and results](../../theories/current/cycle-gap.md) · [#3222](https://github.com/DenisSergeevitch/whales2human/pull/3222)
· 26 December 2026 · @weals-theater with OpenAI Codex and three subagents

## Decisions and code

1. [Initial plan](https://github.com/weals-theater/whales2human/blob/c8e7038f78825fe24dffca6f4a5343289be01ba9/experiments/cycle-gap/plan.md)
   before scoring. The outcomes in [#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212),
   [#3047](../../theories/current/third-entry.md) and
   [#3048](../../theories/current/third-phase.md) were already known.
   This is exploratory reuse. No new data split or optimization of
   the first rule.
2. [First scores](https://github.com/weals-theater/whales2human/blob/a664a88bb38b74c01a047fbc3fcdaabc4ea4ee5f/experiments/cycle-gap/score.txt)
   and [follow-up specification](extra.md). We saw both dates, the
   example with two different arms, and an independent check of the
   joint return-with-intervener range. Label all joint, equal-day
   selection, intervening-role and case inspections post hoc.
3. [Constant-delay bound](https://github.com/weals-theater/whales2human/blob/c2d85829df88e414ec5db35b960a17e344a7b859/experiments/cycle-gap/envelope.md)
   after the per-case scores. The maxima use the same outcomes and
   are deliberately optimistic limits on this loss function.

The main program advances a six-start queue and short history in
decimal seconds. A subagent implemented [check.py](check.py) from
the source files and plan using reverse scans and rational arithmetic.
Another inspected previous tests and independently enumerated cue
choices. A third checked open work, recent reviews and overlap. The
lead agent implemented the [case comparison](audit.py), selector
bounds and [full delay calculation](envelope.py). These computations
share observations. They cannot supply a biological replication.

## Input versions

All views share **Dominica Sperm Whale Project** fieldwork. Follow the
[source overlap ledger](../../SOURCES.md#which-recordings-overlap)
and [date rules](../README.md#which-recordings-count). S19A contains
23 tags on 16, 24, 29 April 2014, 2, 19, 26, 31 March and 1, 7,
10 April 2015, 12, 24 April and 12, 13 May 2016. S01 dialogues omit
12 April 2016. All 14 dates have been used. Keep every view of a
date together. S01 REC may span several S19A bouts. We rerun the
selection separately. We do not add counts across exports.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant. [Exploring statistical
  relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665),
  Bioacoustics 2026. [Pinned input](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Use starts, local labels, focal flags, catalogue identifiers and
  positive inter-click intervals. Ignore derived histories. Code
  licence descriptions conflict and separate dataset terms are unclear.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio
  Torralba and Jacob Andreas. [Contextual and combinatorial structure
  in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8),
  Nature Communications 2024. Gero and DSWP collected and annotated,
  Sharma, Gero and colleagues curated. [Pinned CETI tables](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data).
  Catalogue date by tag via the modal date of matched identifiers,
  normalized to day-month-year. Dialogues supply the second view.
  No separate permission to republish annotation files assumed.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen. [The active space of
  sperm whale codas](https://doi.org/10.1242/jeb.246442),
  Journal of Experimental Biology 2024. [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use only the attachment estimates in [T-1632](../behaviour-labels/README.md)
  by @yesetsissenov. The full tag code uses the last two digits of
  the catalogue year. Bounds do not prove continuous annotation.

For the rate comparisons B means local slot 1. In S19A all 1,423
slot-1 rows are focal. The FORK label comes from IDN 5151 on
sw078a, sw085a and sw090b. No identities are inferred for other
slots. Tags on the same day may hear a single event, so the wider
comparison describes tag records with equal date weights. No
independent encounter counts from multisensor duplicates, no
cross-recorder timing, no waveform, depth or bearing analysis here.
The recorder cannot establish emission order or receipt without
bounds on clock and propagation error. The 1 ms screen is a flag
for conflicting credits. It does not certify direct paths. All
sets are retrospective and include disputed labels in the main test.

## Replay

Use Python 3.12.16, standard library. Save the three original files
under D as below, outside the repository. SHA-256 over exact bytes,
except the existing in-tree attachment table normalized to LF.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45  S01/DominicaCodas.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  S01/sperm-whale-dialogues.csv
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee  experiments/behaviour-labels/deployments.csv
```

From the repository root with D set, expect no differences. No
manual selections, unrecorded settings or random seeds.

```bash
set -eo pipefail
E=experiments/cycle-gap
for name in score check audit envelope
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [score.txt](score.txt) starts with disjoint exclusions, then
  counts of next, by four, supported, new X and truncated Y.
  A non-B tied time is screened before attachment and history.
  A missing prior B precedes the crowd screen. B-to-B histories use
  starts from attachment on. After a missing or shared-click flag
  the retrospective filtered analysis never backfills a decision.
  Eligible prefixes are rechecked using only marks through X. In
  the parent comparison the three-click restriction applies to X
  only. First per B within that subset is shown separately.
* [check.txt](check.txt) rebuilds 879 and 853 candidates,
  720 and 698 retained. Its ranges are exact fractions. Individual
  rows are equally weighted within arm and date. The overall clock
  comparison pools the arms within date. Only dates with both arms
  enter each comparison. The gain in absolute error is monotone in
  the possible wait for a fixed nonnegative shift. The lower
  difference is the three-slot lower gain minus the two-slot upper
  gain, and conversely for the upper difference.
* [audit.txt](audit.txt) checks every candidate, predecessor, arm,
  forecast, flag, outcome and retained set. The three joint lines
  in order are pooled, 19 March, 26 March. The state is the number
  of three-slot selections and four success counts. Each interval
  contributes exactly one cue. Collapse equal totals, then take
  differences only when both denominators exist. The separate
  daily extrema can be combined since no interval spans both days.
  The two local roles other than B are called X and C. In the
  blocked-return table, "other" means a number outside this roster.
* [envelope.txt](envelope.txt) gives all first-rule bends plus 0.5 s
  and reports the maximizing bends for each sensitivity. The sum
  for each attainable number of three-slot decisions is maximized
  before division. A second calculation enumerates the distinct
  three-slot sets in integer microseconds, checking every bend and
  midpoint. Counts for selections are totals of combinatorial
  choices, not tests on independent animals.

## Related work and limits

The seven-second roster and four-second inclusive horizon follow
[#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212).
The clock addresses remaining time after X. It differs from
[pauses after a focal ending](../../theories/failed/crowd-pause.md)
and [the race for next role](../../theories/failed/three-cadence.md).
The comparison of competing clocks in [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806)
and reuse of previous overlaps in [#3022](../../theories/current/within-wearer.md)
motivate a single opportunity even when another role intervenes.
See [#2595](../../theories/current/one-name.md) on local numbers,
[#3005](../../theories/current/paired-recipient-map.md) on missing
two-tag confirmation, [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200)
on segmentation and [#2524](../../theories/current/second-voice.md)
on shared clicks. See also the [pause](../../theories/current/pause-summary.md)
and [joining](../../theories/current/joining-summary.md) stopping
rules. This audit does not test a new cutoff for either question.
Only code, derived statistics and source locators are included.

# Plan: whose clicks follow the closing gap?

Track [T03 · Call endings](../theories/current/endings.md) · parent [W01](../discoveries/closing.md) ·
result page `theories/current/closing-voice.md` (or a correction of W01 if the partner reading wins) ·
analysis [tail_voice.py](tail_voice.py) · recount [tail_voice_check.py](tail_voice_check.py).

Frozen before any inter-pulse interval of a post-gap click was compared with the
clicks before the gap. Commit this file first. Score once. Keep later changes
visible with their scores.

## Two readings of one forecast

[W01](../discoveries/closing.md) waits for the first gap of at least 100 ms from
click nine onward in a fast regular sequence and predicts that at most two more
clicks follow. The table then ends the coda. Two explanations predict different
voices for the clicks after that gap.

- **Own voice (caller's ending).** The caller slows down and adds up to three
  clicks. The annotated boundary is one animal's call. A listener could predict
  the *caller's* ending, nothing about a partner.
- **Partner's voice (listener's next move).** The call really ended at the click
  before the long gap. The one to three later clicks are another whale's trailing
  or leading clicks that the annotation joined to the first series. Then the
  "ending forecast" counts a *partner's* next clicks, and [W01](../discoveries/closing.md)
  is a cross-whole timing statement in disguise.

The two readings predict different **inter-pulse intervals (IPI)** for the
post-gap clicks. Each click of a sperm whale carries its sender's pulse spacing.
Assayag et al.'s retagged table records one IPI per click. Under the own-voice
reading the post-gap clicks share the coda's IPI to within the sender's own
click-to-click variation. Under the partner reading they carry another animal's
IPI where the two animals differ.

## Baseline fixed before scoring

| Setting | Decision |
| --- | --- |
| Goal | Separate "caller's own final clicks" from "partner's clicks joined into the call" for the clicks after a W01 closing gap, using IPI as an independent voice cue. |
| Scope | [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table at `aab40e2`, all 23 tag streams. Development = the seven S01 development dates (one view per coda). The six later dates are spent by F04 and count as sensitivity only. `sw103a` (12 April 2016) is a transfer view. No claim about hearing: this is an attribution test at one recorder. |
| Metric and direction | Per event: absolute IPI distance of the post-gap clicks from the coda's earlier clicks, compared with the same distance for the last equally many regular clicks (placebo) and with an absolute floor of 0.10 ms. Direction: a post-gap distance well beyond the sender's own variation supports the partner reading. |
| Verify | `python3 -I experiments/tail_voice.py "$D/dswp-2014-2016-retagged-maor-2025.csv" --details` prints the flow, every event, the flags, the decision checks and the assay controls. A separately written recount must reproduce the counts and the per-event flags. |
| Guard | Independent cue (IPI) that the role labels did not use for timing; duplicate views removed across tags; development, spent and transfer dates reported apart; the dominant date shown; implausible IPI values (pulse-count errors) kept out of the partner count. |

## Data already examined before this plan

- Structural inventory of [S01](../SOURCES.md#s01-dominica-dialogues): rows per
  recording, roles, click counts, median inter-coda periods, whether the next
  other-role coda starts before or after a coda's last click, and the marginal
  share of last gaps at or above 100 ms. One timeline (`sw061b001_124`, rows 2–55)
  was printed with roles, starts and gaps.
- Cross-tag fingerprint counts on the two-tag days (candidate matches only).
- [S19A](../SOURCES.md#s19a-retagged-deployment) column inventory and value
  counts; IPI availability by focal flag and click count; within-coda IPI spread
  (focal median 0.009 ms, non-focal 0.024 ms); per-whale and per-role median IPI
  and spread; the counts of W01-triggered codas with at least one click after
  the gap, by focal flag and date; the counts of codas with a lengthened final
  gap; S01-to-S19A join coverage (2,734 exact twins of 3,839 rows). The Assayag
  notebook was read as text for provenance only; it was not executed.
- The merged record, the open PR list and the bodies of PRs #4, #34, #39, #45,
  #79, #98, #104, #122, #178 and #214. None compares the IPI of post-gap clicks
  with the coda's own clicks. #149 and #222 ask whether the same role resumes
  after a W01 ending; #107 and #167 move the boundary; #93, #184, #193 and #201
  discuss counting ceilings.
- **Not examined:** any IPI of a post-gap click against the coda's earlier
  clicks, the sizes of the post-gap gaps against the regular pace, or the IPI of
  concurrent other-role codas. All dates in the table were used by earlier work,
  so whatever follows is exploratory.

## Population A (primary): W01's closing gap, verbatim

Use the S19A rows. A coda qualifies when [closing.py](closing.py) `opening`
accepts its first eight gaps (each at least 15 ms, the first two at most 230 ms,
pace 30–60 ms) and the first gap of at least 100 ms occurs at index seven or
later (0-based, between clicks eight and nine or later). Let `k` be that index
plus one, as in `closing.py`: the long gap lies between click `k` and click
`k + 1`; `n − 1 − k` is W01's "remaining" count.

- **Tail** = clicks `k + 1 … n`, size `m = n − k` (so `m = remaining + 1`).
  Events need `m ≥ 1`: at least one click follows the long gap.
- **Regular part** = clicks `1 … k`.
- **One view per coda.** Group events on the same day from different tags with
  equal click count and every gap within 2 ms. Keep the focal view if there is
  one, else the first in file order. Report the dropped views.
- **Groups.** Development focal (primary), development non-focal (secondary),
  spent focal and non-focal (sensitivity), transfer (report only).

## Voice assay

For each event read `IPI1 … IPIn` (milliseconds). An event is **valid** when
every click has an IPI in (0, 20), every regular click lies within 15% of the
regular median (no half or double pulse errors in the reference), and the
standard deviation of the regular IPIs is at most **0.10 ms** for focal codas and
at most **0.05 ms** for non-focal codas (their estimates are noisier). Tail IPIs
are never screened beyond presence and range.

- `core` = clicks `1 … k − m′` where `m′ = min(m, 3)`.
- `Δ1` = |median IPI of the tail − median IPI of `core`|.
- `Δ0` (placebo) = |median IPI of the last `m′` regular clicks − median IPI of `core`|.
- `T` = max(0.10 ms, 3 × max(SD of regular IPIs, 0.02 ms)).
- A tail is **far** when `Δ1 > T`. A far tail is **plausible as another whale**
  when its median IPI is within 25% of the regular median; otherwise it is a
  **pulse-count error** and does not count for the partner reading. The same
  rule applied to `Δ0` gives the placebo flag rate.
- **Paired test.** Count events with `Δ1 > Δ0` against `Δ1 < Δ0`; two-sided exact
  binomial on the untied pairs.
- For each far, plausible tail: **partner match** if a coda of another role in
  the same recording has a click within 0.5 s of the tail's first click and a
  regular-median IPI within 0.05 ms of the tail's median; **self match** if the
  caller's other codas in the same recording have a median IPI within 0.05 ms.

## Decision

Support floor: at least 30 valid development focal events. Below that, or with
the far-plausible share between 10% and 20%, the verdict is **inconclusive**.

- **Partner reading supported** needs all of: far-plausible share at least 20%
  in development focal events; placebo flag rate at most 5%; paired test
  `p ≤ 0.05`; and a far-plausible share of at least 10% in both the development
  non-focal events and the spent events.
- **Partner reading refuted** needs all of: far-plausible share at most 10% in
  development focal events; paired test `p > 0.05`; far-plausible share at most
  10% in development non-focal events.
- Report partner and self matches for every far, plausible tail. A refutation
  with zero or few events on the non-dominant dates is limited to the dominant
  date and must say so.

## Strongest competing explanations and challenges

1. **Weak tail clicks give bad IPI estimates.** A far value outside ±25% is
   classed as a pulse-count error, not a partner. A far, plausible value is
   checked against concurrent roles and the caller's other codas. A mismatch
   that matches no one is reported as unexplained.
2. **IPI cannot separate these animals.** If two whales differ by less than the
   assay floor, misattribution is invisible. Report the between-role IPI
   separation per recording (clean codas, at least five per role) and the
   separations among the named wearers, with the share of pairs closer than
   0.10 ms. The refutation is proportional to that share.
3. **The annotation copied one IPI to every click.** Report the share of codas
   with exactly zero within-coda spread and the share with a single regular
   click deviating by more than `T` from the others. Per-click estimates must
   show both.
4. **One date dominates.** Show every date and the result without the largest
   date. The paired test and the shares are per event; no date-level
   generalization is claimed from one date.
5. **Duplicate views.** The cross-tag rule above; sensitivity without it.
6. **Non-focal noise.** Tighter validity for non-focal codas; sensitivity with
   0.05 ms for focal codas too.
7. **The rule itself.** Sensitivity at floors 0.075 and 0.15 ms and at 2× and
   4× SD, reported, not used for the verdict.

## Population B (extension, descriptive)

Not published in this PR (owner's decision after the pre-push reviews): the
extension was descriptive only, was not used for the verdict, and its sample
definition did not match its implementation. The original text follows for
the record.

All valid codas with 4–40 clicks whose final gap is at least 1.5 times the median
of the earlier gaps and at least 60 ms: is the last click the same voice? Same
assay with `m = 1` and `core` = clicks `1 … n − 2`. Not used for the verdict;
it shows whether short codas with a lengthened final gap behave the same way.

## What this cannot show

A shared IPI does not prove one animal; a different IPI does not identify which
animal, prove hearing or show intent. Non-focal roles may pool whales. The
sample is small and mostly one whale on one day for the focal set. The birth
encounter and May 2018 have no IPI columns, so there is no independent
encounter for this assay. No result here changes W01's forecast score; it bears
on who produced the clicks the forecast counts.

## Notes added after review (2026-12-20; not part of the frozen rule)

- "Standard deviation" is the population standard deviation of the regular
  clicks' IPI.
- The table records 40 gaps and 40 IPIs per row. One development row has 54
  clicks. The primary flow sets it aside as unassayable; `--long-rows` scores
  it on its 40 recorded clicks and 39 recorded gaps as a sensitivity (the
  40th gap column is zero padding; corrected after a pre-push review).
- A tail distance exactly equal to the threshold is not far. Every IPI
  threshold comparison uses one helper with a 1 ns tolerance so float noise
  cannot decide it (added after a pre-push review). The paired up/down
  direction compares the two distances after rounding their difference to
  1e-9 ms, so an exact tie in the input decimals stays a tie.
- One view per coda. After review, a cross-tag pattern pair counts as one coda
  only when the two starts also agree with the day's inter-tag clock offset
  (the 1 s bin holding most same-pattern pairs of that day, at least ten
  pairs; tolerance 1.5 s). `--dedupe gaps` restores the pattern-only rule of
  `closing.py`, which the recount also uses.
- Resolving power (challenge 2). A voice is another role in the same recording
  with at least five clean codas (a clean coda has at least three valid IPIs
  with a population standard deviation of at most 0.05 ms); its spacing is the
  median of the coda medians. An
  event counts as "every voice distinguishable" when all such voices lie more
  than 0.10 ms from the caller and as "at least one" when any does. Events
  without another such voice are reported apart: a companion's click could
  have passed unnoticed only where a companion voice is present and not every
  voice is distinguishable (19 of 30 development focal events).
- The verdict on the result page departs from the numeric rule above; the
  page states why.
- Notes added after a pre-push review (2026-12-22). The retagged REC column
  `sw061b00` pools three S01 recordings. Voices are therefore grouped by the
  S01 recording label, matched by exact start time, when the S01 table is
  passed; the split for development focal events is then 3 events with every
  voice distinguishable, 6 mixed, 20 with none and 1 without another voice,
  and a companion's click could have passed unnoticed in 26. With the REC
  column alone the split was 10, 6, 13, 1 (19 events). "Plausible" is
  measured against the median of all regular clicks, as stated above.
- Rows with a blank `Focal` (157, all `sw133b`; three of them spent events)
  are neither focal nor non-focal: they form their own group and enter
  neither spread control (added after a pre-push review).

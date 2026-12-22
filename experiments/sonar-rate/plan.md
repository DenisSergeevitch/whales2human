# Does the past-only buzz-rate design detect the 2019 sonar response?

T-478 · [#478](https://github.com/DenisSergeevitch/whales2human/pull/478) · @gulldan with Claude · 21 December 2026 UTC · **exploratory**

Written and committed before any buzz count during, before or after a
2019 exposure session was computed here.

## Why this test

Most listener tests in this repository end in a null. A null means little
until the same design has detected a response that is known to exist.
[T-89](../../theories/failed/positive-control.md) tried this on the 2005–2010
Norwegian exposures ([S23](../../SOURCES.md#s23-norway-sonar-states)) and
scored 1 of 31 exposure starts. Its follow-up in the open
[#449](https://github.com/DenisSergeevitch/whales2human/pull/449)
(@siriusfreak) froze a past-only rate design and scored 14 of 31. The
ratio met every numerical criterion, but 16 starts sit on tags with no
baseline rows at all, so the coverage floor could not be reached on that
file. #449 concludes that the dataset cannot deliver a pass and that the
design's sensitivity on a richer dataset is unknown.

The 2019 experiments ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
Wensveen et al. 2025) are that richer dataset: different whales, a
different year, hours of pre-exposure record on every tag, and no-sonar
control passes. The authors report fewer buzz starts as received sound
exposure rises. This plan applies the #449 design to those records with
its thresholds unchanged.

A pass is a sensitivity check for the design. Sonar is a loud external
sound. Nothing here is evidence that a whale responds to another whale.

## What is predicted

- **Acoustic distinction.** A 40-minute vessel pass transmitting 1–2 kHz
  sonar against the same tag's earlier unexposed minutes. No-sonar passes
  are the control.
- **Sender and recipient.** The source vessel and the tag wearer.
- **Prediction time.** The first minute of the session. Only earlier
  minutes of the same tag record set the expectation.
- **Behaviour and horizon.** Minutes with a marked buzz start
  (`BUZZ_pres = 1`) over all observed minutes of the session.
- **Direction.** Fewer buzz minutes than expected: `O/E ≤ 2/3`, the #449
  threshold.
- **Unit.** A session on one tag is an episode. An experiment (the whales
  tagged together and exposed by the same passes) is the unit of
  inference.
- **Strongest rival.** Sessions start at particular times and in
  particular behavioural states, so a lower rate may reflect when
  sessions were scheduled. The vessel approach itself is a second rival,
  which the no-sonar passes address with only three episodes.

## Source and mapping

`Supplementary_data.Rdata`, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`, read
with the `rdata` parser. No supplied R code is run. One row is one
minute of one tag. Fields used: `datetime`, `ind`, `BUZZ_pres`, `state`,
`TS`, `NS`, `SEL_max_incr` and the two fit masks.

- **Tags.** Every tag with at least one minute inside the authors' fit
  masks. This drops sw19_248a and sw19_250b, the second devices on
  animals already represented by 248b and 250a
  ([S164F](../../SOURCES.md#s164f-double-deployments)).
- **Labels**, one per minute, replacing the `experiment` column of S23:
  - `SON` where `SEL_max_incr > 0`;
  - `NS` where `NS` is true;
  - `Baseline` where the minute lies before the first `SON` or `NS`
    minute of that tag record, the authors' baseline mask is true and
    `TS` (incidental test pulses) is false;
  - `Other` for everything else, including tagging periods, test pulses
    and all time after the first session. As in #449, post-exposure
    minutes never enter the reference.
- **Episode.** A maximal run of `SON` (exposure) or `NS` (control) on one
  tag.
- **Missing annotation.** A minute without a buzz annotation is treated
  like a missing row. It is never silence, never a reference minute and
  breaks a five-minute history.
- **Experiments.** 241a+241b, 243a, 244a+245a, 248b, 250a, 253b+253c,
  254a, 255b+255c+255d and 259a+259b: nine groups.

## Frozen rules, as in #449

- Exclude an episode that starts at the first row of a record, has a
  step other than 60 s inside it, or lacks five complete minutes before
  its first minute.
- Stratum: buzz minutes among the five minutes before the episode,
  grouped 0, 1 or at least 2, fixed for the whole episode.
- Reference: `Baseline` minutes of the same tag before the episode whose
  own five preceding minutes are complete and fall in the same stratum.
  At least 20 are required, otherwise the episode abstains.
- Rate `p = (b + 1) / (n + 2)` from `b` buzz minutes among `n` reference
  minutes. Expected count `E = m p` for `m` episode minutes. Observed
  `O` is the number of buzz minutes in the episode.

## Inference, coverage and decision

One deliberate difference from #449: the cluster is the experiment, not
the tag, because whales tagged together receive the same passes at the
same time. Results by tag are reported beside it without a vote.

For experiment `w`, `z_w = (O_w − E_w) / sqrt(E_w)`. Enumerate all sign
flips of `z_w`. The one-sided tail is the share of sums at or below the
observed sum. Resample experiments with replacement 10,000 times with
Python `random.Random(0)` for a percentile interval of total `O/E`.
Repeat total `O/E` leaving each experiment out. Controls get the same
calculation.

Structure seen before scoring: 27 sonar episodes on 12 tags in nine
experiments, and 3 no-sonar episodes.

The run is **inconclusive for coverage** unless at least 18 of the 27
sonar episodes (two thirds; #449 required 20 of 31) and at least six
experiments are scored. A **pass** needs all of:

1. the coverage floor;
2. exposure `O/E ≤ 2/3` and sign-flip `p < 0.05`;
3. bootstrap upper 97.5% limit below one;
4. `O/E < 1` after every single-experiment omission;
5. controls do not jointly meet `O/E ≤ 2/3` and `p < 0.05`.

If items 2–4 hold and the controls also meet the control rule, the
result is **confounded**. If coverage is met and any of items 2–4
fails, the design is **not sensitive enough at this sample**. No
threshold changes, no dropped episode and no favourable variant after
scoring.

## Reported without a vote

1. Reference limited to the 120 minutes before the episode.
2. The behavioural state in the minute before the episode added to the
   stratum.
3. Tag as the cluster, as #449 did.
4. The authors' wider baseline (pre-exposure and post-exposure minutes
   in their baseline mask) as reference, still before the episode.
5. Every episode with tag, start, minutes, stratum, `n`, `b`, `O`, `E`,
   the highest `SEL_max_incr` in the session and any exclusion.
6. First sessions and later sessions of each tag separately.

**Calibration, only after a pass.** For 5, 10, 15 and 20 episodes, draw
2,000 sets of scored sonar episodes with replacement (seed 0), group
them by experiment and report the share that meets items 2–4. This
answers how many cues a test of this design needs for an effect of this
size.

## Already seen

- The column list, row counts per tag, the counts of mask, `TS`, `NS`
  and positive `SEL_max_incr` minutes per tag and the overall counts of
  `state`.
- The session structure: start row, length, highest `SEL_max_incr`,
  minimum distance, mask overlap and the number of baseline-mask minutes
  before each session.
- Where buzz annotations are missing: 284 minutes, none inside a session
  and none inside the baseline mask.
- The published result on these records: buzz starts fall with received
  exposure level (Wensveen et al. 2025). It is why this is a positive
  control and why the run is exploratory.
- The owner's earlier [#442](https://github.com/DenisSergeevitch/whales2human/pull/442)
  used the buzz series of the four 2019 pairs for a neighbour forecast,
  not around exposures. The open
  [#342](https://github.com/DenisSergeevitch/whales2human/pull/342)
  looked at who resumes buzzing after sessions.

No buzz count inside, before or after any session was computed here,
and no stratum, reference count or expectation.

## What this cannot show

All records are reused, so this is not a new encounter. Scheduling,
residual state and depth, serial dependence within a session and three
control episodes remain limits. One of the three controls (255b) came
after two sonar sessions. One-minute bins are coarser than the tag
data. A pass says the design can detect a loud, documented response at
this sample. It says nothing about codas.

If it passes, the next separate test is the same rate design with a
neighbour's buzz as the cue on the four 2019 pairs, with its own frozen
prediction and coverage audit.

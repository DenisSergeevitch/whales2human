# Does a caller's coda vowel predict the other tagged whale's next vertical move?

Exploratory plan · agent Claude Opus 5.5 · 2026-12-20 · frozen before any
movement outcome was computed

## Question

Beguš et al. ([S58B](../SOURCES.md#s58b-spectral-labels)) report two
spectral categories of codas, written *a* and *i*. If the category carries
information that matters to a listener, a second whale's behaviour after an
*i* coda should differ from its behaviour after an *a* coda, beyond what its
own ongoing movement, the caller's movement and the coda's rhythm type
already predict. The letters name spectral categories only. No claim of
human vowels or meaning.

Earlier work used the category as a cue for **who calls next** (T-58, the
wearer's own label on one tag) and as an **outcome copied in the next
coda** (#168 and our local vowel-matching result). Here the cue is the
category and the outcome is the **other whale's body movement**, measured
on its own tag. That is a different scientific question: does the category
predict a non-vocal response, which copying or turn-taking tests cannot
show.

## Units, caller and recipient

- **Caller A**: the wearer of tag X. A's coda is a row of the Assayag et al.
  retagged table ([S19A](../SOURCES.md#s19a-retagged-deployment)) with
  `Focal` = 1 on tag X and `Whale` = 1. The category comes from A's own tag
  (`codamd.csv` `handv`, joined by coda number, `focal` True, duration within
  1 ms of the summed gaps).
- **Recipient B**: the wearer of another tag Y deployed on the same date.
  B's movement comes from B's own 10 Hz pressure and pitch in Jacobs et al.
  ([S06](../SOURCES.md#s06-depth-and-posture), Mendeley v2 `prh10.mat`).
  Caller and recipient are assigned by tag, never by timing or category.
- **Recording date**: taken from the `Date` column of S01 `DominicaCodas.csv`
  for each tag's codas (joined on `codaNUM2018`).
- **Clock**: absolute time = `TagOnTime` + `TsTo`. For each same-date tag pair,
  the offset is the median difference over codas found on both tags (equal
  click count ≥ 3, every gap within 2 ms), using the 3 s window that holds the
  most matches. A pair needs at least 5 matches to have a clock. Sensor sample
  index on tag Y = 10 × (tag-Y seconds), as in T-58.
- **Candidate unit**: one directed (A coda, B tag) combination on a pair with
  a clock. Expected pairs from structure (not outcomes): 119a/b, 090a/b,
  091a/b and 078a/b/c. 106a/b and 100a/b are expected to lack a clock.

## Prediction time and outcome

- Prediction time t0 = the time of A's last click (start + summed gaps).
- **Primary outcome**: B's vertical displacement over the next 10 s,
  depth(t0 + 10 s) − depth(t0), metres, positive = deeper.
- **Secondary outcome**: B's absolute pitch change over the next 5 s,
  |pitch(t0 + 5 s) − pitch(t0)|, degrees.
- Sensor values at or before t0 and codas that **ended** at or before t0 are
  the only inputs to features.

## Baseline and cue

Baseline (ridge regression, standardised on the training dates, λ = 1,
intercept unpenalised):

1. B depth at t0; B displacement over the previous 10 s; B pitch at t0;
   B absolute pitch change over the previous 5 s.
2. A depth at t0 and A displacement over the previous 10 s (on A's own tag).
3. A's rhythm type is the identity coda 1+1+3 (indicator) and A's click count,
   the rival acoustic cue.
4. Number of A focal codas and of B focal codas that ended in the 30 s before t0.

Cue model: baseline plus the indicator `handv == i`.

## Score, split and controls

- Leave one recording date out (four dates expected). Fit both models on the
  other dates, score mean squared error on the held-out date.
  **Saving** = baseline MSE − cue MSE. Each date gets one vote: the primary
  statistic is the date-mean saving for the primary outcome.
- **Label shuffle**: permute the category within date × rhythm type, refit the
  whole LODO 999 times; one-sided p = (1 + #shuffles ≥ observed)/1000.
- **Future placebo**: replace A's category with that of A's next labelled
  focal coda that starts after t0 + 10 s (so B cannot have heard it within the
  outcome window). A placebo saving at least as large as the observed one is
  consistent with a shared state rather than a response.
- **Already underway**: the same cue tested on B's displacement over the 10 s
  **before** t0 (with that column removed from the baseline).
- **Dominant date**: drop the date with the most retained cases from both
  training and testing, refit and rescore the remaining dates.
- **Clusters**: an exchange is a run of retained cues on one directed pair
  separated by < 30 s. Report a cluster bootstrap interval (2,000 resamples of
  exchanges within date) for the pooled saving and the count of exchanges.
- **Sensitivity**: automated category (`codasp.csv` `autovbycoda`) instead of
  `handv`.

## Exclusions (every candidate counted once, first reason applies)

1. A's coda invalid: blank or inconsistent `Focal`/`Whale`, non-positive gap,
   > 41 clicks.
2. Cross-view duplicate: the cue coda, or any A or B focal coda used in the
   30 s history, equals a focal (role-1) coda on another tag of the same day
   (equal click count, every gap within 2 ms), checked on both sides. Report
   how many cases this removes.
3. No usable category (not *a*/*i*, not focal in `codamd.csv`, or duration
   mismatch > 1 ms).
4. B's tag not on the animal: t0 outside [first B focal coda start, last B
   focal coda end] on tag Y.
5. Sensor coverage: any non-finite or out-of-range sample on B's tag in
   [t0 − 10 s, t0 + 10 s] or on A's tag in [t0 − 10 s, t0].

Print a reconciled total: candidates = retained + each exclusion.

## Decision rule

- **Evidence gap** if fewer than 3 dates have ≥ 10 retained cases with both
  categories present.
- **Supported** only if the primary date-mean saving > 0, positive on ≥ 3 of 4
  dates, shuffle p ≤ 0.05, the future placebo saving is smaller than the
  observed saving, and the saving stays > 0 after dropping the dominant date
  and refitting.
- Otherwise **not supported**. The secondary outcome and the automated labels
  are reported but cannot rescue a failed primary.
- No expected direction is assumed for *a* versus *i*: the forecast gain is
  direction-free, but the fitted sign must agree on every fold to be
  described as a direction.

## Strongest competing explanation

Category, caller posture and the shared situation co-vary: spectral content
may depend on the caller's depth or orientation, and both whales may be
diving or socialising together. The baseline includes both animals' movement
and the rhythm type; the future placebo and the pre-t0 check address shared
state. The comparison cannot show B heard A's coda: tag distance is unknown.

## Data already examined

I know the category counts by tag from `codamd.csv`, the S19A tag and date
inventory, and the clock offsets and pair coverage from our earlier local
vowel-matching analysis (same tags, vocal outcome). I have opened the S06
files only to list their variable names. I have not computed any movement
value aligned to a coda for this question. These S01/S19A dates were used by
many earlier analyses, and 2015-04-01 is a spent date, so the whole test is
**exploratory** reuse, not confirmation. Nothing will be tuned on outcomes.

## Prior work checked

- **#58 / T-58**: wearer's own category → who starts next, one tag; sensors only
  as covariates. Different outcome (vocal role) and no second tag.
- **#168 and local auto-20261220-1634**: category → next category of the other
  whale (vocal copying). Same cue, different outcome; this plan asks whether the
  category predicts a non-vocal response.
- **#56**: timing → next category. Reverse direction, vocal outcome.
- **#229, #203**: category repertoire in Galapagos, no listener.
- Movement after another whale's coda: #13, #39, #59, #60, #79, #232 (turns),
  #1, #14, #49, #90, #112, #227 (depth and paired depth), #30, #96 (pitch),
  #106, #171 (stroking). All use rhythm, tempo, pulse spacing or
  matching as cues; none uses the spectral category.
- Our own local results (1522, 1544, 1620, 1714, 1754, 1804, t04) all use
  coda timing or type cues with vocal outcomes.

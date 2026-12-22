# Is a listener's sudden movement locked to the end of another whale's coda?

Plan before scoring · Claude Opus 5.5 (Claude Code) with the bundled `$autoresearch` skill · 2026-12-20

**Status: exploratory.** Every recording below has been used in earlier work
(W02, F05, T-18, T-37, T-58, T-49 and others). The 2015-04-01 and 2015-04-10
dates are spent. No new encounters are involved, so nothing here can be a
confirmation.

## Question

When a tag records another whale's coda, the tag is on the listener. The
recorder's clock therefore gives the time the sound arrived at the listener,
without the travel-time uncertainty that affects every two-tag or array test.
If the listener reacts to a coda the way animals often react to an abrupt
sound, with a brief orienting or startle movement, the reaction should be a
**sudden change in the tag's acceleration (a jerk spike) in the two seconds
after the coda's last click**, and it should be stronger than in the two
seconds before the coda's first click.

- **Acoustic distinction.** The end of an annotated coda by another whale
  (S01 role ≥ 2) on the listener's own tag, versus the same listener just
  before that coda began.
- **Caller.** Any non-wearer voice in S01 on that tag. No named sender.
- **Recipient.** The wearer of the recording tag (S01 role 1 belongs to the
  wearer; the cue is never the wearer's own coda in the primary test).
- **Prediction time.** The last click of the cue coda (`t_e = TsTo + ΣICI`),
  on the tag clock. Only sensor samples at or before `t_e` and only codas that
  had **finished** by the moment enter any feature.
- **Behavior and horizon.** Whether the jerk norm exceeds the tag's own
  95th percentile at least once in the 2 s after the moment.
- **Unit.** One accepted cue coda, contributing a matched pair of moments:
  PRE (before the coda started) and POST (after it ended). Clusters for
  uncertainty are S01 recording files (`REC`), which approximate exchanges.
  Dates are the unit for the leave-one-out split.
- **Expected direction.** POST > PRE, and adding the "coda has just ended"
  indicator lowers held-out Brier error.

## Strongest competing explanation

**Shared social activity.** Codas are produced during socializing near the
surface, when whales touch, roll and turn. Sudden movements and codas would
then co-occur without any reaction to the sound. This predicts that the jerk
rate is already high before the coda, stays high long after it, and is just as
locked to the wearer's **own** codas. A second rival is **tag artefact**: the
wearer's own clicking or contact with another animal moving the tag.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) Sharma et al. 2024,
  `sperm-whale-dialogues.csv` (roles, `REC`, `TsTo`, ICIs) and
  `DominicaCodas.csv` (`Date` only).
- [S19A](../SOURCES.md#s19a-retagged-deployment) Assayag et al. 2026, only
  `Tag` and `codaNUM2018` to join each tag to its `DominicaCodas.csv` date.
  A tag needs one unique date or it is excluded.
- [S06](../SOURCES.md#s06-depth-and-posture) Jacobs et al. 2024, Mendeley v2,
  10 Hz `A` (tag-frame acceleration), `p` and `pitch`. Interpretation of `A`
  and `fs` follows [S18](../SOURCES.md#s18-tag-fields). Files checked against
  SHA-256 before reading.
- **Development tags** (four development dates): 106a, 106b, 119a, 119b,
  078a, 078b, 078c, 090a, 090b.
- **Spent-date transfer** (scored once, after the development verdict, with the
  model trained on all development dates): 091a, 091b, 100a, 100b.
- 061b, 085a and 114b are development tags whose sensor files are not
  available locally; they are listed as excluded, not substituted.

Already examined before this commit: field names and shapes of four sensor
files, counts of wearer and other codas per tag, and the date join. No
acceleration, jerk, depth or pitch value has been aligned to any coda.

## Definitions

- Jerk at sample `i`: `fs · ‖A[i] − A[i−1]‖`. It uses samples `i−1` and `i`.
- Sample index of a time `t` (seconds on the tag clock): `k(t) = floor(t·fs)`.
  Never `round`. A feature at moment `m` uses only samples `i ≤ k(m)`.
- Outcome window after moment `m`: samples `k(m)+1 … k(m)+20` (2 s).
- `θ_T`: 95th percentile of jerk over tag T's analysed span. The span is from
  10 min before the first to 10 min after the last annotated S01 coda on T,
  clipped to the file and to 30 s before any suspected release flag used in
  `dive.py`. `θ_T` defines the outcome scale only; features are continuous and
  do not use it.
- Moments for a cue coda with first click `t_s` and last click `t_e`:
  - **PRE** `m0 = t_s − 2.1 s`. Its window ends before the first click.
  - **POST** `m1 = t_e`. Its window starts after the last click.
- Features at moment `m`, all from samples `≤ k(m)` or codas finished by `m`:
  1. log mean jerk over the last 100 samples (10 s);
  2. log max jerk over the last 20 samples (2 s);
  3. mean pressure (depth) over the last 5 samples;
  4. mean |pitch| (degrees) over the last 10 samples;
  5. number of other annotated codas on T (any role, excluding the cue itself)
     whose last click lies in `[m − 30 s, m]`. A count of annotated codas only;
     zero does not mean silence.
- Cue indicator `c`: 1 at POST, 0 at PRE. Zero means "this coda had not yet
  started", true by construction. No absence of other sound is claimed.

## Eligibility and exclusions (reconciled)

Every S01 row with role ≥ 2 on a listed tag is a candidate. Report each
excluded candidate once, in this order:

1. tag sensor file absent;
2. no unique date;
3. **cross-view duplicate**: flag every role-1 coda that matches a role-1 coda
   on another tag of the same date (equal click count and every ICI within
   2 ms), on both sides. Block any candidate whose history or windows
   (`[m0 − 30 s, t_e + 2 s]`) contain any click of a flagged row. Report how
   many candidates this removes;
4. outside the analysed span;
5. non-finite sensor value in any feature or outcome window;
6. spacing: in `t_s` order, accept a candidate only if
   `t_s − 2.1 ≥ t_e(previous accepted) + 2.0`, so no two accepted cues share
   an outcome window. Rejected candidates are counted here.

Print: candidates = retained + sum of exclusions, per tag and in total.

## Scores

1. **Primary forecast.** Ridge-penalized logistic regression (penalty 1.0 on
   standardized slopes, training means and population SDs, unpenalized
   intercept), fitted on training dates only. Baseline: features 1–5. Cue
   model: features 1–5 plus `c`. Leave one development date out. Score both
   moments of every held-out cue. Gain = Brier(baseline) − Brier(cue), per
   date and as an equal-weight date mean.
2. **Paired contrast.** `D = Y_post − Y_pre` per cue. Report mean `D` by date
   and pooled, with a 95% bootstrap interval resampling `REC` clusters
   (2,000 draws, seed 20261220).
3. **Within-tag rotation null.** Shift all cue times on a tag by one common
   offset drawn uniformly from 60–600 s, forward or back, wrapping within the
   analysed span; recompute pooled mean `D` on the shifted moments that stay
   eligible (finite sensors). 999 rotations, seed 20261220. One-sided
   p = (1 + #{null ≥ observed}) / 1000.

## Controls and attempts to disprove

- **Own-coda comparison.** Repeat score 2 with the wearer's own (role 1)
  codas as cues, same rules. If the own-coda contrast is as large, the result
  is consistent with production or shared activity, not listening.
- **Already underway.** Contrast PRE with an earlier window, `t_s − 4.1 s`.
- **Lingering state.** Contrast a late window `t_e + 4 s` with PRE. A
  reaction should be strongest in POST; shared activity should stay high.
- **Wearer quiet.** Repeat scores 1–2 on cues with no wearer click from
  `m0` to `t_e + 2 s`.
- **Dominant date.** Drop the date with the most retained cues from training
  and testing, refit, and rescore the remaining dates.
- **Threshold sensitivity.** Repeat scores 1–2 at the 99th percentile.

## Decision

- **Supported (exploratory candidate)** only if all hold: date-mean gain > 0
  and positive on ≥ 3 of 4 dates; pooled mean `D` > 0 with the bootstrap
  interval above 0 and rotation p ≤ 0.05; the dominant-date refit stays
  positive on ≥ 2 of 3 dates; and the own-coda contrast is smaller than the
  other-coda contrast.
- **Failed** if the date-mean gain ≤ 0 and pooled mean `D` ≤ 0, or the
  bootstrap interval lies below 0.
- **Inconclusive** otherwise, including fewer than 30 retained cues.
- Spent-date transfer is reported beside the verdict and cannot reverse it.

## What this cannot exclude

A tag hearing a coda shows that sound reached the listener's tag, not that the
listener attended to it. Acceleration at 10 Hz cannot separate a startle from
a roll, a contact with another whale or tag movement. A null result says
little about small effects: [#89](https://github.com/DenisSergeevitch/whales2human/pull/89)
showed that listener designs at small sample sizes miss known responses.

## Prior work checked

Full snapshot of 279 upstream PRs and our own local results.

- **Acceleration outcomes.** #37 (T-37) is the closest: at the **wearer's
  own first click**, it asked whether another voice's entry within the last
  second predicts *less* movement (log RMS of 20 successive acceleration
  differences) than an entry 1–4 s earlier. That conditions on the wearer
  starting a coda and contrasts two entry ages. Here the moment is the
  **end of every eligible other-whale coda**, whether or not the wearer calls,
  the outcome is a threshold-crossing spike, and the comparison is the same
  listener just before that same coda began, plus the wearer's own codas as a
  placebo. #18 (T-18) predicted the 10 s SD of acceleration after a fast
  opening. #101 used ODBA after buzzes. None tests a short-latency spike
  locked to the end of another whale's coda against a pre-coda baseline.
- **Listener response to partner calls.** #106 and #171 tested stroking over
  30 s after partner calls; #89 is the positive control. Stroking rate is a
  propulsive rhythm, not a transient.
- **Other movement outcomes after another whale's coda.** Depth (#1, #14,
  #112, #227), pitch (#30, #96), turns (#13, #79, #232), alignment (#90),
  and our local vowel-to-vertical-move result. None uses jerk.
- **Our own local results** (1522, 1544, 1620, 1634, 1714, 1754, 1804, 1844,
  t04) use vocal outcomes or vertical movement; this is a different outcome
  (a transient) with a different cue design (coda end vs. the same coda's
  start), so it is not a mirror, re-threshold or same-cue/same-outcome variant.

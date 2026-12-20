# T02 · Will the tag wearer's next opening follow another voice's pace?

**Owner @aumkara · 2026-12-20 · exploratory, before scoring.** I used OpenAI
GPT-6.3 Astra to choose and run the test. I know [W03](../discoveries/paired-starts.md),
[F01](../theories/failed/rapid-invitation.md), the dive results, PRs #1 and #2,
and Sharma et al.'s work on imitation. I inspected the dialogue header and
recording/role counts and tag inventory, no new interval pairs or scores.
This tests one piece of [T02](../theories/current/shared-rhythm.md): **pace
on the next marked return**, separate from predicting entry or a joint switch.

## Freeze the clock

- Use [S01](../SOURCES.md#s01-dominica-dialogues) dialogues and
  [S06](../SOURCES.md#s06-depth-and-posture) v2, hashes in
  [inputs.sha256](inputs.sha256). Only the seven [development dates](README.md#which-recordings-count).
  One instrument per date: first alphabetically among the listed S06 files.
  Repeat separately with the last instead. No untouched encounters.
- Work within exact `REC`. Use W02's local role 1 as the potential recipient,
  any other role as the sender. Use the source assignments, never infer roles
  from a tempo match. Flag a disputed wearer if the first four intervals all
  agree within 2 ms with a wearer on another tag that day. Drop disputed
  wearer openings and openings with a competing mark within 2 ms of any of
  their first five clicks on the tag. Treat near-identical sender/previous
  wearer prefixes (same 2 ms rule) as possible echoes. No claim of hearing.
- At another voice's fifth arrival, predict a **longer** first-to-fifth span
  (ms) on the wearer's next call for a longer incoming span. Extra clicks
  allowed. Require the latest wearer start before the cue to be within 16 s
  of cue onset, its fifth click before onset and no wearer clicks from onset
  through the forecast. Keep only the first eligible fifth per previous wearer
  start. Require usable 10 Hz pressure and pitch history, with W02 release cuts.
- Score only the first following wearer start in that recording, within 16 s
  of prediction, with five usable clicks. Record short calls, ambiguous marks
  (including possible echoes of the cue) and missing follow-up separately.
  Never skip ahead to a better target. Missing returns are unscored. This
  conditions on annotators' segmentation and a measurable response.

## Test against persistence and a shared situation

Fit the **change** from the wearer's previous span by ridge regression
(sum of squared errors + 10 times sum of squared slopes; unpenalized intercept,
training-set population z scores, constant columns zero). Leave one whole date
out at a time. Baseline: last wearer span, change from the preceding wearer
opening if available in the prior 16 s, time since last wearer onset, counts
of wearer and other starts in the past 16 s, last other span in that window,
depth, pitch and five-second changes in both. Use zero and availability flags
for missing earlier spans. Freeze history at cue onset; use trailing half-second
sensor medians ending one second earlier. Add **only** the incoming span.
Also compare simply repeating the last wearer span.

Primary score: mean absolute error in ms, averaging within date then equally
across dates. Report gains, win/loss/tie counts and every row's errors. Show
whole-date sign flips and delete each date in turn, refitting. Challenge the
pairing by independently rotating incoming spans cyclically within `REC`,
sender role and 60 s clock bin of onset, preserving local order and leaving
singletons fixed. Refit for 999 draws (seed 20261220); include the observed
assignment in the upper tail. Also repeat excluding responses starting within
250 ms of the fifth arrival and, separately, any third call interleaving
the cue's first five clicks. These checks cannot resolve unmarked calls,
sender movement, advance preparation or sound paths.

Require at least 30 scored returns across four dates, otherwise inconclusive.
Retire this forecast if it saves **less than 5 ms** over history (one percent
of a half-second opening), fails to beat persistence or has a nonpositive cue
slope in any fold. Even a pass is only a candidate: require positive gains
after each deletion and on both restrictions and alternate tags, and rotation
tail ≤ .05 with ≥20 movable cases; otherwise unresolved. No tuning on misses.
Independently reconstruct the key cases from source rows. A new test of
imitation needs independent recordings with verified tracks and coverage.

Planned replay from the repo root, with the original files outside the clone:
`python3 -I experiments/recipient_pace.py "$D" --details`.

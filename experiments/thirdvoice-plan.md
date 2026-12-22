# NEW · Do two close starts predict a third role next?

@weals-theater with OpenAI Codex · 2026-12-20 · exploratory, frozen before
computing this contrast. We know the launch summaries, related PRs and
earlier work on these dates including [#30](https://github.com/DenisSergeevitch/whales2human/pull/30).
We inspected the CSV header, opening rows and counts of roles per recording.
One segment alone contains 731 rows. The dates are reused, never confirmation.

[W03](../discoveries/paired-starts.md) compared two rhythms after both
starts. [#33](https://github.com/DenisSergeevitch/whales2human/pull/33)
forecasts role 1 after a split prefix and
[#35](https://github.com/DenisSergeevitch/whales2human/pull/35) asks if an
interrupter keeps the floor. Here the target lies **outside both roles**.
The prediction is that close starts raise its probability. The strongest
rivals are an outside role already due to return in a busy recording and
a structural advantage while the first two tracks are still occupied.

## What counts

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) dialogue
CSV at the listed hash, only the seven [development dates](README.md#which-recordings-count).
One deployment per date in date order, sw106a, sw114a, sw119a, sw061b,
sw078a, sw085a, sw090a. Keep exact REC boundaries. Treat Whale as a
local track, including 1, with no wearer attribution
([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).
Build click times by adding positive ICIs to TsTo. Stop on malformed input.

- A and B are consecutive, uniquely timed starts from different labels in
  the same segment, in that order, within 1.5 s. The cue is lag ≤250 ms
  as in W03. Require at least one start **outside the pair** in the
  30 s before A. No target needs to have appeared again to qualify.
- Decide at B + 1 s. Abstain if any new start has already been marked
  after B by then, if A or B starts within 2 ms of another row's click
  known by then, or if both four-gap prefixes are available by then
  and agree to within 2 ms on every gap (possible copy).
- Score the very next marked start C through B + 5 s. Count missing
  follow-up separately. Never seek a replacement. Censor tied or contested
  C starts (another row's click within 2 ms), or C starting before or at
  the last click of any other earlier row. This retrospective outcome
  restriction makes both members available. A hit is C outside A and B,
  even if a different outsider from the previous one. This is conditional
  on annotation and resolvability. No claim of silence, hearing or reply.

## Comparison and decision

Predict that binary event with ridge logistic regression on other whole
dates. Standardize on training rows only, constant scale 1, summed
negative log likelihood plus 5 times the sum of squared slopes, free
intercept. The baseline uses counts of A, B and outside starts and number
of distinct outside labels in the 30 s history, age at A of latest A,
B and outside starts (30 s if absent), interval between last two starts
of the most recent outside label in that history (30 s if unavailable),
whether the immediately preceding start in that history was outside,
click counts to decision for A and B and **continuous start lag**.
Add only the close flag. This asks about a specific step beyond smooth
timing. Skip an untrainable fold. Report every date, hits, misses, row
locators, probability errors and each deletion of a whole date with refit.

Score mean squared probability error (Brier), average within date then
equally over dates. Gain is baseline minus augmented. Displace the
observed flag by one up to 20 scored opportunities cyclically within each
exact REC in time order, refit, and report all gains as local decoys,
including repeats. Also report raw rates and stress scores after dropping
the largest REC, after requiring C to clear all previous endings by
at least 250 ms, and excluding segments with overlapping rows of the
same label (possible pooling). Show how often C already appeared in
the prior history. None of these checks can rescue a miss.

Require ≥4 dates containing both cue classes, ≥30 close and ≥30 other
scores, ≥20 outside outcomes and ≥20 within-pair outcomes in all.
Below these floors the result is inconclusive. With support, nonpositive
gain retires the step forecast on these data. A candidate needs gain
≥0.005, positive cue slope on every fold, positive gains on all deletions
and stress tests and gain exceeding every decoy. Other results remain
open. This is a practical screen, not a calibrated significance test.

Replay with Python 3.11+ standard library and verify counts independently.

```sh
python3 -I experiments/thirdvoice.py "$D/S01/sperm-whale-dialogues.csv" --details
```

Next test on independent, continuously monitored three-source encounters
with blinded acoustic localization, calibrated paths and a listener's
own pre-cue activity. Freeze before measuring that listener's return.

## Diagnostic after the frozen run

The primary run failed (0.164423 baseline, 0.166424 with the flag).
Lines 1182–1185 show that a role outside the supposed duet was already
clicking across A. Before counting this across cases, freeze one further
diagnostic. Drop scored pairs if **any earlier outside row** in the same
REC has a click in [A start, B + 1 s]. Refit the same models by date.
Report both rates, losses and retained support. This tests sensitivity to
a multi-role burst already in progress. It cannot change the verdict or
establish when any whale actually heard the pair.

This diagnostic changed the sign (gain +0.001415 in 150 cases). To
challenge it, repeat the original single-date deletions and 20 displaced
flags on that subset without further selection. Report slopes and counts.
These are post hoc checks of fragility only. Stop with that comparison.

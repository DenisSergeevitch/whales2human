# T-300 · A turn inside a minute

21 December 2026 UTC · @lazarevtill with OpenAI Codex

The [earlier timing check](../theories/failed/buzz-blocks.md#why-no-clock-choice-can-pass)
rules out a schedule rescue. Leave those clocks and scores alone.
Keep looking for two tag audio streams with a verified feeding
arrival. Recheck the Delaware and Azores sources, new PRs after
#431 and other releases. Apply the [existing test](buzz-slowing-plan.md)
only to untouched dates meeting its acoustic and pressure criteria.

## Can a new source be identified?

Fais et al. (2016) Table 1 includes 206a and two Norwegian whales
tagged on day 199 of 2005. I have seen the table and Figure 1,
a raster plot with a very deep northern dive. Panel A identifies
a photographed animal. Do not assume that identifies panel B.

Compare panel B to the S148M minute depths for the three northern
whales in Table 1 (196a, 199a, 199b) and 199c as a decoy. Read the
colored curve at each available horizontal pixel, masking the photo,
key and grey symbols. Match by minimizing mean absolute depth error
over 54 minutes, testing every whole-second start with full support
in the file. Use the first 27 minutes for selection, the rest for
validation. Interpolate the chart only for matching, never for the
turn test. Require at least 20 checks on each half, both errors
below 20 m and no other dive (different tag or >5 min away) within
20 m of the winning early error. Report runner-up and missing trace.
Compare with the release's buzz count in that interval as a diagnostic.
This is a source cross-check. Pixels do not resolve the 2–3 m guards.

## A different test if the audio is missing

**Exploratory, on spent dates.** I know endpoint scores and movement
on these tags. I have checked the field definitions but have not
computed the following outcome. Can a companion buzz distinguish
turns that a small net change or a net reversal can miss? In oriented
depth (positive along B's prior direction), let s, m and e be the
first, mean and next first depth in one minute. Count m−s ≥3 m and
m−e ≥10 m. Some sample must reach at least m. Thus the whale went
at least 3 m farther and came back at least 10 m by the end. This
does not establish motion in the last 15 s or rule out earlier turns.
Missing this sufficient condition does not rule out a turn.

- Verify the distinction first on all scored three-second decisions
  from the [blocks](buzz-blocks-plan.md), each time once. Use the
  mean of all available samples from t inclusive to t+60 exclusive.
  Tabulate against the original full and stricter outcomes by date.
  Check the advance and retreat directly in each positive trace.
  Do not change the proxy in response to these counts.
- In Norway use the original 621 development decisions, both directions
  of 199a/b, 182a/b and 186a/b. Keep the [level rules](buzz-level-plan.md),
  time boundaries, exposure masks, measured zero starts and completed
  cue bin on A. Its end is 60 to <120 s before t. This is an emission
  proxy. The 2019 release has no minute mean. Abstain on missing means.
- Use the original recipient and shared history logistic models
  and penalty. Add the signed difference between the preceding
  minute mean and the midpoint of its endpoints, divided by 10 m,
  to both. Positive means B made more progress early in the minute
  than a constant pace predicts. Also include the ratio of absolute
  last to previous net movement. Use the following mean for the
  outcome only. Train on the other two dates, never the test date.
  If a training set has one class, abstain for that fit.
- Reuse the fixed odds multiplier 1.5 raised to the observed buzz
  flag minus its expected probability from both histories. Lower
  log loss should favor adding the mark. Weight recipients equally
  within each date and dates equally. Require at least ten witnessed
  turns, two dates with a marked turn and both labels for training.
  With support, a nonpositive saving defeats the update. Require a
  saving ≥.01, better than B alone, positive after each date omission
  and better than 95% of the original 1,999 within-hour timing controls
  for a candidate. Otherwise inconclusive. Show changes by recipient,
  counts and errors including a miss, and challenge the score on the
  first decision in each uninterrupted travel run. Recount outcomes
  directly and verify predictions independently.

Record all limits. This cannot establish reception, hearing or a
listener response. Stop with the original field test unscored if no
new recording qualifies.

## Two checks after the first pass

The chart selected 199c, a decoy, and failed both half tests.
The Norwegian model could not forecast 186 because neither donor
date had a witnessed turn. The forecasts it could make had no
positive outcomes. I have not counted or inspected the 186 cases
under the new definition. Preserve the abstention and early results.

- To check the plot failure, independently locate the depth line
  using a second color contrast, inspect the coverage of each tag,
  and give the minimum early and full error per tag. A full-record
  match would only diagnose possible ambiguity, not replace the
  split test. Check why the 199c decoy could win.
- To keep 186 visible without fitting to that date, enumerate
  every pair of decisions on the same B going the same direction,
  at least six minutes apart with opposite A flags. Compare only
  pairs with exactly one witnessed turn. Give the marked moment
  probability .60 if both indicators (lower last/previous speed
  ratio and higher within-minute slowing) favor it, .40 when
  both favor the other moment and .50 otherwise. Multiply the
  marked odds by 1.5. Report conditional Brier errors before and
  after, the number of distinct events and the largest possible
  number of discordant pairs without reusing an endpoint. Same
  support requirements as above. This descriptive check shares
  decisions and cannot fill a missing date. Report all witnessed
  turns, including those with no eligible comparison.

## Check the two positive windows

Both witnesses are on 186b (23467 and 23603), with zero starts
in the selected 186a bins. Before inspecting the short records
around them, compare both whales against S101B and S300A. Count
A's assigned starts in the exact selected source bin and any train
already active there. Also count starts in the original reversal
window [t−180,t−120). For B check its own buzzes intersecting the
forecast minute, a rival explanation. Use S148M recording origins,
not attachment times. For both witnesses look for additional
pressure evidence from half-second S101B bins wholly within the
forecast minute. Compare their maximum advance and retreat to the
minute bound. Report missing coverage, any clock disagreement and
whether these extra depths could check the last 15 s. Do not infer
silence, interpolate gaps or change any labels. These are retrospective
checks on selected events.

Both minutes contain multiple starts on B. To guard against a
selected anecdote, count all 186b comparison minutes with any
and with multiple own starts. Also check the unmarked comparison
pool matched on B's direction, report missing flags, and locate
the strongest observed short-bin retreat within each positive
minute. Keep these simultaneous labels out of every forecast.

## Record of decisions

[Plan](https://github.com/lazarevtill/whales2human/commit/7d097840779577f5e81ef85980d6571bd7531aaf)
· [Chart reader](https://github.com/lazarevtill/whales2human/commit/7d93375c1b82d532e1c3853360b6fb1f1a6db1a4)
· [First comparison](https://github.com/lazarevtill/whales2human/commit/5f4e80a525c121530d7f2ee5e7a503849c486447)
· [Unfitted check plan](https://github.com/lazarevtill/whales2human/commit/c5b048e24d48eb399c9cc69f8d317197c7675e57)
· [Comparisons](https://github.com/lazarevtill/whales2human/commit/7ab03c8047a46c4dbb9166d258cfa52334429a5c)
· [Check the two cases](https://github.com/lazarevtill/whales2human/commit/45c494d477b583ab8a68283d276fab367fb3d015)
· [Independent implementation](https://github.com/lazarevtill/whales2human/commit/6e56903d7f86d5a7d9c6f9cf75fd3f90b8cb2b29)
· [Own-start denominator](https://github.com/lazarevtill/whales2human/commit/010de53699f99d9c2bb67d0518e42bec041f872b)
· [Results](../theories/failed/buzz-mean.md).

No qualifying arrival. The mean rule caught 27 of 173 turns and
missed the rest on the prior continuous records. The two Norwegian
positives were both on 186b. A date-held-out fit must abstain on that
date. On the remaining 376, loss rose .004612 to .004642. The
conditional comparison lost .2550 to .3623 on 12 pairs sharing two
events. Inconclusive. Stop without relaxing the support requirements.

The [independent code](buzz_mean_check.py) matches forward from the
other whale's boundary, rearranges the depth inequalities and solves
the score equations separately. The same S148M means supply both
calculations. The 621 joins, two events and 376 sets of probabilities
and log losses agree to 1e−8 or better. An independent CSV read with
times rounded to integer milliseconds agrees on both zero-start
windows, both own counts and the deepest half-second bins. The
two acoustic tables are partly derived from the same observations.

[Chart check](buzz_profile.py). The calibrated image had three blank
columns of 1,793. The 199c decoy fits part of the initial descent
better than any of the three candidates but is 311 m off on average
during validation. Another 199c start at 18808 s gives early error
56.518 m. Best full-window errors for 196a, 199a, 199b and 199c
are 762.175, 322.518, 85.057 and 164.671 m. The photograph of 199b
cannot establish the trace's identity. A separate read with pypdf,
channel spread above 72 instead of 50, pixel means instead of medians
and minute windows grouped by second again selected 199c, at 6747 s
rather than 6749 s, with errors 27.934 and 334.457 m. Reject both.
Neither search tests times missing from the minute archive.

The first clean replay stopped at the PDF checksum. Three downloads
had different creation timestamps, identical article text and
identical Figure 1 JPEGs. The [replay fix](https://github.com/lazarevtill/whales2human/commit/24b0c066373324db4725998919f3a49d23ac51bc)
checks the extracted image bytes before measuring the plot. Both
hashes are in [S300M](../SOURCES.md#s300m-deep-dive-and-minute-means).

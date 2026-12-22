# Does a faster feeding buzz predict a short pause on another tag?

@alex-karo · 2026-12-20 · exploratory · extension of
[T02](../theories/current/shared-rhythm.md) and [F01](../theories/failed/rapid-invitation.md).
Same deployments as [#101](https://github.com/DenisSergeevitch/whales2human/pull/101),
[#119](https://github.com/DenisSergeevitch/whales2human/pull/119),
[#121](https://github.com/DenisSergeevitch/whales2human/pull/121),
[#123](https://github.com/DenisSergeevitch/whales2human/pull/123) and
[#127](https://github.com/DenisSergeevitch/whales2human/pull/127).
A pause can end with ordinary clicks well before the next buzz.
I saw their reports, table definitions, the paper's summaries, tag times
and five example rows from unused 196a. No aligned pause outcomes seen.

At B's marked buzz start, predict a recorded pause **under 2 seconds**
after this buzz. A is another tag wearer. If A's peak half-second
click rate rose from its previous buzz, raise the probability by .05.
Lower it by .05 for a fall. No change for ties. Clip to [0,1].
The hypothesis is that both whales keep searching with little delay
during an intense pursuit period. Shared prey, depth and dive phase
could explain this. B may already be active. This cannot predict onset
or show B heard A. Two seconds separates brief and longer pauses in
the published group summaries. Five points is a fixed small update.

## Freeze the sample

Use [Isojunno and Miller (2018)](https://doi.org/10.3389/fevo.2018.00200),
Data Sheet 1 ZIP SHA-256
`2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`,
btab CSV only, definitions in supplementary Table 2. Add sfromtot
to UTC attachment, then duration. Round times to ms. Keep both
directions and midnight crossings together.

- Fit on July 18 2005 only, sw05_199a/b/c at 13:05:47, 14:43:15,
  16:57:12 ([Teloni et al. Table 1](https://doi.org/10.1016/j.jembe.2007.10.010)).
  Use all available audited histories on this group.
- Score July 1 and 5 2017 once together after code freeze.
  sw17_182a/b at 17:00:35 and 17:17:16, sw17_186a/b at 17:03:51
  and 23:08:53 ([Lam et al. Tables 3.7–8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
  Follow #127 to avoid tagging and experimental runs. Require the four
  buzzes and B's 2 s follow-up in one UTC interval, end exclusive.
  July 1 group 17:36–22:18, 22:58:01–00:54, 01:34:01–03:28,
  04:08:19–05:39. July 5 group 23:40–04:12, 04:52:01–08:32,
  09:12:01–10:33. Intervals can include carryover.
- One case per B start. Take the latest other end 30–600 s earlier
  (lexically first tag on ties). Require the immediately prior mark
  on each tag with end-to-start gap in (0,600] s. Never replace a
  failed mark. Require positive durations and rates on both A marks
  and prior B, finite model fields and a nonnegative recorded B pause
  on both B marks. Prior pause must finish by B start. Use all timed
  audits, including unclassified marks. No missing value means silence.
  Flag pauses extending past the next marked start. Drop these as
  ambiguous. Exclude possible copies where the two tags have starts
  and ends within 1 s of each other among the four marks.
  Audit boundaries are assumed known retrospectively.

## Score and challenge

Fit two linear probability models by ridge regression (summed squared
errors, penalty 10, unpenalized intercept, training population SD scaling,
constant columns to zero). Clip each model before updating.

- H uses prior B short pause, log(1 + pause), peak rate, log duration,
  mean depth and its square, mean vertical speed, RMS body acceleration
  and log(1 + gap since previous end). C adds A's latest log duration,
  mean depth, vertical speed, RMS acceleration, absolute depth difference
  from prior B and log(1 + age of A end). F updates C as above.
- Compare mean squared probability error (Brier), equal cases per B
  then equal wearers per group. Require ≥20 scores, ≥5 per B and
  both outcomes per test group. Below that, inconclusive. With support,
  retire if F fails to save .002 vs C or fails to beat H on either day.
  Otherwise require positive gains over C after dropping any one UTC
  hour or A buzz, shifting A by ±10 s, and restricting to prior B
  pauses finished before A started. Check the opposite sign.
- Rotate rate-change signs among distinct used A buzzes in time order
  within each tag, keeping repeat uses together. Enumerate all offset
  pairs including zero. Require ≤5% at least as good per test day
  and a win over the opposite sign. Failed guards alone mean inconclusive.
  These are sensitivity tests on two reused groups. No population claim.

Run `python3 -I experiments/buzz_pause.py feed.zip --details` for training.
Add `--test` for both 2017 groups. Report exclusions, source keys,
probabilities, outcomes, errors, group losses and checks. Independently
rebuild cases and scores. Preserve failed versions and changes here.

## T-153 after training, before the two 2017 groups

[PR #153](https://github.com/DenisSergeevitch/whales2human/pull/153).
At 1afec21 the 2005 fit had 31 short pauses in 251 cases.
H .10795371, C .10607831, F .11020678, opposite .10580040.
Keep the original forecast. Could the loss just reflect too large
an update? Add a hindsight bound on each group. Give the rule the
best possible common step from 0 to 1 after seeing all outcomes on
that group, with the original sign and clipping. Test each point
where any probability clips and each intervening quadratic minimum.
This is a diagnostic only. Never transfer that step or use it to
replace the planned decision. Also report how often the forecast
changes the predicted class at .5 to distinguish probability changes
from decisions. The two test groups have yet to be scored.

## After both 2017 scores, before further controls

At bc56d83, C → F was .49743162 → .48676369 on 60 and
.56897187 → .54753697 on 71. The rotation counts were 9/196
and 141/240. Thus the original decision is **inconclusive**.
These dates are used. Short pauses were much more common than in
training. Of 449 sub-two-second records across the four entire 2017
tag files, 447 were zero. A constant .50 probability costs .25,
already lower than either model on both groups.

Use the same cases for three diagnostic checks, without changing
the rule or verdict. First remove the sign information by raising
every C by .05 with clipping. Then replace C with .75 if the
previous B pause was short and .25 otherwise. Apply the same signed
step to that history forecast. Finally count exact zeros and show
the gain if zero outcomes are unresolved and set aside. That subset
uses outcome information and cannot validate the forecast. Compare
with the 2005 fit first. These checks cannot identify the cause of
the change in recorded pauses.

## Clock correction after review, 2026-12-21

The [review](https://github.com/DenisSergeevitch/whales2human/pull/153#pullrequestreview-6431673356)
identified a cue that finished after the forecast. We used attachment
labels as the origin of elapsed recording time. Follow
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and the [seven-tag audit](../theories/failed/search-time.md).
Use recording starts in UTC. Subtract two hours from all three 199
labels, subtract 282 s from 182a and add 5 s to 186b. Leave 182b
and 186a unchanged. Keep all UTC windows, features, controls and
decision criteria fixed. Select again from all marks, repeat the fit
and every check, and inspect 182b_29 against 182a_31 and 182a_32.
These outcomes are known. This is an exploratory correction.
The [original report](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/theories/current/buzz-pause.md)
preserves all earlier scores.

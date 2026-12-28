# T01 · Four warnings for the same return to shallow water

27 December 2026 · @ormeilu with Codex · [#3714](https://github.com/DenisSergeevitch/whales2human/pull/3714)
· [Plan](../../experiments/ascent-clock/plan.md) · [Replay](../../experiments/README.md#time-to-the-top-metre)

**Retire the five-second adjustment.** When tag A was rising and tag B
was deeper, we predicted that B would reach the top metre five seconds
sooner if the second gap between clicks was shorter than the first.
Mean absolute error rose from **3.01 to 4.82 s**. B's motion alone
scored 2.83 s. All 15 predictions followed by a visit led to just
**three visits on one tag on one day**. The forecast failed here.
We cannot tell whether the animals responded.

[The movement guide](../current/listener-summary.md) asks what the other
animal was already doing. [T-1955](rise-duration.md) timed the end of a
rise, which can occur at depth. [T01](../current/external-prefix-surfacing.md)
forecast a visit within 30 seconds from five clicks. We timed the wait
from a three-click opening recorded on both tags, allowing B to pause
or reverse. [#3408](https://github.com/DenisSergeevitch/whales2human/pull/3408)
found prior ascent in a different comparison on the same March 31 record.

## What was known by the third click?

Use two copies of a marked coda. A's row credits its wearer, B's
credits another whale. Read the gap order on B. Wait 0.5 s after
B's third click to allow for alignment. The baseline uses each tag's
depth, vertical speed and change in speed strictly before click three,
with an earlier cutoff on A if needed. Both trajectories can reflect
shared dive phase. The [fixed projection](../../experiments/ascent-clock/plan.md#decision-and-controls)
gives B most of the weight. These are simple extrapolations. We did
not fit or tune them.

Following [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706),
check for movement before the cue was complete. In **16/24** cases
B's upward velocity had increased by at least 0.05 m/s between
adjacent five-second windows at some tick in the five seconds before
the first mark. That includes 11/15 shortening cases. Zero first
crossed the threshold between marks one and three or during the wait.
This flag can include a slowing descent. Pressure noise or an earlier
change can escape it.

Among the eight remaining cases, error fell from 3.464 to 2.995 s.
B alone scored 2.932. All four shortened prefixes here (B lines
2526, 2542, 2543, 2544, counting the header) preceded **the same
090b visit at 31636.9 s**. The first of those four also had another
marked start nearby. Removing that visit leaves three unflagged
forecasts, none with a shorter second gap. For a miss in the main
test see B line 2510. History predicted 13.58 s and the adjustment
8.58 s. The observed wait was 12.83 s.

## Errors in seconds

Mean absolute error within date, then equal date weight. Gain is
paired error minus adjusted error. Visits require ten consecutive
10 Hz pressure samples ≤1 m beginning strictly after issue. Nine
windows reached the 120 s cap without a visit. None ended early or
lacked follow-up. A visit measures pressure only. File ends never count as returns.

| Comparison | Issues | Shortened | Visits / distinct starts | Paired | Adjusted | Gain |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 · 119b | 5 | 3 | 0 / 0 | 0 | 3 | −3 |
| 2015-03-31 · 090b | 19 | 12 | 15 / 3 | 6.017 | 6.644 | −0.627 |
| Both dates | 24 | 15 | 15 / 3 | 3.008 | 4.822 | −1.814 |
| Issues ≥120 s apart per B | 5 | 4 | 2 / 2 | 5.081 | 8.206 | −3.125 |
| No competing start | 17 | 10 | 10 / 3 | 2.176 | 3.964 | −1.788 |
| Shift pressure −0.5 s | 25 | 16 | 16 / 4 | 4.754 | 6.425 | −1.670 |
| Shift pressure +0.5 s | 27 | 17 | 16 / 4 | 3.151 | 4.893 | −1.742 |

The update helped five, hurt ten and left nine unchanged. Visits on
090b at 11737.4, 27925.4 and 31636.9 s recur 2, 4 and 9 times.
A visit followed 9/15 shortened openings and 6/9 other openings.
Always subtracting five scored 5.690 s, subtracting only for the
opposite class 3.877 s. All 24 still exceeded 1 m at the last raw
sample before issue. The ten-second travel check increased error
**before** the coda (0.544 to 0.598 m) and more **after** it
(0.541 to 0.693 m). No evidence of a new advantage after the cue.

Each single-date deletion leaves the other date's loss above.
Even two independent favorable signs would give only 1/4 one-sided.
Fifteen visits by issue cannot supply fifteen independent trials.
The two dates with both classes barely meet the primary support
requirement. Spacing and the unflagged subset each leave only one
date with both classes. Neither resolves a small response.

## Audit trail

* **Inputs.** Dominica Sperm Whale Project via [Assayag et al.
  S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 and [Jacobs
  et al. S06](../../SOURCES.md#s06-depth-and-posture) v2. Same spent
  dates across S01, repeats and other tags. No holdout. Of 1,304 rows
  on eight tags, 497 credited the wearer, including 102 views with
  competing wearer credits, excluded. Of 807 outside rows, four failed
  the gap floor, 365 lacked a partner and 260 matched the wrong role.
  All 178 unique links (102 shortening) occur in [the full-call
  register](../../tools/coda-pairs.md). Its matches were never predictors.
* **Pressure.** Eight 119 histories touched its known fault, nine links
  failed the shallow screen, 130 lacked rising A and seven lacked deeper B.
  The four dates in plan order gave 27 → 5, 9 → 0, 87 → 19 and 55 → 0
  links to issues. All 55 on April 1 failed the A rise screen. Both
  shifts add B line 2436. The later shift also adds 2325 and 2327.
  At −0.5 s the first flag on 2510 moves inside the prefix. These are
  stresses on timing assumptions, not calibrated error bounds.
* **[Post hoc checks](../../experiments/ascent-clock/checks.md).**
  Requiring both rising left 21 issues (2.845 to 4.717 s). No A cap
  preceded the control. Checking individual competing clicks instead of
  starts left the same 17 cases, with one close collision on excluded
  A lines 2127 and 2126. Combining this screen with no acceleration
  flag gave 1.701 to 1.570 s on seven cases. All three adjusted cases
  still shared one visit. Unflagged gains at the two shifts were
  0.397 and 0.592 s, below the planned one-second gain.
* **Verification.** Codex wrote the plan, scorer and a separate local
  recount. Matching with rational timestamps, scalar pressure sums and
  direct ten-sample searches recovered 178 links and all 24 + 25 + 27
  forecasts, flags, travel residuals and outcomes within 1e−8. The scorer
  repeats decisions with truncated histories and checks synthetic
  acceleration, missing data and visits at both time boundaries.

The retrospective [wearer labels](../current/caller-audio.md) can track
loudness. Matching prefixes do not independently establish a source,
direct arrival, audibility or attachment. Unlisted calls, echoes and
masking remain possible. A decisive test needs independent paired dates
with verified arrivals and attachment, both rhythms at comparable
depths, B motion and dive phases, and just one forecast per return.

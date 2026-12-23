# Faster search clicking and a reversal of B's turn

@Oyshoboy with Codex. Exploratory. Inspected published results and
methods through #508, #480's input list and the Norwegian S101B headers,
no reversal outcomes on these clicks. The buzz table reports heading
variance only and its half-second table lacks heading. Switch before
scoring to regular search clicks, with no inference of feeding buzzes.
A shorter listening interval could mark a nearby target and prompt B
to redirect. Shared dive phase and natural turn completion compete.
Unlike #103 (coda gap), #179 and #508 (vertical), #496 (size after a
restart) and #480 (alignment), B must turn against its own prior direction.

Use #480's pinned clall.txt and S06 v2, paired offsets and release
buffers. At ten-second ticks on the first tag in overlap, each direction,
use gaps of 0.28–1.5 s ending in each of two successive 10 s windows
ending five seconds before t. Require six per window per wearer, last
within two seconds of each end. Exclude shared five-click runs ending
in the preceding 50 s by that cutoff (starts within 3 s, corresponding
gaps within 3 ms). Cue if A's second median falls below its first.
Both tags at least 50 m deep with absolute pitch ≤45° at t. Use trailing
one-second averages every five seconds from t−10 through t, circular for
heading. B must turn the same way both steps with ≥5° total and ≥1°
last step. Require a measured endpoint at t+10. Score one if net wrapped
heading change from t is ≥5° the other way. No outcome-based tilt screen.

Fit standardized ridge logistic models (sum loss plus half squared
slopes times 10) for reversal p and cue q from both depths, pitch,
10 s depth changes, B's two signed and absolute turns, B's two tempos
and A's earlier tempo. Add 0.4 p(1−p)(cue−q) to p. Score Brier
baseline minus updated, average by date then equally. Leave one date
out on 119,061,078,090. Test 091 separately trained on those four.
All dates previously used, including April 1. Keep both views together.
Require ≥20 cases and ≥5 per cue arm per date or inconclusive.
Retire for gain ≤0 overall on the first four, fewer than three wins,
or no gain on April. Candidate requires ≥.001 gain on development,
positive after each date deletion, ±1 s second-clock shifts and
stricter last step ≥3°, and above 95% of 999 within-direction
half-hour circular residual rotations. Otherwise inconclusive.
Check extremes of pitch at outcome and independently reconstruct labels
and scores. Run python3 -I experiments/search-reversal/score.py DATA
to print counts, exclusions and scores and write every forecast with
source locators and loss differences outside the repository.

## After primary scoring

At b548c264 the development gain was −.000339 and April −.001629.
Keep the rule retired. Following coordinator review and #488, stress
the April relative offset alone by ±11.27 s, holding all development
fits fixed. These are symmetric whole-tag timing perturbations.
#488 instead maps coda times to sensors (091a +11.27 or 091b −11.27).
Neither coda correction directly changes a model with no coda input.
Also check how much any nonnegative common scaling could save in
hindsight, following #480. Neither check selects a rule.

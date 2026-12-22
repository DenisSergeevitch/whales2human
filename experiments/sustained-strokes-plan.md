# Does a new feeding buzz predict two minutes of increased stroking?

@SeiOkami with OpenAI Codex · 2026-12-22 · [T01](../theories/current/partner-fluke.md)
· exploratory, before counting this outcome

[T-495](../theories/current/stroke-high.md) tested a single new high.
One extra detection near a minute boundary can make one count high
and the next low. A sustained increase should cross a recent typical
level in **both** minutes. Shared foraging phase and an increase already
underway on B could predict this without a signal. Test whether a fresh
feeding buzz attributed to A still raises that probability.

## Material and split

Use Wensveen et al. and the 3S-2019-OPS team's
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) mtab and baseline
mask at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Inspected schema, identifiers, coverage, parent results, [T-414](../theories/failed/stroke-reversal.md)
and [T-695](../theories/failed/stroke-share.md). All encounters are
spent. No fresh holdout or new reservation. Fit on three groups and
predict the fourth, keeping both directions, all views and overnight
continuations together. Each listed tag is sw19_ followed by its suffix.
Intervals are first and last row starts in UTC, truncated to minutes.

| Group | Tag | 2019 coverage | Use |
| --- | --- | --- | --- |
| 241 | 241a | Aug 29 08:33 – Aug 30 07:58 | A and B |
| 241 | 241b | Aug 29 09:43 – Aug 30 06:36 | A and B |
| 244 | 244a | Sep 1 19:20 – Sep 3 05:54 | A and B |
| 244 | 245a | Sep 2 19:23 – Sep 3 08:15 | A and B |
| 255 | 255b | Sep 12 07:11 – Sep 13 00:49 | A and B |
| 255 | 255c | Sep 12 08:04 – Sep 12 16:15 | A and B |
| 259 | 259a | Sep 16 09:25 – 15:27 | A and B |
| 259 | 259b | Sep 16 10:28 – Sep 17 08:59 | A and B |

No partial dates. Exclude all other tags including 254a/255d, 253
and [double devices](../theories/failed/two-tags.md) 248 and 250.
Use field assignments from [S164F](../SOURCES.md#s164f-double-deployments)
via that audit and [T-401](../theories/failed/norway-pair-separation.md).
Only 241 has evidence of prolonged proximity. Wearer buzz marks were
assigned from audio independently of this pairing. No raw audio or
continuous attachment check here. Direct arrivals, echoes, competing
sources, delay, drift, range and hearing are unresolved. Test recorded
behavior on separate tags only.

## Frozen rule

At B's minute boundary t, take A's latest boundary u at least 30 s
earlier (lag <90 s). Use the first depth at each boundary and five
preceding full minutes per tag. Require 60 s grids, baseline mask
and finite depth throughout, finite prior fluken and binary BUZZ_pres.
Require B depth ≥100 m. A's two minutes just before [u−60,u) must
both have explicit zero starts. X is the flag in [u−60,u). Zero
allows ongoing sounds. Exclude B if its last count already exceeds
the median m of its last three. Forecast Y=1 if **each** B count in
[t,t+60) and [t+60,t+120) exceeds m, else 0. After issue exclude
missing counts or a second minute outside baseline, by X. Also tally
first-minute rises and how many fail to persist.

Use [T-495's logistic fits](stroke_high.py), replacing the three-minute
maximum by the median for both animals. H uses B's five counts, median,
depth at t, last two signed minute depth changes, five-minute change,
last buzz flag and five-minute mean flag. C adds A's corresponding ten
movement features at u, oldest two flags, A minus B depth, absolute gap
and lag. Fit q=P(X=1) with C inputs. Training rows equally weighted,
training population z scores, intercept free, penalty 5 times sum of
squared slopes on summed negative log likelihood. F adds
log(1.5) × (X−q) to C log odds. Also check the opposite and the
best possible single nonnegative weight in hindsight by convex loss.

Average log loss in nats within group then equally over four groups.
Require ≥50 starts overall and ≥3 groups including 241 each with
≥5 starts, ≥10 comparisons and ≥5 outcomes positive. Otherwise
inconclusive. With support retire F if it saves <1% against either
H or C, wins against C on <3 groups or fails to improve 241.
For a candidate also require positive C−F after dropping any one
group (fixed predictions), on B's nonrising last counts, and at
both ±20 s shifts of the first-listed device in each pair (other
training groups fixed). Rotate X−q within direction and UTC hour,
1,999 draws including possible identity, seed 241, require add-one
upper tail ≤.05. Otherwise inconclusive. Report all pair resampling
means' central 95%, descriptive only.

Compare the same two-minute rise ending at the last B boundary at or
before the start of A's cue bin, with its own prior three and eligibility
on last count. Report earlier rates by X. An earlier contrast as large
as a positive later one blocks a response interpretation. Mask later
measurements and verify decisions. Independently rebuild primary
counts and scores from the source. Report exclusions and every miss.

Run `python -I experiments/sustained_strokes.py /path/to/Supplementary_data.Rdata --cases`.

## Diagnostics added after the verdict

At 5b06ee9d6, 20/95 versus 181/1,048. Mean H, C and F losses were
.432792, .436452 and .433883. F lost to C on 241 and 255, and the
−20 s comparison reversed even the mean saving. Retire F. No further
fitting or new predictions. Two descriptive checks on these same cases
will help interpret the raw contrast and dependence.

* Use only windows eligible for the earlier comparison to put earlier
  and later rates side by side on identical cases. Count gains and
  losses of the two-minute event within each X class.
* Keep the first scored decision per B, then the next at least nine
  minutes later, repeating in order. This separates the five-minute
  histories through two-minute follow-up even allowing for A's lag.
  Check the fixed scores. The two directions still share an encounter.

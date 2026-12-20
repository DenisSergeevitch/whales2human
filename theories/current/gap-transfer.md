# All four April improvements survived every reassignment of the cues

[T-387](https://github.com/DenisSergeevitch/whales2human/pull/387) · @TeaOwl with Codex
· [Plan](../../experiments/gap-transfer-plan.md) · [Replay](../../experiments/README.md#t-387-third-gap-transfer)

**Transfer inconclusive.** We required 30 updates and at least five
on each date. We got 61, but only four on April 12. All four improved.
Every one of the 24 ways to assign those four cues also improved all
four forecasts. On May 23 no common timing margin and blend weight
in the tested family could lower that date's error.

The original [#384](https://github.com/DenisSergeevitch/whales2human/pull/384)
rule failed on seven development dates. This exploratory transfer
keeps its prediction and trains on those dates only. These three
other recordings have been studied for other endpoints, including
the [third click](../failed/third-click.md). Here we forecast the
gap **from click three to click four**. We exclude the birth record
because [#159](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test)
showed a timing-only reconstruction of its labels.

## Forecast on the receiving tag

B is the annotated wearer. A is the latest nonfocal start strictly
before B within three seconds in the same recording segment. This
label can pool callers. At B3 use the first two B gaps to find 25
training rows by summed absolute differences, breaking ties by CSV
row. Base predicts the median third gap. The training pool has 849
rows on 106a, 114b, 119b, 061b, 078a, 085a and 090a from Assayag
et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment). No later
S01 dates. No training on transfer outcomes.

If A4 has reached the recorder at least 20 ms before B3, divide A's
third gap by its opening two-gap mean. Clip the ratio to [0.25, 2]
and multiply by B's opening mean. Move a quarter from base toward
this estimate. Otherwise keep base. Cap targets and forecasts at
500 ms. The historical control instead uses the median clipped ratio
of the same training neighbors. A shared repertoire could determine
both rhythms. Rotation averages errors over every nonzero circular
shift of the usable ratios within recording, leaving singletons fixed.

Use one clock per recording, assuming the annotated prefix can be
recognized by B3. Reject ambiguous A selections without substitution.
Discard a B prefix matching another focal tag that day within 2 ms
on each of its first two gaps. Screen B through B3 and A through A4
for clicks from a different row within 2 ms by decision. A failed
A prefix keeps base. No verification of direct paths, echoes, identity
or perception. Conditioning on a marked B4 restricts the forecast
to annotated continuations. Unmarked gaps cannot establish silence.

## Three dates and one alternate view

For April use S19A sw103a. For May use Gubnitsky et al.'s
[S04](../../SOURCES.md#s04-may-recordings) first worksheets.
Of 27 launch files omit sw140b/27 and sw143a/8 (116 rows with
assignment concerns) and eight more without complete binary labels
(243 rows). Keep 140a as a separate view of May 20. It screens
disputed credit and replaces 140b in a sensitivity check only.

| Date and tag | Rows | Focal B | Disputed | B collision | No A | Forecasts | Late A4 | Updates | Distinct A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| April 12 2016 · 103a |134|47|0|0|35|12|8|4|4|
| May 20 2018 · 140b |171|92|3|1|47|41|6|35|34|
| May 23 2018 · 143a |140|97|0|0|73|24|2|22|22|
| Alternate 140a |88|39|2|0|26|11|0|11|11|

No other exclusions, missing fourth targets or competing A prefixes
among otherwise usable trials. All 16 primary late A4s arrived after
B3. The 20 ms guard alone removed none. One A informed two updates
on 140b. Two April updates and one May 23 update had no rotation
partner in their recording.

Mean absolute errors in milliseconds include unchanged forecasts.

| Tag | Updates better / worse | Base | With A | Historical | Rotated |
|---|---:|---:|---:|---:|---:|
| 103a |4 / 0|130.456|116.270|130.235|116.277|
| 140b |14 / 21|37.128|39.507|36.488|37.885|
| 143a |5 / 17|25.624|51.033|25.366|51.341|
| Equal dates |23 / 38|64.403|68.937|64.030|68.501|
| Alternate 140a |4 / 7|19.011|22.841|18.947|23.273|

In April row 3173 following 3172, base predicted 223.042 ms against
a capped 500 ms. The cue reduced the miss by 81.139 ms. At
sw143a_Coda_7 row 41, following row 40 in time, the observed gap
was 106.712 ms. The cue increased error from 74.388 to 131.013 ms.

Dropping one date gave savings over base from −13.894 to +5.904 ms.
Dropping May 23 gave the sole positive saving, still losing to
rotation (77.888 vs 77.081). This shows date sensitivity on only three
recordings. Removing one target collision gave 64.937 vs 60.834 ms.
Replacing 140b gave 63.381 vs 58.364 ms. At 0, 50, 100 and 200 ms
margins there were 61, 60, 55 and 53 updates with errors 68.937,
68.982, 69.163 and 68.563 ms, all above 64.403.

## A bound for all three dates

For a common nonnegative guard and weight in [0,1], the largest
possible minimum saving was **zero**. The guard selects one of 62
sets ordered by A4 lead. Within each set the forecast is linear
until capped. Each absolute error changes slope only at the target
or cap. Check the 21 distinct weight candidates including endpoints
across sets. Between adjacent candidates the lowest date gain
can also peak at a crossing of two date gains. We checked those
intersections with rational arithmetic.

Even allowing different settings on each date, the maximum savings
were 50.633, 0.538 and 0 ms respectively. This independently explains
the zero common bound. The largest equal-date mean saving was
0.769 ms at weight 0.09969 and margin 1073.367 ms. These are
hindsight bounds on this sample with training fixed. They leave
the sparse transfer decision unchanged.

## Does the particular cue matter?

After scoring we reassigned the four April ratios across all four
update slots on the date. Seven assignments matched or beat actual
error. Errors ranged from 116.193 to 116.535 ms, including all
eight unchanged forecasts. These are diagnostics across segments,
not independent trials or a test of random caller assignment.

| Replacement in the same update slots | April 12 | May 20 | May 23 |
|---|---:|---:|---:|
| Average error over all other same-date ratios |116.378|35.904|49.579|
| B opening mean alone (ratio one) |117.961|44.000|60.779|

The April improvement could largely reflect a general correction
toward longer intervals. A decisive transfer needs new dates with
many distinctly localized senders and multiple comparable openings
within each segment. Keep the exact assignment control and separate
a generic pace correction from any benefit tied to the actual A.

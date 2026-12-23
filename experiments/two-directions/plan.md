# Two competing directions, a third search rhythm

@Nafarion with OpenAI Codex · exploratory · 23 December 2026

Can the *difference* between two recent changes in search-click
interval predict a third track's next change in a different ocean?
The sources are tracks at a receiver. There is no identified
speaker or addressee. A smaller angular difference need not mean
a shorter distance. Explanations include shared activity, residual
echoes, source swaps, a detector selecting a regular future,
or a few heavily weighted clips. No claim about social codas.

## What we knew at first public commit

All the original scores are known. These local plans preserve the
order of the work but were never public preregistrations.

1. [Atlantic data](ade/data.md), [original plan](ade/plan.md),
   [rules](ade/rules.md) and [support](ade/resolution.md).
   1,046 observed outcomes among 1,471 triples from eight groups
   with usable targets. The full directional correction lost.
2. [Transfer](pacific/plan.md), [sources](pacific/sources.md),
   [support](pacific/resolution.md) and [post hoc audit](pacific/audit.md).
   137 outcomes from four Hawaiian dates. Error increased on all
   four when adding the difference to the portable scene model.
   Using different track screening during training reversed the
   comparison on all four, still losing on average to persistence.
3. We have also seen leave-group-out and row-weighted diagnostics.
   Dropping one group containing just one observed forecast changes
   the sign of the main slope. The new stress test below asks how
   much the entire result varies with training group composition.

[Pair following in Hawaii](https://github.com/DenisSergeevitch/whales2human/pull/1171)
uses these same four dates (including its development date)
and [synchrony in ADEON](https://github.com/DenisSergeevitch/whales2human/pull/1255)
uses the same archive. We need a win over own history and *both*
neighbours together on the same targets to favour selective following.
See also [#1728](https://github.com/DenisSergeevitch/whales2human/pull/1728)
for mixtures, [#1858](https://github.com/DenisSergeevitch/whales2human/pull/1858)
for attribution and [#1877](https://github.com/DenisSergeevitch/whales2human/pull/1877)
for track loss. Every recording is reused. No held audio.

## Reconstruction details for these plans

Use the three pinned tables in [#1857](https://github.com/yesetsissenov/whales2human/tree/c40e0cf23139af78eca6f34fe0b5c036086f491b/experiments/adeon-trains).
The hash-identified detections are the starting data. Rebuild
with [acoustic.detect](../adeon-onsets/acoustic.py) at 16 kHz,
retain delay vector norms strictly between 4.6 and 5.9,
column 5 ≤.2 and column 6 ≥.45 (zero based). If a retained
detection in the previous <25 ms is within 8° inclusive,
discard the new one. Store seconds, 20 log10(column 7), columns
8–9 and the normalized three-vector. Verify every event matrix
against the published SHA-256 before analysis.

For each click in time order, expire chains after >12 s, take
the closest direction strictly inside 6.5° (first tie), update
by normalizing .85 old plus .15 new. Otherwise start a chain.
Keep ≥18 clicks, median column 8 ≥6. Remove repeats ≤30 ms
after the original predecessor. Match chains to the catalogue
by start then end. Only echo=no in the original. For the alternative
use all chains, ordered by first index, with count and spectrum
screened through the past only after repeat removal. Two good
windows require at least 22 past clicks. Both versions retain
the same full-file selection. Detection is retrospective on both
coasts. The local .25 s frame allowance is not an established
latency from raw sound.

Group IDs denote first dates in the metadata chain. Primary groups
BLE 2018-11-24, 11-29, 2019-04-06, 06-16, 06-29, 10-03,
10-28, 2020-06-04. Alternative screening also supplies BLE
2019-02-08, 2020-10-24 and SAV 2020-05-03. Only dev files.
Grade on 2017-07-16, 07-31, 09-18, 10-28 with no fitting to them.
All Hawaiian dates precede the Atlantic sample. This is transfer
between recordings, not calendar forecasting.

For Hawaii divide the two rows by 100000 and 10000 for s and ms.
Use [follow](../beat_pace.py) before the 30 ms rule. In (delay,
rate) coordinates initialize at (measurement,0), covariance
diag(.02²,.02²). For elapsed h≤12 s, constant-rate Kalman step
with process covariance .08² times [[h³/3,h²/2],[h²/2,h]].
Minimize absolute innovation divided by min(.25,4√(predicted
delay variance + .02²)) strictly below one. First active tie.
Scalar measurement variance .02². If no match, start a track.
Keep ≥18 original clicks. Apply the local transfer plan.
The [mixture rule](../beat_pace_posthoc.py) includes lower and
excludes upper time endpoint at ±1 ms, delay error <.1 ms,
exclusive matches only, shifts 13/17/21/25 minutes. The echo
check examines offsets −25 through +25 intervals, demanding
≥10 of 12 successive errors strictly below 1.5 ms. All past
lag-band checks use inclusive ±3 s and inclusive 5 ms width.
Do not combine files across recording boundaries. Check how many
scored histories straddle discontinuities in the released file clock.

## Additional diagnostic fixed before computing it

For each Atlantic selection, enumerate **all** compositions of G
draws with replacement from its G training groups. Assign
multiplicities m probability G! / (G^G product(m!)). A row in
group g gets weight N m_g / (G n_g), N the original number
of training examples and n_g that group's original support.
Keep total weight fixed at N so that ridge penalty 10 is comparable.
Recompute means, scales, both portable fits and directional
slope for every composition. Never retrain on Hawaii. Score all
137 original test forecasts, mean absolute error equally by date.
Show weighted 2.5, 50 and 97.5 percentiles (first cumulative
probability reaching the cut) for slope and gain over the scene.
Report mass with positive slope, positive gain, wins on all four
dates, and their conjunction with beating both persistence and
own history on average. Strict wins with tolerance 1e−12.
Compare results with and without the smallest training group
(lexicographic first if tied). Check the unresampled and selected
resampled fits by direct weighted least squares. This describes
sensitivity on these particular recordings, with no new decision
threshold, inference of significance or extra independent samples.

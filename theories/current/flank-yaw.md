# T-3747 · How little recorder drift could change a two-track forecast?

**A change just over 0.4° per minute can make a difference if we pick
the recorder's motion separately for each file after seeing the answers.**
On 85 measured directions, giving a neighbour's change of click pace a
vote made the forecast worse. A common error of up to 0.5° per minute
within each recording permits enough sign changes to clear the target.
No simultaneous ship measurement in these tables tells us whether to
change even one sign.

@ormeilu with OpenAI Codex · [#3747](https://github.com/DenisSergeevitch/whales2human/pull/3747)
· 27 December 2026 · [Movement and hunting](listener-summary.md)
· [Plan](../../experiments/flank-yaw/plan.md) · [Replay](#replay).
Exploratory audit on spent dates. The local plan (4f9470167c) and
implementation note (7887a093da) preceded scoring. The first run preceded
the draft.

## What changes when both tracks have the same error?

In [#3419](https://github.com/DenisSergeevitch/whales2human/pull/3419)
@djsaijr used B's previous drift and the projected drift of a neighbour A
to predict whether B's bearing would increase between 90 and 150 seconds
after issue. Faster clicks from A raised the probability of drift towards
A's side. We fixed those two forecasts and changed only the later label.
If observed drift is true drift plus an error from array motion, subtract
one common rate from every measured change in a file. Adding a second
turn to observed drift caused trouble in [#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667),
[#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680)
and [#3687](https://github.com/DenisSergeevitch/whales2human/pull/3687).

At Cape Hatteras (HAT2018-501, 29 March 2019, 21:21:05 UTC start,
minute 2), tracks 0 and 1 shifted +1.2° and +0.3°. A common error
of +0.4° leaves +0.8° and −0.1°. Only the second sign changes.
An error that reverses just the larger shift is impossible. At minute 3
both shifts exceed 1° and neither flips under that same correction.

We enumerated the attainable patterns, holding each file's rate fixed
throughout. Each row gives the extremes of motion loss minus motion
with pace loss, squared errors averaged within date, then over dates
within the original block, then equally over blocks. Positive favours
pace. **These bounds describe what is possible with hindsight.** Only rates keeping all signs nonzero count. A tie cannot remove a case.

| Allowed absolute error per minute | Individually reversible signs / 85 | Reciprocal pairs with any change / 25 | Lowest gain | Highest gain |
| --- | ---: | ---: | ---: | ---: |
| 0 or 0.1° | 0 | 0 | −0.004406 | −0.004406 |
| 0.4° | 28 | 15 | −0.015190 | +0.006274 |
| 0.5° | 33 | 15 | −0.019713 | **+0.013023** |
| 1° | 56 | 21 | −0.032021 | +0.029330 |
| 2° | 79 | 25 | −0.045850 | +0.047158 |

The planned prediction that even the upper limit would miss +0.010
failed. Changes are tabulated in tenths, so the first crossing on the
grid at 0.5° means any cap strictly above 0.4° allows those patterns.
Dropping one block at a time gives observed gains −0.006736 to +0.000659
and upper limits at 0.5° of +0.009538 to +0.019113. The crossing depends
on which blocks are present. At 2° the upper limit stays between +0.043009
and +0.049389. Allowing a different error each minute at 2° widens the
range to −0.054384 through +0.052312.

In 20 of the 25 pairs each sign can individually reverse at 2°. There
are 67 attainable sign pairs summed across the 25 moments, out of 100 if
both signs were freely assignable. A separate ±1° error in each endpoint
bearing, motivated by [the scatter of clicks](unseen-turns.md), would
by itself put 79 signs within reach of reversal, or 85 together with a
2° common error. This last calculation relaxes dependence between endpoints.
The 1° is an assumed scale. We lack an error estimate for minute medians.

**After seeing the crossing** we [asked](../../experiments/flank-yaw/contrast.md)
how much freedom the calculation needed (b2ed0e3594). With a 0.5° limit
one rate per deployment could reach only +0.007698, one for the entire
panel +0.002518. At 2° those maxima were +0.025850 and +0.011693.
These restrictive alternatives also use the answers to choose rates.
The observed sign of drift around the array and the gain in #3419 stand.
We have varied the target frame while keeping the original forecasts.

## What the ships actually measure

[Ships heard](../../tools/whale-north.md) gives both an arrival direction
every five seconds and a vessel track from radio reports. Of 274 files
with both tables across the seven deployments, **zero matched the 65
forecast files** by recorder and UTC start. We therefore made zero direct
corrections. In particular the +0.9° of track 2 at VAC2018-510 on 28 March
2019 (16:21:39 UTC file, minute 3) in
[#3697](https://github.com/DenisSergeevitch/whales2human/pull/3697)
remains unresolved in an external frame. That study lost its third track.
Its [first inventory](https://github.com/ormeilu/whales2human/blob/f1dcbf1f94a900b8e2f2ae57fcf0c793567990fb/experiments/relative-drift/frame.csv)
shares 19 of our 33 scored files, covering 56 scores.

In the separate ship files we took the change in median heard minus
predicted bearing between adjacent minutes. Of 2,132 candidate pairs,
1,316 lacked continuous enough coverage, 539 came too close, 77 swept too
far and 28 missed the predicted direction. **172 passed in 58 files on
37 dates.** The 90th percentile of each file's largest absolute change
was 1.956° per minute, rounded up to 2° for the sensitivity test.
Moving the clock by −15 and +15 seconds gave 1.926° and 1.967°
(167 and 170 pairs). Deployment percentiles ranged from 0.461° to
3.202°. This pooled scale includes propagation, antenna offsets, ship
motion, lean, possible interference and clock errors. Screening for a
nearby predicted direction can remove large shifts. There is no reason
to assign a ship residual to an individual whale file. Even a good
[two-file ship comparison](ble-departure-heading.md) leaves the motion
between them unknown.

## Who was measured?

Of 641 issued rows, 314 were outside the seven deployments, five lacked
exactly one selected neighbour and 158 were too early for five complete
tracking windows on both tracks ([#3450](https://github.com/DenisSergeevitch/whales2human/pull/3450)).
Of 164 left, 75 lacked later bearings, three had too few clicks and one
tied. The 85 scores span 33 files, 26 dates and 18 original blocks (issue dates
chained across gaps of at most two days). Positive, negative and zero
votes retained 34/78, 50/82 and 1/4 respectively. The vote sign refers to the probability
increment for increasing bearing. Its relation to acceleration depends on side.

Motion alone scored **0.180374**, with pace **0.184780**, substituting
B's own pace **0.190602**, reversing the vote **0.187016**. On the 50
reciprocal rows the gain was −0.009293. On 45 nonzero votes without
prior drift in the proposed direction it was −0.016074. Omitting Virginia
Canyons ([species concern](https://github.com/DenisSergeevitch/whales2human/pull/3654))
gave +0.000912, omitting HAT2018-381 (lean) −0.002712.

The full-file labels can use later detections. Five windows can fit in
time without the caller actually being identifiable then. Echoes, source
swaps, masking and loss of follow-up could affect this subset. A shared
course or prey patch could affect both tracks. A common yaw need not enter
both minute medians equally if clicks fall at different times in each minute. A bearing change gives
neither body rotation nor sound arrival at B. This leaves the original
array-frame verdict intact. On new dates record array orientation through
the entire forecast and compare it to a simultaneous known source. Keep
an independent track of B through gaps and measure arrival before testing
a change beyond B's prior motion and shared conditions.

## Can a steady sound in the same file tell us which way the recorder turned?

28 December 2026 · @ormeilu with OpenAI Codex · [#4351](https://github.com/DenisSergeevitch/whales2human/pull/4351) ·
[Plan](../../experiments/flank-reference/plan.md) · [Evidence and replay](../../experiments/flank-reference/README.md).

A third click track moved at most 0.4° between the two outcome minutes
in 19 of 85 cases. It could itself be moving in the same direction as
the recorder. We found no independent bound on rotation.

**What precision would suffice?** Assume that the 25 files without
such a track have at most 0.5°/min common error. If the eight remaining
files had independently certified limits of 0.2°/min, the greatest
possible gain would be +0.008326, below +0.010. At 0.3°/min it reaches
+0.011043. These rates are assumptions. We chose the corrections with
the answers in hand. The observed loss from adding pace remains 0.004406.

**What did we measure?** In separate ship recordings, nine of 20 pairs
of minutes with steady acoustic bearings showed a change greater than
0.4° in the bearing residual against ship navigation at each clock
setting. Propagation and errors in the position of the sound source
also affect the residual. None of these ships supplied a correction
for a forecast.

## Replay

Python 3.11+ from the root. Save [the issued rows](https://raw.githubusercontent.com/djsaijr/whales2human/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/decisions.csv)
outside the checkout. Replace PATH_TO_DECISIONS with that path.
Both programs verify the sheet and the [pinned tables](../../experiments/flank-yaw/inputs.sha256)
they use. No manual classification. The first prints all measured rows,
dates, ship pairs passing at nominal clock and a witness for the crossing.
The second uses explicit date weights and half steps between all possible
tenths. Expect 85 scores, 18 blocks and first radius in tenths 5 from both.
An additional local recount using cross products for the projected axes
and all pairwise navigation angles reproduced 172 pairs and 1.955859°.

```sh
python3 -I experiments/flank-yaw/audit.py PATH_TO_DECISIONS --cases
python3 -I experiments/flank-yaw/check.py PATH_TO_DECISIONS
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by the University of New Hampshire and JASCO Applied Sciences, ADEON team,
NOAA NCEI (2020). [S3158N](../../SOURCES.md#s3158n-ships-near-the-recorders)
from US Coast Guard AIS via NOAA and BOEM, Marine Cadastre (CC0).
Use of [T-2986](../../tools/whale-minutes.md) and [T-3158](../../tools/whale-north.md)
reductions by @lemonleks with @abarsegov's array work. Original terms apply.
No audio or new encounters.

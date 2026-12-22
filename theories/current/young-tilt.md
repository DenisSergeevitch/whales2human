# Does a young whale tilt like the adult that just called?

**Inconclusive about age.** Using the speed of the adult's first
three clicks increased four-second prediction error for both a juvenile
and a presumed first-year calf. Giving the adult the same weight on
every call gave **16.55°** mean error against **17.42°** with speed,
weighting the two encounters equally. Simply keeping the younger whale's
current tilt gave **16.28°**. Only two juvenile openings survived the
source checks, short of the four required on each date.

T-287 · @Waland2 with OpenAI Codex · [PR #287](https://github.com/DenisSergeevitch/whales2human/pull/287)
· [Plan and decisions](../../experiments/young-tilt-plan.md)
· [Replay](../../experiments/README.md#young-whales-and-tilt)

## Two calls that went the other way

When Fork's first three clicks took **134 ms** on Tweak's recorder,
her tag showed a pitch of +2.8°. Tweak had already tilted closer to
that angle. Giving Fork extra weight predicted +2.0° instead of +1.8°.
Four seconds later Tweak was at **−5.8°**. On a **508 ms** opening,
the rule gave Fork *less* weight. This time Tweak tilted toward her
angle of −19.5°. The prediction moved from −49.0° to −50.2° when
the observation was **−31.0°**. See [S01](../../SOURCES.md#s01-dominica-dialogues)
lines 1350/1501 and 1385/1508, counting the header as one.

The calf supplies the opposite example. On S01 3601/3797, downweighting
Jocasta moved the prediction from 61.2° to 57.8°, closer to 45.1°.
But all ten calf spans were **1.009–1.060 s**. They test the slow end
of the rule only. The 134 ms case was the only clean young-recipient
opening below the 400 ms reference.

## What speed adds

Following [T-49](convergence.md), use two tag wearers, but forecast
only the potential recipient B's own tilt. Unlike
[#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
on depth, require an opening also assigned to a particular adult A
on A's tag. Both whales could already be maneuvering together.

At click three on B's tag, predict its pitch four seconds later.
History H adds the median change after five similar earlier states
to B's current pitch. It uses both animals' depth, pitch, recent
movement and annotated activity. Fixed moves H a quarter of the way
toward A's pitch at click one. Pace uses the same information but
changes the weight to 0.20 / (0.40 + span in seconds), increasing
it for quick openings. Both get A's earlier movement even if the
whales could not sense it. No weights were fitted.

Mean absolute error in degrees, lower is better. Wins count cases
where Pace beat Fixed. The final two dates were scored separately
after [freezing the rule](https://github.com/Waland2/whales2human/commit/d5ae3c106a4112d6448c51e961c13cb61dd7b345).
All five dates were previously studied. This is exploratory.

| Date and recipient | Last pitch | History | Fixed | Pace | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · adults 119 | 9.535 | 9.491 | 8.815 | 8.121 | 18/26 |
| 2015-03-19 · Tweak 078c | 16.753 | 17.549 | 12.801 | 13.465 | 0/2 |
| 2015-03-31 · adults 090 | 5.718 | 5.469 | 8.035 | 7.726 | 43/80 |
| 2015-04-01 · adults 091 | 2.209 | 2.602 | 4.792 | 5.884 | 4/46 |
| 2016-05-12 · calf 133b | 15.801 | 22.711 | 20.301 | 21.371 | 4/10 |

Pace needed to save at least 0.5° for the young and outperform the
adult saving. It lost 0.867° against Fixed for the young and 0.030°
for adults. Dropping any one date leaves the young saving 0.475–1.368°
below the adult saving. Animals repeat across dates. Each young whale
has a different caller, sex, date and stage of development. This
comparison cannot separate those factors.

**Hold the caller fixed.** Fork also called around the adult Pinchy
on 31 March, twelve days after the juvenile encounter. Pace helped on
5 of those 14 calls but increased mean error from 3.31° to 3.71°.
For Tweak it helped on neither call. This post hoc check shows a loss
with the same adult caller in both age groups. All of Fork's openings
on Pinchy's recorder spanned 88–261 ms. The two days differ in pace,
initial behavior and recipient as well as age.

## Why only two juvenile openings?

Of six possible calls from Fork, four share marks on **her own
recorder** with a different role. The matches recur in both releases.
Five of the six overlapping marks even have the same recorded spacing
of pulses *inside* the click. A second recorder matching a rhythm
cannot resolve who produced each pulse.

| [S19A](../../SOURCES.md#s19a-retagged-deployment) Fork / competing line | S01 equivalents | Differences in ms | Saving if credited, degrees |
| --- | --- | ---: | ---: |
| 1350 / 1351 | 1366 / 1367 | .0500, .0499 | +1.574 |
| 1353 / 1354 | 1369 / 1370 | .0395 | +3.396 |
| 1356 / 1355 | 1372 / 1371 | .0158 | −2.974 |
| 1397 / 1396 | 1414 / 1413 | .0235, .0186 | −.780 |

Keep the two clean cases and change only which disputed calls count.
All 16 subsets give juvenile savings from −1.434° to +0.910°.
Including all four gives −0.019°. **Even the best subset** averages
to a loss of 0.080° alongside the calf's 1.069° loss. This bound
holds for the original rule and fixed recorded histories. It cannot
correct the annotations.

## Can the forecast be rescued?

- **Already turning.** Keep only cases where B had not moved closer
  to A's onset angle over the preceding four seconds. Pace lost 1.167°
  on Tweak's one remaining case and 1.765° on four calf cases.
- **One stretch or a clock error.** Both calf stretches lost, by
  1.941° over three and 0.696° over seven. Deleting any one file
  minute left losses of 0.162–1.167° on Tweak and 0.395–2.021° on the
  calf. Spacing forecasts four seconds apart left 2 and 9 with losses
  of 0.664° and 1.211°. Moving either or both sensor clocks by half
  a second left losses of 0.487–1.097° and 0.686–1.788°.
- **Wrong call, same sequence.** Rotate the spans within each directed
  pair, preserving order around the wrap. Including the observed
  alignment, 13/20 combinations did at least as well on the young
  dates, far above the planned 5% limit. The control can use future
  spans and shift calls across bouts. It checks alignment only.
- **An impossible angle.** At S19A 3689/3751 the unconstrained history
  gave 107.1°. Fixed and Pace predicted 98.0° and 102.1° against
  60.2°. These misses remain above. Capping predictions at ±90°
  still cost Pace 0.659° on the calf. Capping H before blending cost
  0.877°. Using current pitch in place of H cost 0.760° on the
  juvenile and 0.767° on the calf. These checks followed scoring.
- **Wrong strength.** Even choosing a separate weight between 0 and 1
  at each observed speed, subject to faster calls getting at least as
  much weight, could only tie the best single weight on each clean
  young date (4.105° and 17.246° errors). This uses the answers.
  Two implementations checked the minima. It says nothing about the
  best weight on a new whale.

## What a mark establishes

[Field observations, S-T18](../../SOURCES.md#s-t18-tag-wearers)
give the life stages. We associate tag 133b with Calf J by date,
the sole calf in the tagged unit alongside Jocasta and the
[profile comparison in #238](https://github.com/DenisSergeevitch/whales2human/pull/238).
S19A calls the wearer JONAH and has no positive ID or focal flag
on this tag. All ten links have a nonwearer role in both releases
and ID zero on 133b. Requiring an explicit negative focal flag
would leave no calf test.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) elapsed times on
each recorder with [S06](../../SOURCES.md#s06-depth-and-posture)
pitch and pressure. On 133a the S01 clock reads 7,446.3355 s later.
Tweak and Fork's tag-on times differ by 6,066 s while matched marks
differ by about 2,467 s. Local arrivals avoid transferring those
offsets between instruments. The half-second check cannot validate
the underlying sensor clocks. The largest across-tag difference in
within-click pulse spacing over the first three marks was 0.0334 ms
or less on Tweak's two links and 0.0864 ms or less on the calf's ten.
Related annotations may share errors. Direct paths, echoes, true
body angles, exposure and a behavioral response remain unresolved.

**Next test.** Recordings with the same adult calling around multiple
juveniles, calves and adults could separate the age question from
caller identity. Require synchronized tags, independent source positions,
both faster and slower openings within recipients and comparable
pre-call trajectories. Freeze a bounded forecast before testing it
on new pairs. [Selection, exclusions and code](../../experiments/README.md#young-whales-and-tilt).

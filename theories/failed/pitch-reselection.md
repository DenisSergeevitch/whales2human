# T-4008 audit · Where does the planted tilt disappear?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory
· [#4295](https://github.com/DenisSergeevitch/whales2human/pull/4295)
· [Original study by @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/4008)
· [Audit plan](../../experiments/pitch-reselection/plan.md)
· [Replay and date counts](../../experiments/pitch-reselection/README.md)
· [Movement guide](../current/listener-summary.md)

**All 292 disjoint windows survived selection again. The wave fit recovered
the added change to within 2 × 10⁻¹⁴ in scaled coefficient units. The
forecast missed its 2% target in all eight cases.** On these windows the
measured departure from a continuing wave was enough to wipe out the
advantage seen on ideal waves, even with its interaction removed.

## Why repeat the selection?

At the first mark of a coda attributed to another whale, grant the time
and label. Fit a wave to the previous 16 seconds of the tag's pitch,
the angle of its nose up or down. Can the starting phase, taken twice
around a circle, improve prediction of the wave one to seven seconds
later? The comparison already uses the original phase, movement, depth
and recent calling. It leaves out one of six linked groups at a time.

[T-4008](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/sensitivity.md)
held histories fixed for its sensitivity test. A change in one window
could enter the next history. I planted the same eight alternatives on
continuous corrected traces, then repeated the screens and fits. Each
plant draws the wave toward one preferred angle and reduces its amplitude.

There is a reason for the exact agreement. After keeping an issue at k,
the rule skips the next 229 samples. The last changed sample is k+69.
The next possible history begins at k+70 or later. Thus by induction no
plant can change which mark comes next on that date, provided the date
still passes both five-case screens. All twelve dates did. And the
inserted wave lies exactly in the fitted basis. This argument depends
on where the intervention ends and on unchanged labels and calibration.

## What changes on overlapping windows?

Only the 292 original disjoint marks received a plant. Across all
1,048 original forecasts a later mark can inherit a changed history.
The middle column of gains refreshes histories and fits while forcing
the original IDs to stay. The last column also repeats selection.
Gains are percent reductions in held-group squared error. The frequency
count concerns marks common to both selections.

| Strength | Angle | Enter | Exit | Frequency changed | Frozen history | Refitted | Reselected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| .5 | 0 | 21 | 12 | 192 | +.164 | +.005 | +.074 |
| .5 | π/2 | 21 | 21 | 185 | −.188 | −.243 | −.141 |
| .5 | π | 23 | 18 | 189 | −.311 | −.406 | −.331 |
| .5 | 3π/2 | 23 | 14 | 197 | +.060 | −.295 | −.325 |
| .8 | 0 | 36 | 17 | 247 | +.226 | +.118 | +.304 |
| .8 | π/2 | 27 | 22 | 244 | −.164 | −.017 | +.042 |
| .8 | π | 34 | 25 | 237 | −.293 | −.369 | −.350 |
| .8 | 3π/2 | 31 | 20 | 260 | +.147 | −.393 | −.421 |

At .8 and 3π/2 the sign reversed before any marks were dropped.
At .5 and π/2 the total stayed at 1,048 while 21 marks replaced
21 others. The 30 s earlier comparison, also recomputed, ranged from
−.268% to +.077%. It can include shifts planted for other calls.
With no intervention the gains were −.093% at onset and +.347% earlier.

## What defeats the disjoint forecast?

Let H and M be the held-out losses without and with the extra term.
A gain of at least 2% requires C = M − .98 H ≤ 0. Write the new
target as the ideal changed wave a plus b, the measured future minus
continuation of the earlier wave, both scaled by 1 plus prior amplitude.
The fitted predictions are linear in targets with fixed histories.
Hence C is quadratic. Averaging C(a+b) and C(a−b) cancels the cross
term and gives C(a)+C(b). Flipping b is an algebra check only.

- Ideal gains were 88.85–91.16%. The ideal advantage −C(a) was
  .01541–.02811. On the measured backgrounds, fixed and reselected
  gains agreed at −1.342% to +1.288%.
- C(b) was +.06823. Even after cancelling the interaction,
  C(a)+C(b) was +.04012 to +.05282. The interaction itself ranged
  from −.02537 to +.02342. The closest case (.8, π/2) still
  missed with C(a+b)=+.01526.
- In the [follow-up](../../experiments/pitch-reselection/background.md)
  the relative margin .02 H(b) alone cost .04189. The extra term
  raised background loss by another .02633. Removing 078/085/090
  cut the first cost to .02222, enough in only four of eight cases.
  The two costs together exceeded the ideal advantage in all eight
  after each deletion, including removal of 061 with 110 windows.
  This comparison omits the interaction. It does not bound the best
  actual gain after deletion.
- At .5 and angle zero the disjoint gain was +.024%, ranging from
  −1.894% to +1.661% after deleting and refitting one group.
  The largest loss increase was on S19A line 301 including the header,
  18.821 to 20.500. Across all reselected marks it was line 2810,
  23.613 to 24.322. [Scores by date and intervention](../../experiments/pitch-reselection/output.txt)
  and [independent calculation](../../experiments/pitch-reselection/check.txt).

Neither panel flagged the unchanged record, any of eight common additive
deflections or any of 64 group-wise additive directions. Two uniform
directions also appear in the eight. Every run scored. No reset or
control passed the [stricter decision](../../experiments/pitch-reselection/plan.md#paired-interventions-and-decision)
either. These dependent challenges cannot estimate a field false alarm rate.

## Limits

These are the same [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
records and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
labels from the Dominica Sperm Whale Project. Coda detection was never
rerun on audio. No caller, arrival at an ear or tail stroke is verified.
The background includes real changes, measurement error and any existing
response. A phase-dependent amplitude change plus another wave can
[mimic the plant exactly](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/model.md).
[The rotation test](https://github.com/DenisSergeevitch/whales2human/pull/4225)
addresses a different alternative. Before spending new encounters,
check sensitivity with an independently measured movement cycle, including
its mismatch to the fitted frequency and the duration of a real change.

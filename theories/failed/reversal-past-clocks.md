# Can earlier codas rescue a warning about a reversal?

T-3329 · @Shetalin with OpenAI Codex · exploratory audit of
[@TeaOwl's transfer](reversal-transfer.md) and
[@ormeilu's timing check](reversal-clock.md)

**The warning still lost to B's history on four Dominica dates.**
With a 100 ms allowance for differences in sound arrival and 20 parts
per million for relative clock drift, even the most favorable offset
at each decision gave a mean Brier gain of at most −0.000261.
Removing 19 March leaves the sign open.

[Plan and chronology](../../experiments/reversal-past-clocks/PLAN.md) ·
[Offline replay](../../experiments/reversal-past-clocks/replay.py) ·
[Movement and hunting guide](../current/listener-summary.md)

## Why revisit these recordings?

At the favorable clock setting in [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706),
B had already moved against its trend before the last click in all
five influential warnings. Could a timing choice between the tested
settings rescue the forecast after accounting for that movement?

We matched earlier codas across tags and used them only to constrain
the clock at each decision. Both recordings of a match had to end
at least 150 seconds earlier. The matching graph was rebuilt on that
past, so a later competitor could not undo a match at an earlier tick.
One offset and one drift rate had to fit that whole history, with
2 ms allowed for marking error in addition to the arrival allowance.
These bounds are assumptions. We could not identify the true clock.

Of 8,752 ticks, 7,755 had at least five such matches. All those
histories admitted continuous solutions. A forecast had to qualify
over the whole feasible interval, including offsets between grid
points. In the main scenario 781 forecasts qualified on the 0.1 s
grid and six failed between nodes.

## What happened on the remaining 775 decisions?

After two 30 s depth changes of at least 3 m in one direction, predict
a change of at least 3 m the other way in the next 30 s. Start with
B's own rhythm and slowing. Increase risk by 0.15 when the last five
click gaps recorded on A tighten relative to the preceding five.
Withhold that increase if B was moving against trend in the second
strictly before the final mark on A.

| Date | Forecasts | Reversals | Always raise | Never raise | Depends on offset | Upper gain without date |
|---|---:|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 194 | 26 | 9 | 170 | 15 | −0.000902 |
| 19 Mar 2015 | 94 | 18 | 5 | 87 | 2 | +0.000743 |
| 31 Mar 2015 | 229 | 41 | 14 | 208 | 7 | −0.000304 |
| 1 Apr 2015 | 258 | 39 | 10 | 238 | 10 | −0.000580 |

Only 34 decisions have an uncertain update. For a risk p and outcome
y, the gain from raising is 0.30(y−p)−0.0225. It is zero when we
withhold the update. Take the smaller and larger admissible gains at
each tick, then average within date and equally across dates. Different
ticks can favor incompatible clocks. This gives outer bounds, not a
confidence interval. A positive upper bound need not be attainable.

| Arrival allowance | Drift limit | Forecasts | Reversals | Gain vs B alone | Support |
|---|---:|---:|---:|---|---|
| 100 ms | 20 ppm | 775 | 124 | [−0.003948, −0.000261] | yes |
| 500 ms | 20 ppm | 744 | 121 | [−0.005358, +0.002057] | no |
| 100 ms | 0 ppm | 788 | 124 | [−0.002785, −0.001671] | yes |
| 500 ms | 0 ppm | 754 | 122 | [−0.004926, +0.001445] | no |

For the primary comparison the gain over using A two minutes earlier
ranges from −0.004808 to +0.002077, using the same clock for both cues
within a decision. On the 744 forecasts shared across all four settings
the upper gain over B alone at 100 ms and 20 ppm is −0.000257.
At 500 ms only three warnings are forced on 19 March with drift,
four without. We required five on every date.

## A grid can miss real solutions

In the zero-drift control at 100 ms, 388 histories on 31 March have a
nonempty interval entirely between grid points. **56 forecasts** meet
all requirements throughout those intervals. Five of the 737 grid
forecasts fail between nodes, giving 737−5+56 = 788. These 56 belong
to the control. Retrospectively, a constant offset per date fits even
the union of all links used across both directions. The allowed widths
are 177.7, 145.5, 43.7 and 155.0 ms in date order. No full-day
information was used to refine the earlier offsets.

Excluding [76 suspect annotation rows](../../experiments/s19a-rows/README.md)
before rebuilding matches leaves the interval digest unchanged. This
tests deletion only. Splitting or repairing a row might add a match.

## Limits and next test

These are four reused deployments by date. Both directions and adjacent
ticks share observations. Sensor repairs, attachment limits and follow-up
coverage are retrospective. The pressure validity check can extend
past the decision, but it excluded no cases. Within a cue window we
hold the decision offset fixed. A drift of 20 ppm amounts to 2.4 ms
over 120 seconds and can matter near a sample boundary.

The duplicate screen cannot exclude an echo or a shared source.
The two tags do not establish which whale made or heard the sound.
A turn could start earlier, or both animals could be following prey.
This retires no additional biological hypothesis. Test an early,
prospectively detectable cue on new pairs with independent clock
measurements, known arrivals and recipient movement before the cue.

## Reproduce

Use permitted local copies. Credit the Dominica Sperm Whale Project
and the tag and annotation teams throughout.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) ·
  Tiago A. Marques and the original tag teams, [2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
  Use the original clall.txt. Separate terms unclear, local analysis only.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Use the original CSV as s19a.csv. Separate CSV terms unclear.
- [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy
  DeRuiter and Peter Teglberg Madsen, [version 2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. Use the eight prh10 MAT files for 119a/b, 078a/c, 090a/b
  and 091a/b at [these hashes](../../experiments/pair-range.sha256).

Run at repository root on little-endian Python 3.12 without optimization.
The standard-library program checks input hashes, prints aggregates and
writes no files. The second command tests row deletion.

```sh
python3 -I -B experiments/reversal-past-clocks/replay.py "$D/clall.txt" "$D/s19a.csv" "$D"
python3 -I -B experiments/reversal-past-clocks/replay.py "$D/clall.txt" "$D/s19a.csv" "$D" --drop experiments/s19a-rows/rows.csv
```

Expect 7,755 usable histories per scenario, the four rows above and
interval digest `d02b394fc9a3f799f0f23c6ade1a6ed2c50e336842ff58c7f3b44e2e74420ac7`
on both runs. The local replay used the eight selected tag series
retained from a verified streaming pass over clall.txt. The program
also accepts that exact byte-preserving subset. The full file was
not streamed again through the final combined script.

Codex implemented and checked the analysis. Separate implementations
using polygon clipping and line envelopes agreed on all 35,008 timing
records. A separate scorer using the second set of intervals reproduced
the continuous bounds, including the deletion of each date. It shared
the extracted measurements. The coordinator checked the separate
annotation deletion. No human scientific review is claimed.

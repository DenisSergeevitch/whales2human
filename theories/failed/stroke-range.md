# T-483 · Renewed buzzing and variation in tail strokes

**Retired.** When one whale started a feeding buzz after a gap, we
expected the other to alternate between steady swimming and bursts of
effort. Adding the start to a forecast of how much its stroke count would
vary increased average squared error by **0.117%**. All four training
sets pointed toward *less* variation. The reverse idea needs new data.

@Oyshoboy with Codex · [#483](https://github.com/DenisSergeevitch/whales2human/pull/483)
· [first plan](https://github.com/Oyshoboy/whales2human/commit/d151e50113efee555d2cf6e7fde0ffd7109cbb54)
· [locked scorer](https://github.com/Oyshoboy/whales2human/commit/2ef32a4135cecfbcf4b8fcce1849b373df0c0c4b)
· [replay](../../experiments/README.md#t-483-stroke-range).
One exploratory test, no retuning. This reuses the four Norwegian
encounters in [T-368](buzz-direction.md). Unlike [T-179](repeated-buzz.md)
and [#414](https://github.com/DenisSergeevitch/whales2human/pull/414),
the target requires neither a depth reversal nor a change of trend.

## What was predictable?

At a minute boundary on B's tag at least 100 m down, predict the highest
minus lowest stroke count across the three minutes beginning there.
Use the latest minute on A ending 30 to under 90 seconds before that
boundary. After two minutes with explicit zero starts on A, compare
a marked rapid click burst starting in that minute with another zero.
Ongoing bursts and ordinary clicks remain possible. In
[Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
the pooled ranges averaged 2.625 after 120 starts versus 2.871 in
1,362 controls. These are start-positive minutes, possibly with multiple
starts. Individual clicks cannot be counted here.

Both ridge models use five minutes of each whale's depths, differences,
strokes, stroke range and prior buzz indicators, plus B's current first
depth and change, absolute depth separation from A's last first depth
and the clock lag. Only the second includes A's latest buzz indicator.
A's concurrent movement could already reflect pursuit. We ask what the
mark adds given that movement. We use the authors' baseline mask for
coverage, including possible post-exposure periods. Follow-up determines
scorability only. Shared prey, sonar history and dive phase could still
explain coordination.

Hold out each entire deployment pair including both directions and
overnight observations. Fit scaling and slopes on the other three.
Dates below are UTC overlap starts in 2019. Errors are means of squared
differences in stroke counts. Slope is the fitted change for a start.

| Pair and date | Starts / eligible | History | With start | Slope | Lower error | Gain omitting pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b Aug 29 | 61 / 616 | 3.948339 | 3.971505 | −0.470 | 312 | +0.061% |
| 244a/245a Sep 2 | 22 / 302 | 3.692935 | 3.692376 | −0.007 | 162 | −0.163% |
| 255b/c Sep 12 | 12 / 452 | 3.028287 | 3.026953 | −0.023 | 255 | −0.160% |
| 259a/b Sep 16 | 25 / 112 | 3.667980 | 3.663488 | −0.029 | 49 | −0.199% |

Of 8,774 B minutes, exclude in order 1,773 with inadequate B history
or depth, 2,365 shallow, 1,906 without aligned A coverage, 1,228 with
recent A starts and 20 lacking complete baseline follow-up. The scorer
prints this by pair. Windows overlap. Only four groups inform uncertainty.
Omissions drop one score without refitting. Even dropping the largest
pair falls short of the planned 1% improvement. Three pairs improved
slightly but the equal-pair average went from 3.584385 to 3.588580.

## Attempts to disprove the forecast

- Shift eligible A marks circularly within each direction and UTC hour,
  keeping fitted models fixed. **340/999** matched or beat the actual
  gain (required under 5%). Only 5–32% of indicators changed on average
  by pair. This preserves local prevalence and order among eligible
  slots, with gaps in real time. It is a weak timing control.
- Restrict to 756 forecasts with the last three B counts spanning at
  most two strokes (64 starts). Error still rose, 3.613530 to 3.618697.
  At A row 29856 and B row 28520 the range reached seven against
  forecasts 3.04 and 2.72. At 27823 and 29163 it reached only two
  against 3.23 and 2.79. Both followed starts on the August pair.
- A separate rolling-window recount matched all cue and target rows
  and recomputed both losses from printed forecasts. This checks the
  calculation on the same data.

The study team's wearer assignments come from tag recordings reviewed
by ear and spectrogram independently of our forecast. Minute bins cannot
resolve competing marks, echoes, direct paths or whether A's buzz reached
B. The buffer allows travel time but supplies no measured arrival.
B may already have changed within the buffer. Nothing here establishes
hearing, cause or translation. Test new synchronized pairs with localized
arrivals, measured separation and stroke times before and after arrival.

# T-480 · Do similar search clicks predict a turn to the same heading?

**The prediction failed, including after a compass correction.**
On the original headings, when two sperm whales spaced their search
clicks within 10% of each other, the second whale ended up pointing
closer to the first whale's earlier heading **633 times in 1,241**
(51%). With different spacing it did so **642 times in 1,184** (54%).
Giving a match extra weight made forecasts worse on three of four
dates. It also hurt on a separate date where the raw rates went the
other way.

@Waland2 with OpenAI Codex · [PR #480](https://github.com/DenisSergeevitch/whales2human/pull/480)
· [First plan](https://github.com/Waland2/whales2human/blob/4ad2678b33251999f37067c2af26b7779889bc9e/experiments/search-heading/plan.md)
· [Decisions](../../experiments/search-heading/plan.md)
· [Replay](../../experiments/README.md#t-480-search-clicks-and-heading)
· Exploratory, reused Dominica recordings.

## Two similar matches, opposite turns

Imagine A facing east and B facing northeast. Freeze east as the target.
Ten seconds later, is B pointing closer to east? A can turn any way it
likes without changing the answer. [T-90](alignment.md) showed why
letting both headings move can credit the wrong whale.

On 31 March 2015, A was tag 090b and B was 090a in both examples.
B had been moving slightly **away** from the target in the previous
five seconds. The two forecasts were 250 seconds apart.

| Seconds on 090a | Last gap endpoint lines A / B | Median gaps A / B (ms) | Heading difference now → later | Chance of closing, history → with match |
| ---: | --- | --- | ---: | ---: |
| 26520 | 2532806 / 2502257 | 552.5 / 552.6 | 52.0° → 39.1° | 54.3% → 59.8% |
| 26770 | 2533218 / 2502629 | 563.6 / 548.1 | 41.6° → 75.7° | 51.3% → 57.3% |

Selected after scoring to show a hit and a miss with similar inputs.
Lines count the header in [Marques and the recording teams' click table](../../SOURCES.md#s480c-dominica-search-clicks).
Headings come from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
The angle says which way the tagged whale pointed. It cannot tell us
whether it swam toward the other whale.

## What we knew before the turn

Both tags had regular clicks in two successive ten-second windows.
Five seconds after the second window closed we made the forecast.
Compare B's heading then and ten seconds later to A's heading at
window close. Only a smaller absolute angle counts. Keep both
directions of each pair together when holding out a date.

The history model knew the initial angle, how it had been changing
for B, both whales' earlier turns, depths, vertical speeds, pitch,
earlier click spacing and B's latest spacing. The update adds A's
latest spacing. At a baseline probability of 50%, a match gives a
forecast ten percentage points higher than a mismatch at the same
history. The [plan](../../experiments/search-heading/plan.md) specifies
how we allow for matches that were predictable already.

| Date | B closer with match | B closer without | History loss | With cue | Helped / scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 70/180 | 125/260 | .269796 | .269770 | 205/440 |
| 2015-03-02 | 116/221 | 214/381 | .243720 | .246135 | 283/602 |
| 2015-03-19 | 242/466 | 161/288 | .241612 | .244188 | 369/754 |
| 2015-03-31 | 205/374 | 142/255 | .248666 | .249679 | 318/629 |
| **Four dates** | **633/1241** | **642/1184** | **.250948** | **.252443** | **1175/2425** |
| Separate 2015-04-01 | 149/285 | 109/221 | .246254 | .249063 | 261/506 |

Loss is mean squared probability error (Brier score), lower is better.
The summary pools counts but weights dates equally for loss. Each of
the four dates had both cue values and cleared the support floor.
We trained on the other three dates each time, then on all four for
[April 1](../../experiments/README.md#which-recordings-count).
On April 1 more forecasts improved than worsened, but the mistakes
cost more than the successes saved. None tied. These five dates
include returning animals and repeated observations within dives.

## Does the compass error explain the loss?

**No.** [A later audit](../../discoveries/compass-repair.md) found
a sensor sign error on 119b. It affects April 29, the only development
date with a small gain, and therefore the training data for every
other date. Which sensor has the wrong sign remains uncertain.
On 23 December we [repeated the analysis](../../experiments/search-heading/README.md#retest-with-the-compass-correction)
under both repairs and without that date. These are post hoc checks.
The table above and the original diagnostics below use the published
headings.

| Treatment of 119b | Development forecasts | History → with cue | April 1, same 506 forecasts |
| --- | ---: | ---: | ---: |
| Published | 2,425 | .250948 → .252443 | .246254 → .249063 |
| Reverse first magnetometer axis | 2,476 | .244804 → .245695 | .243340 → .246464 |
| Reverse first accelerometer axis | 2,428 | .241488 → .243657 | .241997 → .245362 |
| Omit April 29 and refit | 1,985 | .243310 → .245526 | .243324 → .246375 |

The original angle screen admitted 440 April 29 decisions. The
magnetometer repair admitted 491. Of 339 shared decisions, 131 switched
between turning closer and turning away or tying. The other repair
admitted 443 and switched 217 of 308 shared outcomes. Compare losses
within rows because the samples change. All three March dates still
lose under both repairs and on their own. The three dates alone clear
the planned minimum. The original April 29 bearings are unreliable.

## Could the comparison have hidden an advantage?

- **The baseline was weak.** A 50–50 guess scores .250000. On April 29
  the model assigned 60.8% on average and only 44.3% turned closer.
  A simpler model using just the initial angle, B's recent closing and
  its last two turn measures did better. The cue still raised its loss
  from .247970 to .249714. This was a post hoc check.
- **Timing and earlier turns.** Moving A's recent pace around within
  ten-minute blocks did at least as well in 811/999 rotations.
  These preserve local tempos but can change their relationship with
  depth. Among 1,208 forecasts where B had not closed the gap over
  the last five seconds, loss rose 0.77%. Requiring no closing in
  three successive five-second steps left 466 and a 1.76% increase
  (post hoc). Both longer travel allowance and stricter screening
  for shared clicks also lost on development and April 1.
- **Uncertainty.** Refitting after dropping one date gave savings
  from −0.91% to +0.08%. Dropping March 19, the largest sample, flipped
  the sign. Holding March 19 and 31 out together because a [wearer
  recurs](../../experiments/recipient-sex-plan.md) still lost 0.41%.
  Rotating the second device's heading by −10° throughout saved 0.14%.
  Allowing −10°, 0° or +10° separately on each date gave gains in
  4 of 81 combinations, at most **0.21%**. This last check is post hoc.
  The offsets illustrate sensitivity. We have no measured error bounds.
- **Size of the update.** Even choosing a common nonnegative strength
  with the answers visible saved at most **0.0163%** against the fixed
  history model, below the planned 1%. On April 1 the best strength
  was zero. [Arithmetic and more flexible fits](../../experiments/search-heading/README.md#how-much-could-rescaling-save)
  show why fitting the strength separately can be misleading.
  In a planted comparison, replacing 20% of outcomes with the match flag
  in expectation gave a 2.76% saving. That is a large artificial effect.

## What the tags leave open

The [source checks](../../experiments/search-heading/README.md#coverage-and-source-checks)
support two different dives on each date. A click can still be credited
to the wrong whale or recorded twice. Clocks, echoes, separation and
receipt at B remain uncertain. Shared prey or dive stage could affect
both movement and spacing. [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
tested click timing and [#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
tested vertical travel on overlapping records. This result retires
one heading forecast. It supplies no evidence of meaning or intent.

**Next test.** On new pairs, synchronize both tags, calibrate headings
and identify A's direct arrivals on B's tag from the audio independently
of rhythm. Compare matches with mismatches at similar range, depth and
prior turns. Keep A's heading fixed and score B alone again.

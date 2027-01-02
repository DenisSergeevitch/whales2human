# Plan · Does a fast opening tell a companion that the caller is about to be gone?

2027-01-02 · written before any outcome of this study was computed. Exploratory: every recording here has been used before.

## The question

[W02](../../discoveries/dive.md): a coda whose first five clicks take less than 0.5 s, made deeper than 10 m, goes with a long stay of its **caller** below 10 m. That forecast was compared only with the caller's own movement. A whale that listens feels its own movement and not the caller's. So the comparison that matters to a listener has not been made: **does the call tell a companion anything about the caller's next 20 minutes that the companion's own movement does not already tell?**

- **Sound:** time from the first to the fifth click of a coda, under 0.5 s or not.
- **Caller:** the whale that wears tag A (`Focal` = 1 in S19A). **Recipient:** the whale that wears tag B on the same date, on one clock. We do not test whether it reacts.
- **Forecast at:** the caller's fifth click. The companion's state is read up to 1 s before the first click.
- **Behavior and horizon:** the **caller** is *gone*: from 60 s to 21 min after the fifth click it has no stay of 5 s or more at 10 m or less. The 60 s let a whale that calls at the surface leave it. The caller's depth is not used to choose cases, because a listener does not have it.
- **Unit and split:** the date. Direction: fast means gone.

**Closest result, shared encounters, what would tell the explanations apart:** the closest result is [T-325](../../theories/failed/paired-stay.md), which scored whether the *other* whale stays down, on 12 cases from the dates 078, 090, 091 and 119, all in this study too, of which two had a companion that was not yet descending; codas by a caller whose companion is at the surface or not sinking decide here, for there a shared dive schedule foretells nothing and the call must do it alone.

Also near: [every deep coda](../../theories/failed/w02-every-coda.md) (the caller's own movement leaves nothing to the opening), [T-539](../../theories/current/companion-regular.md) (unnamed companions call regularly near a descending wearer; the descents of the two whales could not be parted), [T-1947](../../theories/current/way-down.md) (fast calls near the surface come from whales that do not go down).

**Strongest rival:** the two whales dive on one schedule. Then the companion's own descent already says that the caller leaves, and the call is no news.

**The missing check:** if the opening adds nothing to the companion's own state, W02 is a fact about divers and no possible message to a listener that knows its own movement. If it adds something, a message is possible. Neither outcome shows that a companion uses it.

## Data and what we knew

S19A for codas, S06 for depth, pinned in [inputs.sha256](../inputs.sha256). `tools/s06.py` repairs the depth and ends each record where the tag came off. What was seen before this plan: the outcome of these callers by fast and slow opening is public in W02, T-325 and the every-deep-coda page. The companion's state beside it is public for T-325's 12 cases only. Here we have counted predictors (`--coverage`) and simulated outcomes (`--power`), no more.

Clocks, seconds to add to a tag's own clock: 061b 0, 061c 3833.84; 078a 0, 078b 1224.22, 078c 2466.84; 090a 0, 090b 1449.71; 091a 0, 091b 2000.20; 119a 0, 119b 1870.16 (measured from shared sound); 106a 0, 106b 12898; 114a 0, 114b 4286; 100a 0, 100b 2751 (written start times only). The record of 091a leaves out 11.23 s at 6,432 s: times before it are 11.23 s earlier on the date's clock. 078c ends at 16,316 s.

Left out: codas under five clicks or with a gap under 1 ms among the first four; codas credited to both wearers (`tools/coda-pairs.csv`); calls without 65 s of record before or the whole horizon after on A, or without 65 s before on B. A coda with two companions gives two cases. 133a/b (disputed clock) and 115a/b and 090c (no clock) are not used.

**818 cases, 7 dates** (106 has none that qualifies). 218 are fast openings: 148 while the companion sinks at 0.5 m/s or faster, 38 while it is at 10 m or less, 32 while it is deeper and not sinking. So 70 fast openings on 6 dates lie where the two explanations part. Output of `--coverage`:

```text
codas credited to the wearer of a paired tag: 1107
caller codas: 925
- companion's tag not on: 189
- under five clicks or a click entered twice: 49
- caller's record too short: 31
- credited to both wearers: 102
caller-listener cases: 818

date  cases caller codas blocks | fast: B shallow, sinking, other deep | slower: the same | measured clock, listed on B
061   349   349   18 | 20 38 4 110 63 114 | 349 0
078   126    63    6 | 9 0 13 97 0 7 | 126 10
090   114   114   14 | 0 38 1 38 5 32 | 114 100
091    96    96    9 | 6 72 0 18 0 0 | 96 61
100    69    69    5 | 3 0 7 23 12 24 | 0 0
114    27    27    4 | 0 0 7 12 7 1 | 0 0
119    37    37    5 | 0 0 0 16 0 21 | 37 36
```

## The score

Companion's state, all from its own past: log(1 + depth), speed over 5 s, mean speed over 60 s, at 10 m or less or not, log(1 + seconds since its last stay of 5 s or more at 10 m or less, or since the record began). Depth is the median of a sample and the four before it.

Two logistic forecasts, each date foretold from the others: the state alone, and the state with the fast flag. Predictors are standardised on the training dates. Weights: each date 10, shared equally by the ten-minute blocks of each caller (`floor(t5 / 600)` on its own clock), and within a block by its cases. Ridge: half the sum of squared slopes, constant free. **Score: bits of log loss saved by the flag, mean over dates with equal weight.** No abstention.

## What decides

"The opening tells more than the companion's own state" only if **all** hold: mean gain ≥ 0.02 bits; exact one-sided sign flips of whole dates p ≤ .05; mean still above zero without the best date; and p ≤ .05 against 999 rotations of the flags along each caller's own sequence of codas (every caller by its own step, state and outcome in place). Otherwise "not shown".

Attempts to break a pass, all reported whatever they give: companion not sinking at 0.5 m/s only (the distinguishing cases; also the plain counts by date); a bent state model with squares and products; the caller's coda before this one added to the state; measured clocks only; without 061, which has most cases; only codas listed on the companion's tag too; first coda of each block; ridge 0.1 and 10; limits 0.4 and 0.6 s; type 5R1 as the cue; without type 10i; gone from 0, 30 or 120 s, or for 10 min. As a reference that no listener has: the caller's own depth and speed added to the state.

If the gain in the distinguishing cases is not above zero, a pass will be reported as unexplained and not as news to a listener.

## What could this study detect?

Outcomes made up on the real predictors, one fate for each ten-minute block, 400 rounds. The rule without the rotations passes in 1% of rounds if the call tells nothing, in 10 to 12% if the caller is gone after 75% of fast and 40% of slower calls, and in 91 to 93% at 95% and 8%, W02's published strength. So a failure would speak against W02's full strength on the listener's side, and not against a weaker link.

## What it cannot show

The wearer label follows loudness and can name the wrong whale. Seven dates, one place, reused. Nobody knows that the companion heard the call; tags list few calls made at the surface. A gain would be information that is there for a listener, not a reaction and not a meaning. The progress bar does not move either way.

## Notes after the score

2027-01-02, after review. Nothing above was changed.

- **078c.** The cut at 16,316 s has no good reason. We took the tag to have come loose, but it stayed on to 36,143 s, and the record only skips 9 to 17 s at 16,346 s. The planned score keeps the cut. `after.py`, part 10, gives the score with the whole record.
- **T-325.** "All in this study too" holds for its four dates. At least one of its cases, 078c calling, probably lies behind the cut.
- **Simulation.** `--power` went through a set in random order and left out the limit of 0.02 bits. Repaired, with 2,000 rounds, half of W02's strength passes in 13 to 17%, not 10 to 12%. The other rows hold.
- **Not said above:** predictors are standardised with the case weights. "The caller's coda before this one" is the last eligible one within ten minutes.

Second note, 2027-01-02, after the review by @DenisSergeevitch in [#5610](https://github.com/DenisSergeevitch/whales2human/pull/5610). Nothing above was changed.

- **"One fate for each ten-minute block" is wrong.** The cases of a block share one random **draw**. Each case compares it with its own threshold, which depends on its own opening, its companion's sinking and the date. So cases of one block can end differently. 11 of the 61 blocks hold fast and slower openings. At half of W02's strength, with no effect of sinking, 1,980 of 2,000 rounds had at least one block with both outcomes. In the real data one block of 61 has both.
- **The rates are for three of the four requirements:** size, whole dates, and without the best date. The plan said "without the rotations", the page and the printed output did not. `--power-four` now adds the rotated flags: with 200 rounds and 99 rotations all four are met in 0.5% of rounds if the call tells nothing, in 16.5% at half of W02's strength and in 92.5 to 94.5% at its full strength.
- **Where the program is stricter or looser than the text.** A companion needs 66.4 s of record before the first click, not 65. The caller's record must reach 5 s past the horizon. A stay at the surface that begins before the end of the 21st minute counts even if its five seconds end after it. None of this is a change of the program.
- **The outcome cannot see an early warning.** A caller at 10 m or less counts as gone only if it leaves within 60 s. `after.py`, part 12, shows what came later.
- **Rows with several codas.** Lines 176, 293, 396, 860, 1238 and 1340 of S19A hold two codas each, line 396 three, and were not left out. `after.py`, part 11, gives the score without them.

Third note, 2027-01-02, after the merge of [#5610](https://github.com/DenisSergeevitch/whales2human/pull/5610). Nothing above was changed.

- **The simulated outcomes contradict each other.** If a caller is gone after a first call and after a third one within 20 minutes, it cannot be back after the one between, for the two absences cover it. 495 or more of 500 simulated rounds with an effect hold such a course, and the real outcomes hold none. So `--power` and `--power-four` show how the program behaves and not what whales would let us detect.
- **What replaces them:** `planted.py` keeps the real dives and invents the openings. All four requirements are met in 280 of 300 rounds at W02's odds ratio, in 55 at an odds ratio of 4.5 and in 4 if the openings tell nothing. It uses the real outcomes, so it could only be made after the score.
- **What "strength" keeps there** (added after the review by @DenisSergeevitch in [#5635](https://github.com/DenisSergeevitch/whales2human/pull/5635)). `--power` sets the shares gone after fast and slower openings. `planted.py` cannot, because the outcomes are fixed: 216 of 818 cases, 26%, are gone, and 75% and 40% are both above that. It draws openings from the outcome and keeps the **odds ratio** of the source, in expectation. The shares gone change:

| Scene | P(fast, if gone) | P(fast, if not) | Odds ratio | Gone after fast, slower | In the source |
| --- | ---: | ---: | ---: | ---: | ---: |
| W02, 19 of 20 against 2 of 25 | .905 | .042 | 218.5 | 87.8%, 3.8% | 95%, 8% |
| 75% against 40% | .652 | .294 | 4.5 | 44.8%, 15.1% | 75%, 40% |
| Nothing | .500 | .500 | 1.0 | 26.0%, 26.8% | equal |

So the rates of the two simulations stand for the same odds ratios, not for the same shares, and that they are close is no proof of one by the other.

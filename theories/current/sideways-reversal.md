# T-2575 · Does a neighbour moving the other way predict a reversal?

**Sometimes, with little extra accuracy once we know the shared course.** When the other clicking tracks moved against the focal track, its estimated sideways drift switched sign in 178 of 430 forecasts (41.4%). When they moved with it, that happened in 198 of 875 (22.6%). The comparison mixes different speeds, sites and histories. Six observations carried most of the improvement over a model that already knew the focal track and the group course.

A bottom recorder measures changing bearings. Think of a whale moving clockwise around it, then drifting anticlockwise. Even swimming straight past a noisy array can give unstable estimates near zero. A sign change here says little about a whale's actual heading, hearing or intent.

@karasunokami · [#2575](https://github.com/DenisSergeevitch/whales2human/pull/2575) · 24 December 2026 · [First plan, 030f24a38](https://github.com/karasunokami/whales2human/blob/030f24a3836234e47428d1f86613df6604606d16/experiments/sideways-reversal/plan.md) · [Replay](../../experiments/README.md#sideways-reversal) · [Each block and its omission](../../experiments/sideways-reversal/blocks.csv)

## What the extra information buys

[T-1522](../../discoveries/group-keeps-course.md) found little extra information about **mean speed** once older and recent tracks were pooled. [T-2229](unseen-turns.md) looked for shared fluctuations. Here the question is whether a **change of sign** is more predictable by giving the most recent neighbours extra weight. A shifting common course could make those measurements worth more even if nobody responds.

At each cutoff take B's mean sideways speed over the preceding four minutes (at least two usable minutes). Compare its sign with the mean over the next two minutes (one usable minute suffices). The baseline uses B's mean magnitude, its latest motion, whether the latest sign has already switched, and one pooled course. The added cue is how fast neighbouring tracks A move **against** B's previous sign, projected along B's sideways axis. All directions qualify. See the [exact rules](../../experiments/sideways-reversal/plan.md).

Fit on two seasons, predict the third, and repeat. The unit for scoring is a block of dates, joining consecutive listed dates up to three days apart even across stations. Brier error is the mean squared error of predicted probabilities, lower is better. Give each block equal weight in training and scoring. Positive gains favour the extra cue.

| Held season | Blocks | Reversals / forecasts | Opposed | Aligned | Brier gain | Opposition slope per training SD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2017–18 | 10 | 113/434 | 59/139 | 54/295 | +0.0091752 | +0.279 |
| 2018–19 | 13 | 139/433 | 65/155 | 74/278 | +0.0000335 | +0.341 |
| 2019–20 | 9 | 124/438 | 54/136 | 70/302 | +0.0039206 | +0.135 |
| All | 32 | 376/1,305 | 178/430 | 198/875 | **+0.0039835** | |

The planned rule passes as an **exploratory candidate**. Brier error fell from 0.1998660 to 0.1958824. The 95% interval for gain spans **−0.0008912 to +0.0095372** (10,000 within-season block resamples, fixed predictions). Twenty blocks improved. Removing any one and refitting leaves +0.0011846 to +0.0061784. Removing 10 April 2018, just two forecasts, gives that minimum, below the full-sample target of +0.002. The plan required only a positive gain after removal. Dropping the largest block, 317 rows starting 9 September 2018, leaves +0.0040696.

At a probability of 0.5 the baseline caught 103 reversals, missed 273 and gave 75 false alarms. The added cue caught 104, missed 272 and gave 75 false alarms. Both correctly called 854 continuations. The replay lists every error with `--misses`.

* Biggest help, corrected season row 145, 10 September 2018 at second 120. B went from +0.261 to −0.179 m/s with opposition +0.698. Probability rose from 0.306 to 0.501.
* Biggest harm, corrected later row 363, 31 October 2019 at second 120. B went from +0.990 to −0.083 m/s despite alignment. Probability fell from 0.347 to 0.196. Both examples end near zero.

## Trying to disprove it

| Pre-score comparison | Reversals / rows | Brier gain |
| --- | ---: | ---: |
| Add opposition to B alone | 376/1,305 | +0.0158143 |
| Add it to B and older course only | 376/1,305 | +0.0103854 |
| Give B and pooled course the 90° rotated cue instead | 376/1,305 | −0.0008289 |
| Add opposition after calibrating a continuous speed forecast | 376/1,305 | +0.0073854 |
| Primary comparison, latest sign still agrees | 248/1,022 | +0.0042422 |
| Also require both past magnitudes ≥0.25 m/s | 169/758 | +0.0048128 |
| Also require future magnitude ≥0.25 m/s, retrospective only | 104/615 | +0.0040212 |
| Weight predictions by row | 376/1,305 | +0.0003862 |
| Original tables, separate refit | 377/1,296 | +0.0025493 |

The second season barely improved. Rotation did better there (+0.0001826), and adding opposition after speed calibration hurt (−0.0027641). Row weighting produced losses in seasons two and three. The controls cannot establish a distinct reversal mechanism.

### After seeing the scores

[Challenge record](../../experiments/sideways-reversal/challenge.md). No primary rule changed. A duplicate pooled predictor, which weakens its penalty, gained +0.0003853. Adding the older course alongside the pool lost 0.0019907. Refitting after all 496 possible pairs of block deletions left gains of +0.0003057 to +0.0076019.

The three most favourable blocks (10 April 2018, 26 January and 17 March 2020) contain **six rows and 87.9% of the net gain**. Without them the gain is +0.0005329 on fixed predictions and **−0.0001410** after refitting. These dates were selected for influence after looking. This shows fragility, with no significance test attached.

The [echo audit](https://github.com/abarsegov/whales2human/blob/cb4ce4431e8755e7f22bc4cd5d7ac398598470fa/experiments/adeon/echo-check.md) flagged echoes arriving from unexpected angles. All 259 forecast files match the audit by name. There is no track key in the forecast tables, so we required every listed track in a file to have at least 15 fitting echoes. Then we extended that requirement to all listed files starting at the site in the preceding 90 minutes.

| Echo requirement | Files | Blocks by season | Reversals / rows | Fixed gain | Refit gain |
| --- | ---: | --- | ---: | ---: | ---: |
| Current file | 137 | 7, 10, 8 | 173/547 | +0.0040406 | +0.0023588 |
| Current and earlier files | 62 | 5, 7, 7 | 71/211 | +0.0000481 | **−0.0027231** |

Both checks retain 10 April. Both miss the plan's support minimum. Only seven first-season forecasts survive the stricter check. It changes which groups qualify and cannot isolate the effect of bad echoes. Neither check validates a direct sound path.

## What the recordings can settle

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and the ADEON team via NOAA NCEI (2020, [archive and terms](https://doi.org/10.25921/0ysj-0c90)). We used @abarsegov's derived [range correction and echo tables](https://github.com/DenisSergeevitch/whales2human/pull/2272), with the range error identified by @GusevV1987. All three seasons overlap T-1522. The 55 dates are disjoint from [#2569](https://github.com/DenisSergeevitch/whales2human/pull/2569). Individuals may recur. Blake Escarpment contributes 1,273 of 1,305 scored rows. Each version excludes one rounded zero target on 8 October 2018 (corrected season row 401, original 396). The original series has 54 dates and 31 blocks. Follow-up losses before table creation cannot be counted here.

The [source screen](../../experiments/adeon/neighbours.py) selects regular click trains, requires 20 seconds of overlap and median angular separation of at least 5°, and the [pair rule](../../experiments/adeon/heading.py) rejects constant-lag copies at 25% in either direction. A can combine several tracks. Older motion may include B itself. Changing all future signs leaves the computed features identical. Inverting the outcomes of one held season at a time also leaves its primary and calibrated forecasts unchanged. Still, track qualification uses full records, range smoothing can use later clicks and earlier files are selected by start time. The table cannot verify real-time availability, individual identity, audibility or coverage of every minute.

OpenAI Codex wrote the analysis. A separate Codex implementation using complex projections and weighted least squares at each logistic iteration reproduced the counts, gains, interval, omissions and calibrated benchmark. A separate enumeration matched both echo subsets. Astra 6.3 Max challenged the design and flagged joint influence. Reanalysis of these shared observations cannot establish biological replication.

**Next test.** On new encounters, identify the tracks using only clicks available by the cutoff. Verify arrival independently and measure B's subsequent motion with synchronized tags. Exchange complete neighbouring tracks across disjoint recordings matched on site, season, geometry and group size, rebuilding both the pooled course and opposition. A comparable gain with these substitute neighbours would undermine a pairing-specific explanation. That test needs the unpooled tracks.

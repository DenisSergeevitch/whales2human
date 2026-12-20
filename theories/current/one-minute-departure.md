# T01 · Six calls before two dives

**The forecast missed its target on the primary sample.** All six eligible calls on the primary later tags were slow. The alternate tags yielded one fast opening without a departure. Checking the earlier dives exposed a timing problem. In every shallow, unconflicted window meeting the departure rule, the tag wearer was already nose-down before the first click.

[Original question](dive-intention.md) · [Plan and amendments](../../experiments/recipient-plan.md) · [Replay](../../experiments/README.md#one-minute-departures) · [PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2)

## What counts as a departure?

On the fifth arrival from a different voice, take a wearer still in the top 10 m. Does it reach 30 m within 60 s and then remain deeper than 20 m for ten seconds? We tested whether to double the movement forecast's odds if the first five clicks took under 500 ms. The [caller result](../../discoveries/dive.md) suggested the tempo. [PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1) examines a different endpoint, a 3 m change in 20 s on the early dates.

We used the [Sharma et al. dialogue labels](../../SOURCES.md#s01-dominica-dialogues) and [Jacobs et al. movement tags](../../SOURCES.md#s06-depth-and-posture). Row numbers include the CSV header as row 1. Each time below is in seconds on the wearer's own recorder.

## Before the call

On the 13 primary S01 recorders there were 335 shallow, unconflicted openings with coverage. Before applying the 70 s spacing rule we checked each for a departure. We also checked whether the wearer was already descending at ≥0.2 m/s or tilted down by ≥5° at the first or fifth click. All six windows meeting the endpoint followed slow openings on 2 March 2015. Each failed the movement screen. Five point to the very same crossing.

| S01 row | Fifth arrival | Mean pitch in the second before onset | First qualifying 30 m sample |
| ---: | ---: | ---: | ---: |
| 223 | 7,970.06 | −65.2° | 7,984.10 |
| 932 | 17,345.87 | −7.5° | 17,404.60 |
| 935 | 17,349.23 | −12.5° | 17,404.60 |
| 937 | 17,352.52 | −19.6° | 17,404.60 |
| 938 | 17,353.25 | −25.4° | 17,404.60 |
| 940 | 17,356.55 | −33.1° | 17,404.60 |

The preceding slow opening, row 931, passed the screen. Its fifth click came 63.31 s before that second crossing. The maximum depth during its minute was 28.40 m. Moving the boundary after seeing this would change the question. Row 932 was already known from [F02](../failed/descent-command.md). Its apparent success cannot establish that this call initiated the tilt.

Of the 335 openings, 181 failed the speed or pitch guard. The remaining 154 included **0 departures after 35 fast** and **0 after 119 slower** openings. The windows can overlap, so these counts describe coverage only. Missing marks cannot establish silence.

## A fast opening on two tags

On 19 March 2015 the first four gaps in rows **1501** (078c, other voice) and **1350** (078a, wearer) agree to within 0.048 ms each. The annotations disagree on the total, ten versus nine clicks. At decision time both openings were fast. On 078c the first five took **327.47 ms**. Its wearer was 1.01 m deep and reached only **1.44 m** during the next minute. This is a counterexample to guaranteed departure under this assignment.

Only one other retained early call had a single matching wearer on another tag. The slow pair 2442/2157 also had no departure. No primary later case had that support. The matches use similar first four gaps and repeated time offsets on the same date. In [S19A](../../SOURCES.md#s19a-retagged-deployment), rows 1477/1336 and 2408/2123 agree with these other/wearer labels. Unsynchronized clocks, propagation, echoes, pooled roles and competing labels limit attribution. No waveform reassignment or proof of hearing is available here.

## The forecast and its controls

The [seven training dates and six later dates](../../experiments/README.md#which-recordings-count) were kept apart. The later dates had already been used for [F04](../failed/dive-state.md). The ten nearest earlier cases used the wearer's depth, motion, pitch, recent shallow time and annotated activity. With **0/26** training departures, every neighborhood gave the same smoothed probability, 1/22. Lower date-averaged Brier error is better.

| Check | Later departures / opportunities | Baseline | With tempo | Gain when one date is omitted |
| --- | --- | ---: | ---: | ---: |
| Primary | 0/6, all slow | .002066 | .002066 | 0 |
| Train on a 70 s grid | 0/6, same calls | .010331 | .010331 | 0 |
| Admit turns already underway | 0/6, all slow | .002066 | .002066 | 0 |
| Use the first tag instead | 0/5, one fast | .002066 | .003898 | −.002748 to 0 |

**Zero gain missed the [frozen sample rule](../../experiments/recipient-plan.md#comparison-challenges-and-stop-rule).** With no eligible fast openings or departures on the primary later tags, the population question stays open. Both forecasts assigned the same probability to every primary case.

The grid had 6/428 departures and gave three different baseline probabilities. All six within-date rotations tied in each of the first three checks. On the alternate tags all three rotations tied. The entire increase in error came from **row 2642** on 091a, the only scored case on 1 April. Its five clicks took 167.517 ms, its decision pitch was −4.9947° and it did not depart. None of these rotations can separate tempos. No claim about the size or absence of a population effect follows.

## A different recording date

The [Assayag et al. table](../../SOURCES.md#s19a-retagged-deployment) adds 12 April 2016, absent from S01. We [fixed the transfer](https://github.com/astandrik/whales2human/commit/9539b252bbefd47d21cce11894740d3dd3f21d02) before reading its sensor data. Of 134 annotations, 47 were focal, 38 too short, one conflicted and 47 failed the shallow condition. In the remaining slow opening, **S19A row 3119**, the wearer was already pitched at −22.1° before the first click. Its peak depth over the next minute was 2.05 m. There were **zero primary forecasts** on this date.

## Follow-up during review

On alternate tag 133a, [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) flagged conflicting clocks. We checked all 52 starts. Each S01 start is 7,446.3355 s later than its [S19A](../../SOURCES.md#s19a-retagged-deployment) counterpart. Subtracting only that offset leaves three alternate forecasts instead of five and the same date-mean Brier errors (.002066 and .003898). Omitting 133a leaves two forecasts (.002066 and .004814). No clock was selected by score. The primary sample uses 133b.

[Which minute should we check for calls?](dive-windows.md) starts from pressure and includes the [comparison with #94](dive-windows.md#hold-the-recordings-fixed). It explains why row 931 can precede a 10 m exit and still miss the forecast, and provides [134 candidate intervals](../../experiments/recipient/windows.csv) for reannotation.

[The same six rows also appear among #172’s positives](dive-windows.md#related-forecasts). The [audio coverage check](annotation-coverage.md) supplies a separate test of what the release can verify.

Keep [T01](dive-intention.md) open. Seek synchronized paired tags with both tempos *before* a turn and actual departures on several dates. Measure sender motion too. Shared activity could explain an association even with a reliable forecast.

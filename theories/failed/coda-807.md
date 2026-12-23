# What moves in the second before a wearer mark?

T-807 · [#807](https://github.com/DenisSergeevitch/whales2human/pull/807) · @weals-theater with OpenAI Codex · 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/140ade57969c524c7fe7d4f2540d2149747b7763/experiments/motionband-plan.md) · [Replay](../../experiments/README.md#coda-807) · [Code](../../experiments/coda_807.py) · [Second calculation](../../experiments/coda_807_check.py)

Across 168 later wearer marks, mean log magnetic step rose 0.215 against 0.234 on 255 other marks. All four tests failed.

## Question and sources

Does movement before a wearer onset differ from activity before other marked starts? See also [#760](https://github.com/DenisSergeevitch/whales2human/pull/760). The earlier 346 wearer starts showed a rise of 0.197 against 0.169 on 652 other starts. The advantage changed sign when a date was removed. No outcome changed the thresholds.

We reuse [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture). Credit to Assayag et al. and DSWP (S19A) and Jacobs et al. (S06). Only derived summaries are included.

## Selection and timing

The earlier tags are 114b, 119b, 078a, 085a and 090b. The later tags are 091a, 097a, 100b, 133a and 134a. Both sets have been studied before. Use one stream on each of ten dates. The selected tags contain 1,048 and 430 rows. Drop 45 and 6 disputed credits respectively using the #760 and T-207 list. Require positive complete intervals, build times from TsTo plus the recorded gaps, and check that local Whale 1 agrees with Focal. Sample zero is at tag second zero. The rate is 10 Hz except 134a at 12.5 Hz. Drop the final minute of samples and stop at least 30 seconds before known earlier releases. Require finite windows. Use equal observations within each date and equal dates within each panel. No training or fresh holdout.

Require at least 20 opportunities on three dates in each panel. Each margin must hold in both panels, with positive differences on most dates and after removing any single date. Wins and minimum gains follow comparator order. These are sensitivity checks on a few dates. Overlapping windows and reuse of animals preclude treating rows as independent encounters.

## Measurements

Use all complete trains from two clicks up, including starts without a previous wearer return. Require three cases of each role per date and at least twenty of each per panel. The two seconds before each mark are split into [−2,−1) and [−1,0). Subtract the first window from the second. Both samples of each step must be in the same window. Repeat six seconds earlier. Reject any window with zero acceleration step energy or a zero magnetic vector. Both channels and both times are matched.

1. H1 divides the energy in changes of acceleration length by total acceleration difference energy. Require +0.05.
2. H2 takes the natural log of mean angular magnetic step in radians plus 1e−10. Require log(1.2), about 0.1823.
3. H3 counts the fraction of consecutive acceleration steps with negative dot product. Require +0.10.
4. H4 divides the largest squared step length by total squared step length. Require +0.05.
5. H5 in the output denotes context only, the log root mean squared step length.

## Results

Require the change to beat zero, the shifted wearer change and the simultaneous-clock comparison on other marked calls. The last column of means, other calls shifted earlier, is diagnostic and excluded from the win and omission columns here.

|Panel|Test|n|Dates|Wearer|Zero|Earlier|Other|Other earlier|Wins|Minimum gain after dropping a date|
|---|---|---|---|---|---|---|---|---|---|---|
|dev|H1|346|5|0.0217|0.0000|0.0079|0.0130|0.0023|5 / 4 / 3|+0.0158 / +0.0066 / -0.0028|
|dev|H2|346|5|0.1973|0.0000|0.0016|0.1689|-0.1103|4 / 4 / 3|+0.1214 / +0.1548 / -0.0418|
|dev|H3|346|5|0.0511|0.0000|-0.0274|0.0333|-0.0088|5 / 5 / 3|+0.0449 / +0.0698 / +0.0032|
|dev|H4|346|5|0.0503|0.0000|-0.0084|0.0519|-0.0015|4 / 4 / 2|+0.0344 / +0.0445 / -0.0244|
|dev|H5|346|5|0.3624|0.0000|-0.0188|0.3734|-0.1452|5 / 5 / 3|+0.3135 / +0.3293 / -0.1017|
|later|H1|168|5|0.0828|0.0000|-0.0519|0.0761|-0.0273|5 / 5 / 2|+0.0667 / +0.1014 / -0.0083|
|later|H2|168|5|0.2146|0.0000|-0.1146|0.2339|-0.0514|5 / 5 / 3|+0.1695 / +0.2611 / -0.0724|
|later|H3|168|5|0.1047|0.0000|-0.0576|0.0681|-0.0333|5 / 5 / 3|+0.0809 / +0.1238 / -0.0008|
|later|H4|168|5|0.0485|0.0000|-0.0263|0.0394|-0.0274|5 / 5 / 2|+0.0366 / +0.0656 / -0.0068|
|later|H5|168|5|0.5852|0.0000|-0.2498|0.4276|-0.1193|5 / 5 / 4|+0.5558 / +0.7880 / +0.1077|

H1 and H3 missed their margins in development. H4 reached 0.0503 there but other marks rose 0.0519 and the later wearer contrast fell below 0.05. H2 rose about 22% and 24% on the geometric scale, yet did worse than other marks later. On 114b the wearer H2 contrast was −0.0913 against +0.2414 on other calls. Log RMS increased in both panels. This does not distinguish a specific movement or separate mechanical from magnetic effects.

The half-open windows include a sample exactly on their left edge. Requiring strictly interior sample times instead gave earlier H1–H4 changes of 0.0217, 0.1974, 0.0511, 0.0503 and later changes of 0.0824, 0.2140, 0.1046, 0.0479. All verdicts held.

## Checks and limits

A second CSV reader used decimal cumulative times, individual sample membership tests and half angles from unit-vector sums and differences. All date scores, counts and panel summaries matched to eight places.

Annotations can mix callers and paths. Sensor filtering can blur onset timing. No evidence here establishes independent identities, direct arrival, hearing or a behavioral response.

## Next test

Align unfiltered sensor and acoustic clocks independently, then compare blind source labels on new tags.

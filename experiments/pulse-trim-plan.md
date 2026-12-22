# Is trimming a large change in pulse spacing better than predicting a typical value?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [divided-scatter screen](https://github.com/weals-theater/whales2human/tree/a988785afe4110f6d16e88f85cb93c4028e639f5/experiments/interval-atlas/signals)
on [S120](../SOURCES.md#s120-dominica-pulse-intervals) gave equal-date
absolute error .232303 ms after trimming, vs .234633 for the mean
and .247073 for the median in 8,805 blocks on 66 dates. Trimming
beat both in only 32 dates. We have seen these data. The comparisons
below have not been scored.

## A test against a different explanation

In the same workbook order by day, recording, arrival time.
Skip a day-recording key used on multiple sheets. Take disjoint
blocks of ten from the first mark, before removing any bad rows.
Exclude blocks with duplicate times, time steps outside (0,2] s
or invalid or nonpositive estimates. Use the median of the three
period estimates per mark. Immediately after mark five, average
the three smallest of the four absolute period changes. Predict
the mean of the four absolute changes between marks six and ten.
Do not include the bridge step. Conditional on complete data.
Source changes or multiple paths can create large differences.
No implied caller, listener or behavior.

Trimming may simply shrink estimates toward a typical level.
Compare absolute error to the two screen controls, the median
target on all *other* dates, and the midpoint of that median
and the untrimmed mean. Also rotate the trimmed prediction
within date by half the blocks in recording/time order (floor).
Use equal date weights. Retirement if trimming fails to beat
any comparator on the original grid. To advance require ≥1%
less loss than each non-rotated comparison, positive gains
on omitting each date (scores fixed), and the same direction
on blocks starting five marks later. Otherwise leave open.

## Separate measurement check

Use [S19A](../SOURCES.md#s19a-retagged-deployment) on wearer
codas from the 12 screen tags, one tag per date. Require Whale 1,
Focal 1, IDN positive, at least ten clicks, all gaps 10 ms to
two seconds and no same-count wearer credit on another tag that day
matching every gap within 2 ms. Take only the first ten clicks per
row, with ten available pulse estimates in [1,10] ms. Use each
published IPI directly. Exclude duplicate starts. Use the same
absolute losses and baselines within this collection, rotating
in tag-time order. Show dates shared with S120 and repeat on dates
absent from S120. This is a different measurement regime without
three estimators. Require ≥30 cases and five dates for each
comparison, including on nonshared dates for external support.
Any failing transfer stays visible. Do not describe an archive-only
pass as a replication. Show omissions, misses and independent checks.

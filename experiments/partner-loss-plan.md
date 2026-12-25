# T-1215 audit · Does the partner result survive a matched loss?

@Volodymyr4K, with Claude Code · Exploratory audit of [T-1215](../theories/failed/partner-step.md) ([#1215](https://github.com/DenisSergeevitch/whales2human/pull/1215))

## Why

T-1215 fits ridge regression with squared loss and scores absolute error. Its history-only
baseline (0.1416) is worse than copying the previous opening (0.1084). A forecast that
cannot match copying may be a weak place to look for added partner information.

## What has already been seen

The T-1215 page, plan, date table header and every number quoted above. All dates are
spent. This audit's script was not yet written or run. The original script has not been
opened; this is a separate implementation from the page's text.

## Rows

S01 `sperm-whale-dialogues.csv` only (SHA-256 `1856c8bf…`), dates from the tag map in
`closing.py`. No S82R or T-686 quality filtering, so row counts will differ from 413.
Within one `REC`, roles 1 and 2. At B's onset `t`: two earlier B calls (b2, b1) and two
earlier A calls (a2, a1) with a1 ended by `t`, a1 starting after b1, and `t - end(a1)` in
[0, 10] s. All used calls have at least two clicks. Abstain on tied start times, on a third
role starting between `min(a2, b2)` and `t`, and on non-positive pauses.

## Forecast and fit

Target: log(opening of B's new call / opening of b1). Baseline features: log opening b1,
log(opening b1 / opening b2), log(t - end b1), count of all calls in [t-5, t), log delay
since a1 ended (floored at 1 ms). Partner adds log(opening a1 / opening a2) and
log(start a1 - end a2). Hold out one date; standardize on training dates; clip to ±5;
equal total weight per training date; unpenalized intercept; slope penalty 0.05.

Two fits: squared loss (as T-1215) and absolute loss (matched to the score).

## Scores and decision

Mean absolute log error within date, then equally across dates. Gain = baseline − partner.

**Primary** (absolute loss): call the partner terms useful only if all hold:
(1) gain > 0; (2) at least two thirds of dates improve; (3) gain stays > 0 after deleting
any one date; (4) the real partner gain exceeds the 95th percentile of 999 cyclic shifts of
partner features within recording and target role. Otherwise the T-1215 failure stands.

**Secondary, no decision**: copying (zero change) against each fit; the squared-loss fit as
a reproduction. Whatever the result, no listener, recipient or causal claim follows.

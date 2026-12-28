# Does flexible switching forecast a delay better than count-aware alternation or independent levels?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory prediction on reused observations. I have seen the
results of [T-3332](../../theories/current/hidden-arrival.md),
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674) and
[#3790](https://github.com/DenisSergeevitch/whales2human/pull/3790),
including sensitivity to the first mark. I independently checked
the last study. No new model scores calculated. Also checked
[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
on missed observations, [T-3349](../../theories/current/joint-paths.md),
the [chance guide](../../theories/current/chance-summary.md),
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open work. The question here concerns prediction on the observed
schedule. No true labels or independent test dates.

#3674 uses the latest reading of each level. Even noise around one
level can reward remembering two readings, and a regular alternation
can look irregular when some recorded starts lie between the retained
positions. We predict that a switching model will still win with
the same allowance for **elapsed recorded steps, shared time drift
and measurement noise** for every schedule. The hardest alternative
may be two independent draws of the level with no memory of the last
one. There is no attempt to name a caller, forecast behavior,
infer listening, interpret silence or count unrecorded whale calls.

## Keep the windows of #3674

Use [both pinned inputs, credits and SHA-256](../free-path/README.md#inputs).
Name the retagged CSV s.csv and the catalogue pairs.csv in an external
directory D. Dominica Sperm Whale Project, Assayag, Gero, Paradise and
Diamant S19A at aab40e2 and @lemonleks’ #3074 at 986269c. S01 overlaps.
Keep every S19A link, including partial, except links whose endpoint
at either tag repeats within the unordered tag pair before any filters.
Header is line 1. Use tag dates sw119 2014-04-29, sw078 2015-03-19,
sw090 2015-03-31, sw091 2015-04-01 and sw133 2016-05-12.

In catalogue and reverse direction separately, group by the ordered
pair of (Tag, REC, Bout) keys. A visible row needs at least three
clicks and positive finite first nClicks−1 intervals. Its start is
TsTo in seconds as printed, its end the start plus these intervals.
Order eligible visible rows by start then line. At the end of each
visible row mask the linked start and predict the lag y in milliseconds,
1,000 × (other start − visible start). Take the latest six eligible
prior rows in the block starting strictly before and at most 30 s
before the target and ending strictly before the target starts.
Abstain with fewer than six or a tie among selected starts.

Use only the seven visible starts, **positions in this eligible list**
and the first six lags. The positive position differences d count
steps over all eligible starts, even those whose ends exclude them
from the history. Physical time differences h are in seconds.
The two instruments both entered catalogue selection and blocking.
This is conditional masking on known links. The positions do not
count missing, unlinked or invalid rows. No unseen lags, future rows,
other windows, animals or dates enter parameter fitting. No fitting
or tuning across windows. No animal-independent generalization.

## Matched predictive models

The first selected level is zero. At every recorded step flip a binary
level with probability p, using one fixed p per window. Sum over all
64 possible subsequent level sequences, with transition probability
of changing equal to (1−(1−2p)^d)/2. Thus two steps take a strict
alternator back to its old level. Compare the following schedules.

- Single, p=0.
- Strict, p=1.
- Independent, p=0.5.
- Flexible, equal prior on p=0.25, 0.75 and 0.9, the nontrivial
  non-independent choices in #3674.
- Equal prior mixture of Single, Strict and Independent.

The same observation model applies to each. Remove the unknown common
offset by first differences r of the selected lags. For a given level
sequence let v be its first differences. Conditional on parameters
and sequence use a centered multivariate Student t with three degrees
of freedom and scale matrix

```text
s² [D Dᵀ + q² diag(h) + h hᵀ + 64 v vᵀ].
```

D is the first-difference operator, so D Dᵀ has diagonal 2 and adjacent
entries −1. This represents independent reading errors before differencing,
a common random walk with variance proportional to elapsed seconds,
a shared linear slope and one fixed difference between levels. Conditional
on a shared precision drawn from Gamma(shape=1.5, rate=1.5), the four
Gaussian components are independent, with standard deviations s,
qs per square root second, s per second and 8s respectively divided
by the square root of precision. Use equal independent priors
s in {0.25,0.5,1,2,4,8,16} ms from #3674 and q in {0,1,4} for constant
slope through substantial wandering. Same priors everywhere, not
empirical noise calibration. The level difference remains constant
within a window. Clock jumps and missed clicks can violate the model.

For each schedule take the log marginal density of all six differences
minus that of the first five. Integrate all discrete choices **before**
the ratio. Average natural log gains of Flexible against each rival per
date, dates equally. Use the #3674 decision. At least three dates with
at least five targets in each direction, otherwise insufficient.
Retain this predictive rule only if each gain exceeds 1e−9 overall,
after omitting each date, and on a strict majority of scored dates in
each direction. Else retire the claim here. Show individual date scores,
the largest block deletion, worst case and number of windows with skips.
No tests treating windows as independent.

## Diagnostics fixed here

1. Replace d by one for every model but leave h and observations
   unchanged. Also report original-model gains separately for
   consecutive and skipped histories when available.
2. Use the [#3790 alternative target](https://github.com/weals-theater/whales2human/blob/94a28b95bdcf677f36cb245f2aeb93d320fc7fa1/experiments/alternation-cost/anchor-plan.md).
   Keep all windows and positions. Change only links on which no
   maximum alignment can match both first clicks. Use the unique
   median lag on those links, retaining start lags when ambiguous
   or unscored. Apply to history and target. Within each link
   generate click times as above on both tags. Maximize the size
   of an ordered one-to-one partial matching within 5 ms total
   delay range. Require three matches. Median averages the middle
   two for even size. This uses the hidden series to define a
   different retrospective target.
3. Show date-weighted gains without sw091 and sw078, the dates
   affected by reported clock jumps. No other exceptions.
4. Independently reconstruct primary forecasts with a second
   implementation. Verify parity by direct enumeration, time and
   lag translations, and absence of target lag in the history score.
   Check fair comparison by generating small examples from the
   specified priors on a fixed seven-row schedule, comparing expected
   scores under Single, Strict, Independent and Flexible. This checks
   a model, not the biology. No retuning or rescue from diagnostics.

```sh
python3 -I experiments/lag-parity/score.py "$D"
python3 -I experiments/lag-parity/check.py "$D"
```

# T-727 · Even the best delay inside the previous range can add only 1.56 points

[#727](https://github.com/DenisSergeevitch/whales2human/pull/727) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/full-train-window-plan.md) · [Coverage check](../../experiments/full-train-window-coverage.md) · [Code](../../experiments/full_train_window.py) · [Replay](../../experiments/README.md#full-train-window)

**Even choosing the best delay inside the previous train's range
after seeing the answers cannot buy five percentage points.** That
ceiling holds with both clocks guarded too. It is conditional on
the catalog of likely correspondences and a fixed ±1 ms radius.

## What is available

[#660](https://github.com/DenisSergeevitch/whales2human/pull/660)
estimated a calibrated interval for a start. Here use a single shift
to cover **every click** in the next linked train. For each same-date
tag pair, A first alphabetically, take complete positive rows of ≥4
clicks in [S19A](../../SOURCES.md#s19a-retagged-deployment). Match
equal counts and each gap within 2 ms, unique both ways. The labels
are supplied retrospectively. Similarity selection uses the full
target, so this cannot assess detection in a new stream.

At each linked onset on A, freeze the latest previous linked train by
A start within 30 s and complete ≥0.5 s earlier on A. No target lag,
interval or role goes into the shift. Offsets are B minus A at matching
click ranks. A single shift equal to the midpoint of the earlier minimum
and maximum minimizes worst error on **that** train. The last mark may
track change better, and extreme picks can distort the midpoint.

For new offsets ranging from L to H, **all** admissible shifts are
[H−1, L+1] in ms. If empty, even a free choice loses. Otherwise, intersect
with the previous range to bound every rule that stays inside it. This
includes any nonnegative weighted average. Both bounds use hindsight.

## Result

Of 3,933 rows in 23 tags on 14 dates, 3,919 have complete positive gaps
and 3,863 also have ≥4 clicks. Ten same-date tag pairs yield 308 reciprocal
links. No prior for 34, no ties. The 274 remaining decisions reuse 305
links and score 1,424 target marks. Every mark must pass for a hit.

| Date | Targets | Last | Midrange | First | Median | Reverse | In range | Free |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 64 | 54 | 54 | 56 | 55 | 51 | 57 | 64 |
| 2015-03-19 | 9 | 4 | 4 | 4 | 4 | 4 | 4 | 9 |
| 2015-03-31 | 157 | 134 | 134 | 132 | 133 | 134 | 137 | 157 |
| 2015-04-01 | 36 | 27 | 25 | 25 | 27 | 27 | 28 | 36 |
| 2015-04-10 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016-05-12 | 7 | 7 | 5 | 5 | 7 | 7 | 7 | 7 |
| Total | 274 | 226 | 222 | 222 | 226 | 223 | 233 | 273 |
| Equal dates % | | 64.86 | 59.17 | 59.48 | 65.02 | 64.08 | 66.42 | 83.33 |

Reverse moves the same distance from last in the opposite direction.
Midrange gains four trials against last (e.g. lines 2140/2425 to
2141/2426), loses eight (2036/2321 to 2037/2322) and misses another
44 together. Its deficit after deleting any date is 1.11–6.83 points.
Of 48 misses by last, only seven could be fixed within the previous
range. Forty others need a different shift, one has no feasible shift.
Small dates carry the same weight as 157 March trials.

## Guard checks

The sole April 10 case, lines 2912/2956 to 2914/2934, runs **backward**
on B. The onset lag changes by 57.8208 seconds, and target spread is
4.5976 ms. This looks like a false alignment. The primary count above
includes it as planned. The [follow-up](../../experiments/full-train-window-coverage.md)
removes this serious failure in the first check below.

| Check | Trials | Last % | Midrange % | In range % | Free % |
|---|---:|---:|---:|---:|---:|
| B also complete, with or without 0.5 s guard | 273 | 77.83 | 71.01 | 79.71 | 100 |
| Dates with ≥10 trials | 257 | 81.58 | 79.72 | 84.70 | 100 |
| Prior supported by another prior | 246 | 76.69 | 71.37 | 78.24 | 100 |
| Disjoint pairs, earliest first | 136 | 67.24 | 61.88 | 69.48 | 83.33 |
| Same single wearer credit | 91 | 77.44 | 77.75 | 79.00 | 100 |
| Prior ≥6 clicks | 22 | 70.31 | 70.31 | 71.88 | 100 |
| 0.5 ms radius | 274 | 45.54 | 45.03 | 49.49 | 80.73 |
| 2 ms radius | 274 | 77.49 | 75.43 | 77.75 | 83.33 |
| Catalog gap limit 4 ms | 248 | 63.27 | 54.61 | 65.18 | 75.94 |

Here support requires another link starting up to 60 s earlier on
both clocks with onset lag within 100 ms of the prior. Requiring B
completion leaves the ceiling 1.88 points above last. A separate
decimal implementation scored all marks directly, clipping the target
midpoint to the prior range. It reproduced 274, 226, 222, 233 and 273.
No criterion changed. Missing annotations, echoes, motion and switches
between sources remain unresolved. No inference of identity or response.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#513](https://github.com/DenisSergeevitch/whales2human/pull/513) · [#616](https://github.com/DenisSergeevitch/whales2human/pull/616) · [#660](https://github.com/DenisSergeevitch/whales2human/pull/660)

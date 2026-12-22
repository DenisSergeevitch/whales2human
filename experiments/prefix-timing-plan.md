# T02 · Can one clock rate or one misplaced click explain the prefix failures in #303?

@aumkara · 2026-12-21 · Exploratory measurement check for
[shared rhythm](../theories/current/shared-rhythm.md) following
[@weals-theater's #303](https://github.com/DenisSergeevitch/whales2human/pull/303).
OpenAI GPT-6.3 Astra read the [plan](https://github.com/weals-theater/whales2human/blob/4edf1984829ef2fc15bd0ded532feb764c25c8a0/experiments/phase-witness-plan.md),
[result](https://github.com/weals-theater/whales2human/blob/4edf1984829ef2fc15bd0ded532feb764c25c8a0/theories/failed/phase-witness.md)
and local eligibility code. We know the counts, the 12 failing B lines,
the reported range of worst A gap errors (1.4669–10.3661 ms), the
2215/2503 sign reversal and the earlier clock checks. No independent
encounters. No retest of the next gap or change to the 80% rule.

## Rebuild before diagnosing

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) CSV only.
Same three development pairs and [#217](https://github.com/DenisSergeevitch/whales2human/pull/217)
left-minus-right offsets as #303: sw119a/b 1870.1608 s, sw078a/c
2466.83795 s, sw090a/b 1449.71375 s. Decimal nanoseconds, ties to even.
These offsets used complete calls. Test measurement consistency only.

For each left B take the first click k ≥ 3 ending two consecutive
30–300 ms intervals with ratio ≤1.2. Require exactly one other mark
in the closed final interval of B in the same REC, over 2 ms inside,
role A different, click j ≥ 2, prior A mark before the interval and
its gap 30–300 ms. Skip ineligible k. Match B through k across tags
with mutual uniqueness, aligned starts within 100 ms and every gap
within 1 ms. No reuse. Reapply the local test on the right at k.
Check equal j, the same mutual test on A through j and same sign of
the displacement from B's midpoint. Require #303's 93 left decisions,
37 B pairs, 30 local A, 17 A matches, 16 with preserved sign. Show
failures, date counts and reuse of the same A pair. Stop on mismatch.

## Test explanations on the fixed candidate prefixes

For **all** equal-j local pairs, including passing controls:

1. Can a single relative rate map the left A gaps to the right within
   1 ms? Hold correspondence fixed. A constant offset cancels in gaps.
   Intersect the permissible rate intervals across all prefix gaps.
   Compare with a symmetric envelope using the magnitudes reported by
   [#295](https://github.com/DenisSergeevitch/whales2human/pull/295):
   48.8, 335.6 and 20.3 ms/hour respectively. Also allow any positive
   rate separately per prefix, more freedom than a single tag clock.
   Give the smallest achievable worst absolute gap residual. An empty
   intersection even then rules out any affine timing map at this
   tolerance. Feasibility alone cannot identify a clock or sound path.
2. With the original times and rates, can moving **one interior mark**
   of A on just one receiver make every gap pass? Neither the onset nor
   the intervening click may move. Keep all other times fixed. Require
   strict ordering and the same eligible local cue at k on that side,
   including the preceding gap and prior mark rule. Intersect the exact
   integer bounds from both neighboring gaps and the local conditions.
   List every feasible location, shift interval and the smallest absolute
   move. Check a witness by recomputing the local cue and gap errors.
   Do not relabel or rescore: other pairings, earlier decisions and
   other uses of the same mark might change. Report both tests separately;
   never combine corrections.

The explanation that one such change suffices for **every** failed
prefix fails on one counterexample. Otherwise report compatibility only.
Show a concrete case and leave each contributing left REC out in turn.
Give the upper bound imposed by local cue availability and equal index
alone on #303's date rule. No treating correlated marks as independent.
Check the result with a separate reconstruction and numerical or exhaustive
verification. Prioritize specific clicks for independent waveform review.
S01 supplies local roles; these data cannot prove identity or hearing.
Replay: `python3 -I experiments/prefix_timing.py "$S01" --details`.

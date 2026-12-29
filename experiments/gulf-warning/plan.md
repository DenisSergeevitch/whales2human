# Can a recognized train warn of a Gulf companion's departure?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit before scoring

[The two clocks in #3713](https://github.com/ormeilu/whales2human/blob/3d54512d52bcb1160aedb4d07e6a18b889309c78/experiments/two-start-clocks/plan.md)
share no dates with this test, but [#3518](https://github.com/DenisSergeevitch/whales2human/pull/3518)
and [#3150](../first-click-followers/plan.md) share the entire Gulf trio.
If the sound adds warning beyond a shared diving schedule, the tenth mark
should time more departures net of false alarms than a clock started by A's
descent, **without requiring B to click at all**.

I saw the [movement guide](../../theories/current/listener-summary.md),
[T-1362](../../theories/current/first-click-cue.md), [T-1384](../../theories/current/left-before-click.md),
and #3518's seven possible followers, four initiating trains and 56/70
ties with replacement delays. #3518 also tested first marks at other
sites. No scores for this rule seen. Among #3712–17 and #3719–22 I chose
#3713's warning because it met its one-case timing criterion at a one-second
cap (1/2 vs 0/2). Both Dominica starts predated recognition at click ten.
No robust movement gain emerged from that set. #3721's posture comparison
had one fully matched case and the same gain before the call. #3720's
stroke forecast lost overall. Neither their coda types with posture nor
their minute stroke counts are available here. [#3740](https://github.com/DenisSergeevitch/whales2human/pull/3740)
lacked repeated positions and verified reception. No other site's outcome
is used for fitting.

## Instruments and overlap

One spent SWSS encounter, 11 September 2002. All ABC views, plotted
points, other charts and annotations stay together. No new sample,
training, reservation or independent replication. I checked the log,
[requests](https://github.com/DenisSergeevitch/whales2human/issues/1062),
open work and [fault list](../../tools/known-faults.md). Use only:

* Marques and the SWSS/WHOI teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  f35af43, clall.txt SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Like #3713, tag-local listed clicks in seconds, same release and
  ten-mark rule. Take unique sorted sss of sw02_254a,b,c respectively
  plus 40164,37731,38055 s. From [#3150](../first-click-followers/plan.md)
  and [#996](../../theories/failed/gulf-tag-depth-clock.md). Keep times
  ≥55200 local s before any perturbation, one hour after airguns per
  [S174G](../../SOURCES.md#s174g-gulf-trio). None of the three on the
  sonar exclusion list. Uneven buzz coverage, copied clicks and unknown
  completeness mean no silence claim. No other tags or depth at clicks.
* Marques and Thomas, data supplied by Mark Johnson,
  [S344L](../../SOURCES.md#s344l-three-tag-distances) LATTE V2 PDF SHA-256
  `764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963`.
  As in [#344](../measured_check.py) and [#3518](https://github.com/vellitbot/whales2human/blob/c881533c6f9e1fc2499b24912820240f87822dfa/experiments/gulf-first-click/plan.md),
  p.379 Fm0 first three consecutive filled rectangle runs = a,b,c.
  Ordered b left edges define columns from 40182 s by 3 s.
  Depth = (1829.88 − centre y) × 800 / (1829.88 − 1029.55) m.
  No interpolation. Same animal-borne depth quantity as Dominica,
  coarser plotted samples, enough to resolve minutes conditionally.
  Assignment inferred, time and depth biases possible (#996 failed
  its original accuracy test). No subsecond timing claim. Neither file
  has clear separate reuse terms. Verify both hashes, local use only.

## One decision rule

On the three-second grid from 55200 through the final b column, all three
tags take turns as B. One opportunity per contiguous run below 10 m
with at least 21 consecutive points (one minute). Gaps break runs.
At every tick t from the 21st shallow sample through the last, each policy
may ring **once per run**, at its first eligible tick. This uses only the
run so far. The outcome is B reaching ≥10 m in (t,t+120] and staying
there through 30 s after that crossing (11 consecutive samples). Any
such block counts. Require all 50 future samples for every issued
grade. Report missing as ungraded and bound scores with ±1 per missing.
No requirement on B's later marks or another whale's later movement.

* Own history rings at the 21st sample. Schedule rings when any other
  tag A first completes 120 s continuously at ≥10 m (41 samples,
  require a preceding <10 m sample immediately before that run).
  Ring at exactly that completion tick. This gives a two-minute head
  start from descent, the same time scale as the forecast.
* Sound rings on the first grid tick ≥ A's tenth mark + 1 s
  (#3713 travel allowance), with A ≥10 m then. A train begins after
  >300 s since the previous listed mark or at the first retained mark,
  with the tenth strictly before start +60 s. Require start ≥55500.
  As a copy guard, exclude a candidate if B lists marks within ±0.5 s
  of at least eight of those first ten, using only marks through issue.
  This screens gross repeats only. Ties take alphabetical A.
  Recheck without that guard. Also tabulate whether B's depth rose
  by ≥2 m from t−15 to t, then rerun all policies vetoing such
  ticks (earlier movement, even within shallow water).
* Break the timing by delaying every train alarm by another 120 s,
  applying the same rules there. Separately replace the one second
  allowance with 2.5 s, then shift all click clocks together by
  −30 and +30 s at the original allowance, retaining original train
  membership. Report each policy after dropping each tag entirely.
  Retrospective comparator: first mark +1 s instead of tenth +1 s,
  same later train requirement, guard only through that earlier issue.

Score +1 per hit, −1 per false alarm and zero for no warning.
Compare totals over the same runs, including an always quiet score
of zero. Require a strict win over own history, schedule, delayed and
quiet on the full day and every stress except tag deletions and the
retrospective comparator. One nominal tie or loss defeats the rule.
Missing grades that can change the verdict leave it open. Also report
all alerts, misses and repeated credits to one crossing. Recompute
scores from the originals separately. Check decisions on truncated
histories. These are replayed warnings on fitted clocks. The labels
do not establish who clicked, attachment throughout, propagation,
masking, direct arrivals or hearing. Prey, airguns and common dive
phase remain rivals.

## What could this study detect?

A single extra correct warning at equal false alarms can decide this
operational comparison. One independent date gives at best 1/2 for
a favorable sign, zero dates after its removal. Correlated alarms cannot
support a population interval, a claim of no response or a Listener
check. Test only whether the apparent order affords useful warning
on this reused record. No coefficients estimated or thresholds tuned.

Python 3.14 and pypdf 6.4.0, from the repository root:

    python3 -I experiments/gulf-warning/score.py ../clall.txt ../latte.pdf

### 27 December, implementation details before scoring

Start all depth histories at 55200 s. Grid times are multiples of
three. For each of the ten A marks count one match if any listed
B mark meets the inclusive tolerance, allowing reuse. This is a
veto, not source identification. Keep unshifted membership for B
too. The delayed rule uses tenth + allowance +120 s even in stresses.
In the movement veto rerun, a vetoed one-time trigger expires. Later
triggers may still ring. Count a hit against the first qualifying block
and count repeated (B, crossing tick) credits within each policy.
Show the first-mark comparator only on the nominal run. Check prefix
invariance for prospective rules only. Scheduled descent and sound
both require a second tag, with no restriction on which companion
triggers first. A and B here denote list and depth roles.

# Does one clock put a movement on the wrong side of a coda ending?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-286](../../theories/failed/sudden-move.md) from the
[movement guide](../../theories/current/listener-summary.md).

On the same 090a/b encounter as #286, [#1940](../../theories/current/cross-view-callers.md)
and [#14](../../theories/current/paired-descent.md), a first above-threshold
sample between the projected and locally marked last click would distinguish
a single catalogue correction from timing the end at the receiving recorder.
#286 already uses local marks. Test whether a shortcut would change that order
and whether even the local POST label counts movement already underway.
[#2396](../coda-jerk-corroboration/) tests motion classification,
[#3435](../../theories/current/common-tag-clock.md) geometry and
[#4091](https://github.com/DenisSergeevitch/whales2human/pull/4091) frequency
content. None supplies the joint count of order changes under one clock path.

One spent development encounter, 31 March 2015, the largest contributor
to #286 and the largest full-day lag range of its linked pairs in #1940.
Hold 090c, all alternate labels, overlapping excerpts and April 1 together
with it. Use only 090a/b, no fit, reservation or independent test. Dropping
the group leaves nothing. I read published counts, faults, lag summaries,
the CSV header and pairing format before this plan. No movement scored.
No progress check possible. This can settle a timing shortcut on this record,
not the probability of response.

## Reconstruct the parent

Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) dialogues
and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2 MATs
as pinned in ../inputs.sha256. S01 has no separate table terms, link only.
Use sw090a/b REC prefixes for the date to avoid date aliases. Replay
[the original](../sudden_move.py) on these two tags only, as follows.

* First mark = TsTo, then add all nClicks minus one ICI fields. Flag both
  role-1 rows across tags if equal counts and all gaps within 2 ms inclusive.
  For each B role >=2, first s and last e, drop if any flagged B click lies
  in [s-32.1,e+2]. Sort by s then CSV line (header 1) per B.
* Sample k(t) = floor(10t), zero based. Span from k(first start -600)
  to k(last end +600), clipped to file and on 090b through 32455 s.
  Require k(s-4.1)-99 through k(e+4)+20 inside, finite sensor windows
  (assert all finite there). Skip if s-2.1 < previous accepted e+2.
* J[i] = 10 times Euclidean norm of A[i]-A[i-1] in native tag coordinates
  at 10 Hz. High means strictly above the linear 95th percentile of
  finite J in span excluding i=0. Only an outcome definition. Count any high
  at indices k+1 through k+20 after e (POST) and s-2.1 (PRE).
  Also count any low-to-high crossing in those windows, and whether the
  first high continues a run present at k. Check the original 234 and
  rounded PRE .449, POST .406 before interpreting.

## Same ending, two marks

Use the [#3074](../../tools/coda-pairs.md) dialogues rows of
tools/coda-pairs.csv (SHA256 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b).
Keep 090a/b pairs with neither part nor click_twice flag, equal count >=3,
every gap within 2 ms, range of corresponding mark differences <=5 ms,
all gaps >=15 ms. Use all such pairs for timing anchors regardless of
role or spacing. For targets require B accepted by #286, opposite tag A
role 1 unflagged, neither final mark within 5 ms inclusive of a mark in a
different row on its tag. Require both rows from start - 10 to end + 10 s
inside [0,36851] on a and [0,32423] on b per [wear estimates](../behaviour-labels/deployments.csv).
Ignore derived posture and false startup pressure. Use no missing mark as
silence. These are annotated arrivals, possibly echoes. No independent
direct path, audio latency, clipping, masking or physical source check.
The local roles are provisional. Treat every comparison as recorder timing.

Project the other end onto B with a minus b = 1449.715 s (#1940 all-day
median, a counterfactual shortcut). On the same targets compare POST and
the order of **each** new J crossing versus e, counting a sample at the
mark as already observed. Primary score is calls with any order change
between the two clocks. Expect at least one, fail at zero. Show both
directions, examples and sample margins. Check if the entire preceding
100 ms difference interval also switches sides (strict separation).
Repeat the ordering with B motion displaced by -10 and +10 s (read J at
i-100 or i+100), breaking immediate alignment within the same recording,
and at ±1 sample for uncalibrated sensor lag. No significance inference.
An ongoing movement, contact or shared activity may explain any high.
Retrospective endpoint audit only. Identifying the final click, fitting
clock bounds and spacing exclusions all use later information.

## Whole-record alternative

Write x for 090a seconds, y for 090b seconds. Admit any map y=x-d(x)
with |d(x)-d(z)| <= 20 ppm times |x-z| (#3074 rate scale).
At **every** clean paired last mark require |d(x)-(x-y)| <= 20 ms,
a sensitivity budget covering about 30 m of path difference at 1500 m/s
including marking error. Repeat at 200 ms (#3074 search scale). Neither
is a hardware bound. Report infeasibility, never drop offending anchors.
No direction constraint from unverified wearer labels.

For B=b compare x-d(x) to each crossing time on b. For B=a compare
the inverse projection of y to each crossing time u on a by comparing
y with u-d(u). Count each target once if any order changes vs local.
Check crossings within ±0.21 s (200 ms divided by 1 minus 20 ppm fits).
Minimize and maximize the count jointly. At ordered constraint or query
times expand reachable offset intervals by the rate allowance, intersect
anchors, split at comparison boundaries, keep unions per score. Preserve
open ends. Cross-check with a separate enumeration of feasible choices
on decisive events using pairwise slope inequalities. Compare the sum of
individually possible switches. A zero lower bound rules out compulsory
changes, even if a fixed correction flips a sample.

Replay with Python 3.11+, NumPy and SciPy from repo root:
`python3 -I experiments/jerk-order/score.py "$D"` with S01/ and S06/ under D.

# When the third voice starts, how far through its own call is B?

25 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Parent #3047](https://github.com/DenisSergeevitch/whales2human/pull/3047)
reported 1/6 versus 30/39 next starts after a strictly third number
versus a repeat. Both FORK entries were during its own coda. The
retrospective split by the last click left one comparison for FORK.
On these same Dominica recordings ask which repeat could have stood
in at the **same point in B's rhythm using the prefix alone**.
Check the wearer's own restart separately from the identity of the
next starter. A third voice may suppress B's return. Or the two
comparisons sample different points of B's series, with more
competitors for the next turn.

[#256](../../theories/failed/interrupted-yields.md) tested delay
after overlap. [#2506](../../theories/failed/called-over.md) required
B to continue. [#1637](../../theories/failed/three-cadence.md)
measured pair cadence and [#386](../../theories/failed/voice-reply.md)
used pulse spacing. Here require a real outside start on both sides
and distinguish a new number from an established partner.
Open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
checked. No holdout. Known before plan: prior outcomes including FORK
delays and near ties, and a prefix inventory (zero of six same-block
matches, three with same-tag matches including both FORK entries).
Calipers proposed after that inventory, before the new matched scores.
We can audit identifiability, not claim absence or progress.

## Decisions

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, dates
from [S01](../../SOURCES.md#s01-dominica-dialogues) 7228c8e and
[T-1632](../behaviour-labels/README.md) derivatives of
[S06](../../SOURCES.md#s06-depth-and-posture) v2. Reuse all together.
April 16, 24, 29 of 2014, March 2, 19, 26, 31 and April 1, 7, 10
of 2015, April 12, 24 and May 12, 13 of 2016. Group views by date.
Link codaNUM2018 as text removing trailing .0, normalize / to -
and use most frequent linked date per Tag (first encountered on
ties), from [T-865](../lead_placebo.py). Exact decimals. Form clicks
from TsTo and first nClicks−1 ICI fields, stopping at 40, blank or
nonpositive. Complete if nClicks ≤40 with all these gaps. Order
starts by time then CSV line.

* Unit is one Focal=0 (other) start at t unique at that time
  on its tag. B = Focal=1, one wearer IDN other than 0 or 9999
  on that tag. Require on_whale_s ≤ t−7 and t+4 < off_whale_s
  (T-1632 raw seconds, tag and year). FORK = 5151. Within block
  (Tag, REC, Bout), require no unknown Focal and exactly one outside
  Whale number A in **all** starts strictly before t. Require B
  and A in (t−7,t), with B the unique latest start b. Current
  number A = repeat R, different = third C. Rebuild the
  [strict subset](https://github.com/weals-theater/whales2human/blob/c8db19a7b96acbc4eb0037af9d56e41ba27b4afa/experiments/third-entry/order-plan.md).
  No minimum block age. Labels and call boundaries retrospective.
* Match each C to **all** R with the same count k of clicks
  strictly before t from the last B, age t−b within 250 ms and
  gap since the latest B click within 100 ms inclusive. No last
  click, eventual duration or future outcome needed to match.
  Primary in same block. Secondary anywhere on same tag including
  same block. Count support before any outcome exclusions.
* Primary Y = marked B restart within four seconds of t. First
  subsequent Focal=1 in (t,t+4] before any unknown Focal wins.
  Ties with unknown are unknown. Score 0 only with no B or
  unknown in window and a further block onset in (t+4,t+34].
  Else unknown. As in #3047, among known Y also count Z = 1
  for a unique first start by B in (t,t+4], zero otherwise.
  For Y, split Z=0,Y=1 (someone else first, or a tie) from Y=0.
* For each endpoint take C minus mean of known R per entry with
  known C and ≥1 known R. Average equally by entry within day,
  then equally by day. Controls may recur. Report FORK separately.
  Bound Y by filling unknown C as 0 and R as 1, then the reverse,
  retaining all matches. Show leave-one-day and leave-wearer-out.
* A lead for yielding needs Y difference ≤−0.10 (one fewer in ten)
  and Z negative on the same-block comparison, negative Y on
  two days with ≥3 matched C each, on each date omission and
  without near-shared clicks. Same rule on FORK. If support
  cannot meet the rule even with perfect labels, report that fact.
  No power to claim a null. Everything below is diagnostic only,
  no winner selected from multiple windows.

## Other clocks

1. On the same matches measure time to the next B through 12 s
   capped at 12. Require t+12 < off. Score elapsed time if
   observed by then before unknown. Score 12 only if no B or
   unknown in those 12 s and a later start in (t+12,t+42].
   Else leave unknown. Compare C minus mean R. Count returns by
   two, four, six and eight using the corresponding h instead
   of four (apply t+h < off). For a retrospective clock use
   max(t, end of previous B) instead of t, horizon 4. Require
   complete B and no new B or unknown after t through that clock,
   and recheck attachment. Report activity during the remaining
   part of B separately. This condition uses future clicks.
2. Can an apparent immediate stop be tested? Count any remaining
   click of that same B in (t,t+0.4] and separately in
   (t+0.15,t+0.4], on complete B only. Show the mechanical
   consequence of first conditioning on end > t: at least
   one later click is then guaranteed. Stratify by a gap ≤400 ms
   before t on both sides to separate calls already far in the past.
   No inferred reaction latency or acoustic receipt.
3. At the same elapsed age as each C place a fictitious decision
   on each other B start on that tag, inside its own block.
   Rebuild the same strict two-number history, no start at that
   instant on the tag, that B must be the last, same k and gap
   within 100 ms. This is B's own pace benchmark. Compare within
   and outside the target block separately, report Y and capped
   wait. Allow later outside calls. Same-block earlier controls
   condition on reaching the later C. No assumption of silence.

## Attempts to break it

* Show same-block and same-tag support with no calipers, k only,
  age only, k with age, and all. Enumerate the minimum multiplier
  of both tolerances needed for each C at fixed k. Also try half
  and twice both tolerances, 15 s and 30 s histories, and those
  two plus 7 s allowing either latest role (unique latest start,
  use latest B). History changes lower attachment bound only.
  Try ≥2 previous starts each of A and B in history, ≥7 s of
  block history, same preceding A and B counts, same dive phase
  at t from T-1632 (start_s ≤ t < end_s, drop missing).
* Mask later clicks and check unchanged prefixes. Count B
  clicks and measure last gap at t−1 ms and t+1 ms separately,
  holding starts, age and Y fixed. Drop cases without a prior
  click. Positive shift is retrospective. Exclude C and R if
  any entering click lies within 1 ms inclusive of any known
  click in the 7 s start history, then separately if any of latest A, B
  or entrant bears a T-865 duplicate flag (other tag on date,
  at least one wearer, same count and observed gap count, gaps
  within 2 ms inclusive). Separately match only to earlier
  blocks (all R block starts before t), and later blocks
  (all after t). Neither proves coverage or independent identity.
* Compare Y on the same scored C against all repeats in that
  tag as well as the matched ones. Give best and worst scores
  picking one available known repeat per C, reuse allowed.
  Count repeated control rows.
* For FORK on 19 and 26 March inspect independent physical context
  on [S06](../../SOURCES.md#s06-depth-and-posture) sw15_078a and
  sw15_085a, release hashes. Use [#2428](../../tools/s06.md)
  faults and end repairs, p at sample i stands for i/fs, no offset.
  For each C and matched repeat take median depth in [t−1,t),
  [t−5,t−4), [t+3,t+4) and [t+9,t+10). Missing or nonfinite
  samples invalidate a window. Report depth change before and
  after separately and min depth [t−7,t+12). Flag any value
  below 2 m following [#1487](../../theories/current/deaf-surface.md).
  Recheck at ±1 s. Compare only repeats with prior median depth
  within 10 m and previous four-second change within 2 m inclusive.
  These are sensitivity bands, not a claim of movement or intent.
* Already known from the independent metadata audit: both FORK
  anchor triples also appear in S01 dialogues. [S58B](../../SOURCES.md#s58b-spectral-labels)
  names B only. T-1632 labels surface and shallow respectively.
  On 19 March the two B and C click pairs closer than 0.1 ms
  have identical within-click pulse intervals. In a retrospective
  stress test for every C and R, discard entrant clicks within
  1 ms inclusive of the last B, move the decision to the first
  remaining entrant click if ≥3 remain. Require no intervening
  or tied new start in the block, rebuild prefix and compare
  to the original. Never infer the true owner of a shared click.

Use Python 3.12 from root, D containing S01, S19A, S06 and S58B.
Run `python3 -IB experiments/third-phase/score.py "$D"` and
`python3 -IB experiments/third-phase/depth.py "$D"`.
Independent implementation of prefix matching and return contrasts
from CSVs. Keep raw tables, sensor files and event times external.

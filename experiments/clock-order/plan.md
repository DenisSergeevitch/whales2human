# Can two overlapping rhythms share any change in speed?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory measurement study under [T02](../../theories/current/shared-rhythm.md).
[T-269](../../theories/current/tempo-following.md) and
[#2712](https://github.com/DenisSergeevitch/whales2human/pull/2712)
leave room for shared tempo. [T-2332](../../theories/failed/tempo-news.md)
measures agreement around the second onset. We test a limiting account
of *all* the timing within two overlapping codas. Even if the common
pace can speed up and slow down arbitrarily, do the same two roles
also need separate changes? [#3060](../../theories/failed/interior-click-order.md)
compared two recordings of one event. Here both repetitions come from
one tag. [#4004](https://github.com/DenisSergeevitch/whales2human/pull/4004)
instead compared separately normalized calls with possible missing clicks.

## Two predictions from the marks

A and B have different fixed templates of increasing click positions,
one per local role and form. In each overlap give each role a free
onset. Apply **one arbitrary strictly increasing function** to the
combined times. It can change without limit within and between
overlaps. In the second model also allow an arbitrary positive scale
for *each* template *each* time before applying the common function.

Compare two overlaps p and q with the same two templates. A cell (i,j)
is + if A's click i precedes B's j in p and follows it in q, and −
for the reverse. Require both separations strictly above twice the
allowed error per mark. A chain increases strictly in both indices.

1. **Rigid.** Opposite signs on a two-cell chain force opposite
   containments of the same two spans. They contradict fixed lengths.
2. **Separate rates.** Three alternating signs on a chain force
   opposite changes in the A to B rate ratio. They contradict even the
   second model. Check both statements by proof and synthetic examples.

The unit is one unordered pair of overlaps on four distinct rows.
Count units with at least one chain of each kind separately. I predict
the first obstruction survives omission of any one date group at
±2 ms per mark. For the stronger obstruction I predict at least one
unit at ±2 ms on the full panel. Each fails if its count reaches zero
there, including empty support. Absence leaves feasibility open. No
combined verdict. There is no future event, listener, horizon or
assumption of hearing. Variable production, mistaken marks or labels,
and changes of propagation time are serious alternatives. No result
could exclude a shared influence plus individual variation.

## Fixed observations

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the pinned
retagged CSV at aab40e2. I know the reused Dominica data, fields, role
and tag counts, prior overlap and mark audits and results above. I have
not scored these signs. Use the following tags, one per day chosen by
most rows with known Focal, no clock offsets. Treat sw090a and sw091b
as one group for omissions. Otherwise each tag is a group.

```
sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b
sw097a sw100b sw103a sw115b sw133a sw134a
```

* Number lines from header 1. Within Tag, REC and Bout, require
  nonempty keys, numeric Whale, Focal 1 for A or 0 for B, and
  nonempty guy_coda_type. Require integer nClicks 3–41, all first
  n−1 ICIs at least .015 seconds and subsequent slots blank or zero.
  Use TsTo plus cumulative ICIs in decimal seconds, ignoring Duration,
  history, derived pairs, Date spelling and row order.
* Use every A,B with distinct Whale and a positive overlap from
  first to last marks. Remove pairs with any cross-role marks ≤2 ms
  apart, prompted by [T-2524](../../theories/current/second-voice.md).
  This is an extra screen against duplicate marks. It cannot identify
  echoes or miscredit. Compare all pairs of these overlaps in the same
  Tag, REC and Bout, requiring exact agreement on Whale, nClicks and
  guy_coda_type for A across repetitions and separately for B.
  Never join across [bouts](../../theories/current/one-name.md).
  Set p to the earlier A line number for displaying signs.

## Checks and interpretation

* Repeat singly with the 2 ms duplicate screen removed, with
  decision_tree_coda_type replacing guy_coda_type (including eligibility),
  ignoring type entirely, dropping sw061b, and keeping only overlaps
  with neither row overlapping any other eligible row in the same Tag,
  REC and Bout. For that last check count positive overlaps before the
  duplicate or distinct-role screens. In addition report the first
  obstruction using just the first and last click of each call.
* On the main panel vary the error over 0, 1, 2, 5, 10, 20 and 50 ms.
  For each chain half the smallest of its absolute separations is
  its error limit. Report the largest limit, counting an empty set as
  zero. Give source pointers for the strongest examples and tabulate
  each date group. Report distinct rows supporting comparisons.
  At 2 ms compute the minimum number of rows touching every obstructed
  unit separately for each model. Minimize exactly over sets of lines,
  holding eligibility fixed. This bounds necessary exceptions. It need
  not restore feasibility. Shared rows and dates preclude counting
  comparisons as independent.
* As a check on ordinary variability, keep every eligible row's onset,
  duration and role. In each Tag, REC, Bout, Focal, Whale, count and
  type group permute normalized click positions as whole vectors,
  including rows without overlaps. Scale back to recipient duration.
  Rebuild pairs including the duplicate screen. For 999 shuffles use
  Python Random(4004), one stream, groups in first appearance order,
  fresh lists in CSV order each time, random.shuffle on each list.
  Report median and ranks 25 and 975 (one-based) of both counts at
  ±2 ms. This comparison breaks local ties between shape and partners.
  Exchangeability within bouts is uncertain. No permutation significance
  claim or decision based on it.
* Check both claims on generated examples with and without the extra
  scales and after a shared nonlinear change of time. Independently
  recount the main signs using direct span comparisons. The 2 ms
  allowance is a stress test, not a calibration. A new test would
  require resolved emitters and complete click trains with arrival
  uncertainty measured. No discovery or stage change requested.

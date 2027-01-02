# When can we put a moment on the listener's calendar?

2026-12-23 · @aumkara with OpenAI GPT-6.3 Astra · Exploratory timing
audit of @yesetsissenov's [T-1816 plan](https://github.com/DenisSergeevitch/whales2human/blob/586c421711ff435f25b3fe65974ddde67d79de41/experiments/listener-plan/plan.md),
steps 1, 3, 4 and 7. The question is whether the same moments can be
selected with only the coda ends available at decision time. I have
seen the plan, code, published counts and power examples, and earlier
movement studies including [T-1667](../theories/current/listener-map.md)
and [T-1272](../theories/failed/overlap-turn.md) on overlapping dates.
No new encounter or withheld date. No listener outcome, fit, association
score or simulation of a reaction here. Leave the planned run to its owner.

The proposed forecast at second t uses recent listed codas of other
whales to explain movement of the tag wearer over 10 and 60 s. A
completed long exchange could select times differently depending on
whether there was a recent coda. Another possibility is that the
earlier ends alone suffice. If removing all ends at or after t changes
membership even once, membership cannot always be established from
the earlier ends alone under this rule. That need not invalidate a
retrospective association conditional on long exchanges.

## Reconstruct the calendar

Use the following fixed rows from T-1816, one tag per date. Last
column is the expected count and cap. The extra training date
2014-04-24 has no role. Dates share individuals; keep all other
views, including S01 and S14, out of the count.

| Date | Tag | On | Off | Other | Own | Moments |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 14_106a | 9925 | 30598 | 20 | 23 | 31 |
| 2014-04-29 | 14_119b | 0 | 31572 | 40 | 54 | 59 |
| 2015-03-02 | 15_061b | 0 | 26738 | 857 | 406 | 793 |
| 2015-03-19 | 15_078a | 0 | 35538 | 112 | 70 | 102 |
| 2015-03-26 | 15_085a | 0 | 34153 | 227 | 199 | 291 |
| 2015-03-31 | 15_090b | 0 | 32423 | 255 | 40 | 180 |
| 2015-04-01 | 15_091b | 5373 | 29500 | 74 | 54 | 103 |
| 2015-04-07 | 15_097a | 0 | 23060 | 29 | 15 | 41 |
| 2015-04-10 | 15_100b | 0 | 33917 | 115 | 55 | 96 |
| 2016-04-12 | 16_103a | 0 | 22118 | 87 | 47 | 132 |
| 2016-04-24 | 16_115b | 0 | 2908 | 37 | 7 | 38 |
| 2016-05-12 | 16_133a | 0 | 22222 | 20 | 30 | 27 |
| 2016-05-13 | 16_134a | 0 | 13194 | 25 | 17 | 30 |

- [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag et al.
  (2026), same table as S14. From `Date`'s last two characters,
  underscore and `Tag` after `sw`, keep these tags with `Focal`
  present. Start `TsTo`, end start plus `ICI1` through `ICI40`
  (empty zero), decimals rounded only at the end to microseconds,
  halves up. Sort by start, end, Focal and kind (first matching
  rule: type starts with 1+1+3, starts with 5R, four clicks, at
  least six clicks, remaining). Drop starts less than 10,000 µs
  after their immediate predecessor even if it was dropped. Keep
  start ≥ on and end < off. Freeze this cleaned list: an optimistic
  assumption about annotation. Focal 0 = other, 1 = own. Neither
  identity, reception nor silence follows from those labels.
- [S06 v2](../SOURCES.md#s06-depth-and-posture), Jacobs et al.
  (2024). Coverage only. Use `sw` plus tag plus `prh10.mat`
  (`prh13.mat` for 134a). With sample rate f, take rows nearest
  i·f/10, halves to even, i from 0 to floor(length(p)/f·10)−1.
  Discard indices beyond the file, then incomplete ten-sample
  seconds. With n whole seconds, a second s is fine if
  10 ≤ s ≤ n−12 and p, pitch, roll and head are finite throughout
  seconds s−10 through s+10. Last deep = last second whose first
  sample is finite on all four and p > 5, or 0 if absent. U =
  min(last deep, off−5). Hold these masks and the on/off estimates
  from [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632)
  fixed even in prefix checks. They use follow-up information.
- Combine ends in time order. Break at gaps strictly over 60 s.
  From first end a to last b of each exchange, use r = floor(a)+5,
  then every 5 s through floor(b)+5. Require r ≥ 40, r+60 <
  min(n−12,U), fine throughout r−25 through r+59. Require at least
  16 such r in the exchange. Lower each to t = 5·floor(r/5), take
  unique t, require t ≥ on+45 and t+65 < min(off,U); exclude
  t−10 ≤ 3999 ≤ t+31 on 078a. Require the table counts exactly.

## Tests

1. For each retained t find the first end at which the prefix
   gives this t using exactly the same rules. Within its exchange,
   both r and the sixteenth eligible r must be covered, so take
   the first end ≥ max(r, sixteenth r)−5. For duplicate t take
   the earliest witness. Check by actually cutting the end list.
   Count witnesses before t, in [t,t+10), [t+10,t+60), and at
   or after t+60; also count exact ties at t. Among late witnesses
   separate those still needed if the 16 rule is removed (r itself
   needs an end) from those delayed only by that rule. Cross by
   any other end in [t−5,t), the main cue, and any own end there.
   Report a locator with the longest wait (earliest date then t
   breaks ties). If an end outside that window can support t using
   only earlier ends, give a counterexample to the timing argument.
2. Compare the share lacking a witness before t among moments
   without the main cue minus that with it. Expect a positive gap.
   Report pooled, each date, without 2015-03-02 and range leaving
   each date out. Empty strata are undefined. These are census
   counts, with no independent-trial assumption.
3. Check how unusual the counts are under T-1816's own shifts.
   Use NumPy `default_rng([20270101, YYYYMMDD, 0])` per date. In
   each round draw integer microseconds 60,000,000 to 600,000,000
   inclusive, positive if the next `integers(0,2)` is 1, negative
   otherwise. Move all other starts and ends, keep complete codas
   on tag as above. Accept at least 3 and at least 70% retained,
   redraw at most 200 attempts total. Keep own fixed. Reconstruct
   moments. If fewer than 16 start another round; otherwise draw
   `integers(0,max(count−cap,0)+1)` as start of the contiguous
   slice of up to cap moments. Inspect witness times before this
   slicing, count on the selected slice. Require 999 accepted per
   date in 5,994 rounds. Pool copies of the same index, report
   25th, 500th, 975th sorted gaps and counts ≥ observed gap,
   with and without 2015-03-02. They describe the comparison, not
   a test of movement. Do not select or drop any shift by its gap.
4. As a prospective alternative for future studies, on the same
   5 s grid require the last strictly earlier end to be at most
   60 s old and the first end of its exchange at least 80 s old
   (16 steps). Apply the two sensor screens above directly at t,
   including the spike exclusion, as follow-up screens. Tabulate
   overlap and additions by cue on the original dates. This
   changes the population. Never use it to rescore these whales.

Recount independently, including artificial streams spanning the
60 s boundary and exact ties. Keep all data outside Git. Only
coverage and annotation times enter these checks.

## 2027-01-01 · Check against the published version

The original plan (`1eb517413`) and counts (`899750282`) preceded
the [T-1816 result](https://github.com/DenisSergeevitch/whales2human/blob/514c8e6ad1e19ebe778febd87eb4511f0358f6b7/theories/failed/heard-codas-next-move.md).
We have now seen that result and the counts by date above. This
replay asks whether the selection issue applies to the published
calendar. Keep the 13 dates, original S19A, tag limits and all rules
fixed. Check the final plan's steps 1, 3, 4 and 7, and reproduce the
counts. Leave the movement scores alone.

One additional check on the existing date table, specified after
seeing it: is there still a wait of at least a minute outside the
tags touched by the following corrections? Omit a date if **any**
line in [T-4592's list](https://github.com/DenisSergeevitch/whales2human/blob/78e117a12fc76c663f2fe64a19130b7ba9284e06/experiments/s19a-rows/rows.csv)
maps to its scoring tag in the original S19A (header is line 1),
even if that row would be filtered out. Also omit 115b and 134a,
the two scoring tags with proposed later cutoffs in
[#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572),
and 2 March 2015, where [#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)
questions the conversation boundaries. Sum the first three count
columns over the remaining dates. If none remain, this check is
unresolved. It cannot give counts for a corrected 13-date sample.

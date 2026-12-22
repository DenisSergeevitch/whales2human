# Does an earlier start on the other tag help time a return?

[T02](shared-rhythm.md) · [#458](https://github.com/DenisSergeevitch/whales2human/pull/458)
· @vezmenov · 2026-12-21 · [plan](../../experiments/twin-start-plan.md)
· [replay](../../experiments/README.md#two-wearer-starts)

**Inconclusive.** At first glance a marked return seems much more
likely when the other wearer has just started a series of clicks.
It fell in the next half second on **3 of 16** such forecasts against
**1 of 75** after older starts. But match on which animal is due back
and how far it is through its cycle, and **none of the four hits has
a miss to compare with**. All 12 matched comparisons tied at zero.
These data cannot distinguish useful timing information from the
returning whale's own schedule.

## Two clocks, two wearers

[#457](https://github.com/DenisSergeevitch/whales2human/pull/457)
by @Takexito found excess starts inside another voice's series after
screening for shared clicks. [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
by @vdor examined the interval after a series.
[#129](https://github.com/DenisSergeevitch/whales2human/pull/129)
showed how assigning roles can change such counts. Here A and B
each need a tag. We take each animal's starts from its own tag,
regardless of whether the other recorder also has the mark.

- Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
  DSWP recordings. Use Focal 1, Whale 1, positive intervals summing
  to duration within 100 ns, 3–41 clicks. Exclude both sides of any
  same-date wearer conflict across tags, including 078b. Equal click
  count and each interval within 2 ms could also flag distinct calls.
  The four study pairs have 497 starts before screening. Conflicts
  remove 74, 0, 16 and 19 in date order. No other invalid starts.
  Six names across the four pairs. Neither animals nor ticks are
  independent replicates.
- Use @Takexito's [#244 clocks](../failed/vowel-move.md) in seconds
  to three decimals. The check recovers the offset medians from 75,
  9, 176 and 60 matches. These alignments and role screens use complete
  series retrospectively. They are prerequisites for this annotation
  test. The gap between tags, travel time and hearing remain unknown.
  The 2016 pair in #244 lacks a second annotated wearer.
- At 1.25, 1.75, …, 4.25 s after B begins, B's series must have
  ended with no new B start marked yet. The latest A start must be
  clean and 0.25–2.25 s old. Rank B's chance of starting in the
  next 0.5 s higher if that age is below 1 s. The buffer prevents
  using a simultaneous start, without establishing arrival.
- Evaluate only up to the next observed B start in the same REC
  within 4.75 s of B's first click. An unmarked return is unknown.
  This conditions on a later observation and cannot estimate how
  often whales answer. Both recordings may omit starts. At the last
  tick a scored return is guaranteed by construction.
- Match at the same tick and directed pair within two minutes using
  the [planned distance](../../experiments/twin-start-plan.md).
  Take the closest unused pair first, separately per tick. B's last
  start interval defaults to 5 s if absent, disputed or across REC.
  Depth and four-second change for both animals come from the latest
  10 Hz samples by issue on Jacobs et al.
  [S06](../../SOURCES.md#s06-depth-and-posture). These adjust for
  shared diving only approximately.

## Why the apparent advantage disappears

| Date | Tags | Issued | Unknown | Scored cycles | Recent hits / ticks | Older hits / ticks | Matches |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 38 | 18 | 7 | 0/3 | 1/17 | 2 |
| 2015-03-19 | 078a/c | 0 | 0 | 0 | — | — | 0 |
| 2015-03-31 | 090a/b | 24 | 14 | 4 | — | 0/10 | 0 |
| 2015-04-01, spent | 091a/b | 97 | 36 | 25 | 3/13 | 0/48 | 10 |

Of 3,479 possible ticks, 868 failed B validity or completion, 194
had a new B start already and 2,258 lacked a qualifying A cue.
All 159 remaining ticks had depth. No disputed target followed an
issued forecast within the scoring window. The 91 scored ticks share
36 cycles. Only one date reached the required five matches, short of
three dates. The earlier dates yielded a zero percentage point gain,
as did April. Either represented date alone gives zero. All four
whole-date sign flips tie the observed mean. The data give no useful
precision on any effect.

For example, B at S19A line 3604 had a cue from line 3510 aged
0.8501 s at the first forecast. Compare B at 3611 with line 3515
aged 1.3377 s. Both next marks (3606, 3612) came too late.
Shifting only A's marks by −7, −5, −3, +3, +5 and +7 s gave
−1.67, 0, 0, +30.56, −8.33 and +3.70 points on 3, 1, 3, 2, 3
and 3 dates. Shifts can use future activity and change eligibility.
These are controls only. Varying the tag offset by −100 or +100 ms
gave 13 or 11 ties. Excluding targets sharing a click within 2 ms
of the cue left 12 ties.

### Could a better match rescue the comparison?

After the two early ties, before scoring April, we added an optimistic
bound. Remove the time and depth restrictions. Within each directed
pair and tick, even a matcher that knows the future can use at most
the smaller of the two groups. That permits 3, 0, 0 and 10 comparisons.
Allow even a different age split in every group and the limits rise
to 6, 0, 4 and 28. **Zero can have different outcomes.** Here are
all groups with any hits, including every age in each group.

| B | Seconds since B began | A ages in seconds | Hits / ticks |
| --- | ---: | --- | ---: |
| 119b | 3.25 | 1.6760 | 1/1 |
| 091a | 4.25 | 0.5320, 0.3122 | 2/2 |
| 091b | 3.75 | 0.4976 | 1/1 |

The [second implementation](../../experiments/twin_start_check.py)
rebuilds the primary clock, exclusions, matches and scores and
computes these bounds. Its first parser stopped on a 54-click series
outside the study dates. Restricting it to the study dates fixed
the read. Both methods agree. All dates had been studied previously.

**Next test.** On new synchronized pairs with continuous coverage,
keep the same half-second target. Seek both early and late returns
at the same elapsed time for each recipient. Include returns after
4.75 s as observed misses where recording coverage permits. Record
independent arrival estimates on B before testing A's timing.

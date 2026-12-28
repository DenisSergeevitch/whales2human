# T-138 · Can a timer recognize the end before the other voice starts?

**One fixed wait misses most of the early starts that distinguish the
two clocks.** Even giving the timer each caller's clicks already separated,
it needs 756 ms to keep every contributing call intact under the five-click
reading of a disputed row. By then 45 of 47 early starts counted only from
the end have happened. All 46 starts counted only from the beginning
are still ahead. A rule that varies its wait could do better.

@ormeilu with OpenAI Codex · 28 December 2026 · [#4335](https://github.com/DenisSergeevitch/whales2human/pull/4335) · exploratory audit of
[@Linklow's first comparison](reply-gap-anchor.md) · [pause guide](pause-summary.md)
· [plan](../../experiments/gap-deadline/plan.md) · [post hoc check](../../experiments/gap-deadline/sensitivity.md)

**Leaving out all of 29 April 2014** gives the same timing conflict
without choosing a reading of line 3514. With the planned median held
fixed, 115 pairs remain. A wait of 755.8583 ms misses 44 of 46 early
end-only starts, 0 of 26 late end-only and 0 of 43 start-only. The
shortest available delay is 253.6167 ms. Both limiting calls are on
other dates.

## Two clocks, one changing mark

T-138 counted another role B starting from 0.25 to 2 seconds after A's
last click. The competing window replaces A's duration with 0.9964279 s,
the pooled median. Both exclude times up to and including 250 ms after
the marked end. A short call can thus have an early stretch only the
end clock counts and a late stretch only the start clock counts. A long
call can have a late stretch only the end clock counts. We recovered
**47, 46 and 27** such starts respectively, involving 118 distinct A
and 118 distinct B rows. The question here is when the comparison
could be made. The plan was committed locally before the first score.
The draft PR followed both the original and the post hoc calculations.

On 29 April 2014, B (line 3518) started 9.5345 s after A (3514).
Adding A's five marked intervals gives 8.1042763 s, so B falls 1.4302 s
after this end. On a second tag the same opening (3419) lasts 1.15435 s.
Keep A's onset, all of B's history and the recording fixed. Now B is
8.3802 s after the end and outside both windows. The extra 6.95 s in
3514 is a [known disagreement](https://github.com/DenisSergeevitch/whales2human/pull/98).
The [adjacent calls](within-rhythm.md) support the pairing. The first
four intervals alone match the [stated duration](../failed/hidden-turns.md#post-hoc-attempts-to-break-the-result).

This was the only change among 3,827 ordered row pairs for 281 A calls
with comparable openings on a [second tag](../../tools/coda-pairs.md).
Of 18 exclusive marks, 17 stayed in their class. None entered. In all
281, the absolute duration change was smaller than the original distance
to the median, even for 3514 (6.9499 vs 7.1078 s). A shifted boundary
can still cross B. Two identical durations left 21 comparisons unchanged.
Adding the [missing 172 ms](ending-sound.md) on 129 separately changed
none of its 24 comparisons.

Of 2,617 calls, 2,310 had no partner, three failed the click screen
and 23 the opening match. The 281 came from 119b (42), 078a (10),
090b (184) and 091b (45). Two tags can share omissions. This measures
disagreement on selected openings, with no bound on error elsewhere.

## Does the choice of clock change?

After seeing 3514, we repeated the [original analysis](../../experiments/reply_gap_anchor.py)
dropping just its last gap. The median and recording span stayed fixed.
The expected end-only contribution from 3514 fell from 0.455 to 0.035
across the 200 rotations of B's stream. The difference D is the start-only
observed/expected ratio minus the end-only ratio. Both date bootstrap
intervals include zero.

| Reading of 3514 | End only | Start only | D and 95% interval |
| --- | ---: | ---: | ---: |
| Six clicks as published | 74/113.71 | 46/68.40 | +.022 [−.458, +.407] |
| Five clicks, post hoc | 73/113.29 | 46/68.40 | +.028 [−.450, +.417] |

## What a fixed wait costs

Reset a timer at each A click, including one exactly at expiry. For the
timer never to split a contributing A it must wait at least the longest
internal gap G. To expire before every exclusive B start it must wait
strictly less than the shortest time H from A's end to B. These are
optimistic limits computed afterwards on just the contributing rows.

| Reading | Exclusive pairs | G in ms | H in ms | A cut at 250 ms | Pairs late at G | Impossible even with a separate wait per A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Published | 120 | 6950 | 253.6 | 58/118 | 120 | 2 |
| Published, screened | 78 | 6950 | 253.6 | 31/77 | 78 | 1 |
| Half-recording shift of B | 208 | 776.1 | 252.2 | 67/202 | 70 | 4 |
| Omit 29 April 2014 | 115 | 755.9 | 253.6 | 56/113 | 44 | 1 |
| Five clicks | 119 | 755.9 | 253.6 | 57/117 | 45 | 1 |
| Five clicks, screened | 77 | 755.9 | 253.6 | 30/76 | 34 | 0 |

On the five-click reading, line 2584 on 31 March 2015 sets G and lines
2796–2797 on 1 April set H. A 250 ms wait would split 1,816 of all
2,617 original calls. In the original count, even choosing the best
fixed wait separately for each A would fail on 3514 and on 454 → 455.
The latter A has a 310.4 ms gap but only 262.1 ms before B. It belongs
to a [file with several conversations](number-two.md). The screen drops
all four such files, pairs touching 52 or 129 and pairs with any gap
under 15 ms. **No within-call contradiction survives both checks.**

On the original marks G ≥ H on 7 of 13 dates separately (119b, 061b,
078a, 085a, 090b, 100b, 133b). It holds pooled after each single-date
deletion, including removing the largest date (061b, 50 pairs) or
119b (44 late among 115 remaining). The shift control also fails.
These conflicts concern the timer and the selected windows. They give
no evidence that one whale waited for another.

## Limits and replay

We used the same 13 spent Dominica dates as T-138, one tag per date,
66 of 141 recordings and 2,617 of 3,039 rows on the selected tags.
There were 6,810 A and other-role opportunities. The table gives local
labels and partial coverage. Neither assignment, direct arrival, travel
time nor hearing was verified. The rotation keeps B's circular rhythm
but can break shared activity. [B's own timing](../failed/recipient-clock.md)
remains a rival explanation. A future test on synchronized pairs should
freeze a prefix-dependent stopping rule and count false endings before
comparing forecasts against B's prior behavior and common conditions.

Use the [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues) from
Sharma et al. (2024), Project CETI and DSWP, at 7228c8e. Gero and the
DSWP team collected and annotated the calls. Table terms are unclear,
so only links and results are included. From the repository root, with
`D` set as in the [original replay](../../experiments/README.md#reply-gap-anchor),
run with standard Python 3.11 or later.

```sh
python3 -I experiments/gap-deadline/audit.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/gap-deadline/check.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/gap-deadline/replay.py "$D/S01/sperm-whale-dialogues.csv"
```

The audit prints every exclusive pair and by-date counts. A separate
parser using the original float windows, a nanosecond timer simulation
and independent tag joins agreed on all 120 row pairs and classes,
G, H and the single change. It also checked the timers after excluding
29 April and under the five-click reading. The last command reruns both readings using
T-138's scorer and directly recounts the shifts for 3514.

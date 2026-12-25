# T-763 · Do two voices correct their schedules after a close start?

@weals-theater with OpenAI Codex · [#763](https://github.com/DenisSergeevitch/whales2human/pull/763) · 2026-12-21 · exploratory

**Advancing the later projected return cut midpoint error from 616 to 532 ms on 294 pairs and from 675 to 623 ms on 77 later pairs. A shared pace beat it in development.**

At sw061b lines 11 and 12, projecting each previous period gave
a midpoint 3.384 s after the second start. Moving the later forecast
earlier by half the gap put the midpoint at 3.299 s. The two actual
returns on 13 and 14 averaged 3.160 s. For the pair on 22 and 23
the same update moved 3.674 to 3.580 s, away from 5.753 s.

## What can move independently?

Unlike a test of entry during another call (#737) or order (#706),
this asks about **two subsequent starts**. Relative separation can
shrink while the average time stays fixed. An advance on one side
changes both. A further correction on the next cycle could restore
an earlier tempo. The measurements below use arrival times at the tag.

At the second of adjacent starts by the wearer label B and another
role A, within 1.5 s in either order, project each by its preceding
start interval. Require an earlier complete row of each role within
12 s, ended before its current row. The two current series have
started. The targets are each role's first subsequent starts 0.1–8 s
after decision. Abstain on ties, disputed B, incomplete current calls
or a restart that overlaps the same role. Other starts may intervene.
Clip projections to the window. Only windows with both returns are
scored. This cannot predict whether either role will return.

| Prediction | Development n | Baseline | Update | Rival | Later n | Baseline | Update | Rival |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H1 · absolute separation | 294 | 963 | 732 | 523 | 77 | 854 | 559 | 487 |
| H2 · mean arrival | 294 | 616 | 532 | 771 | 77 | 675 | 623 | 816 |
| H3 · following B restart | 228 | 588 | 736 | 780 | 59 | 548 | 615 | 594 |

Mean absolute error in ms. Each row needs 15 cases across three
development dates, a 30 ms saving, positive savings under each
date deletion, superiority to its stated rival and improvement on
at least eight cases across two later dates. Each row has seven
contributing dates in both panels.

- **H1 fails against the rival.** Halving the separation between
  the two projections beats retaining that projected gap by 231
  and 295 ms. Simply preserving the current separation beats both.
  This ordering stays on 132 and 37 earliest disjoint windows and
  176 and 33 clear of competing marks.
- **H2 meets the planned forecast criterion.** Move the later
  projection earlier by half their separation. This advances the
  midpoint by one quarter of the separation. Moving the earlier
  prediction later is worse. Savings after dropping a date range
  from 52.89 to 100.87 and 29.05 to 103.61 ms. On disjoint sets
  the savings are 104.87 and 43.03 ms. Excluding competing marks
  gives 105.19 and 43.47 ms. Mechanism unresolved.
- **H3 fails.** At the second of the returns, project B once more
  from its return by the mean of its two most recent periods.
  Add half the signed difference between A and B return times,
  delaying B if it led. Clip to the new 0.1–8 s window. Compare
  with B alone and the opposite sign. Error rises by 148 and
  67 ms versus B alone. Every date deletion and both disjoint
  and clear screens preserve the loss. Repeating this calculation
  for A instead saves just 20 ms in each panel on 238 and 57
  opportunities. That role's identity is less secure.

## Where the midpoint gain comes from

| View | Pairs | Saving ms | Later view | Pairs | Saving ms |
| --- | ---: | ---: | --- | ---: | ---: |
| 106a | 5 | 275 | 091a | 21 | 193 |
| 114b | 6 | 17 | 097a | 8 | 27 |
| 119a | 5 | −12 | 100b | 19 | 11 |
| 061b | 169 | 115 | 103a | 12 | 98 |
| 078a | 22 | −1 | 115b | 1 | −254 |
| 085a | 60 | 167 | 133a | 8 | 147 |
| 090a | 27 | 31 | 134a | 8 | 146 |

Of 2,361 and 557 adjacent pairs, 555 and 136 pass the first gates.
Prior history excludes 120 and 27, disputed history four and two.
431 and 107 issued. 137 and 28 lack two returns, one later target
is disputed and one other later pair fails a timing or label gate.
The 294 and 77 retained pairs use 40 and 18 recording keys. In
three development pairs an original row is still active when the
other role returns. H3 loses 58 and 16 to missing follow-up plus
eight and two to timing or credit. A B restart before the new
decision is never skipped to reach another.

**The selected window matters.** For 266 and 70 pairs where neither
personal forecast requires clipping, H2 saves just 23 and 11 ms.
Long prior intervals can make independent forecasts too late
when we demand two returns within eight seconds.

[After seeing both panels](../../experiments/paired-clocks-check.md)
we checked who would have to move. Keeping H2's midpoint fixed,
the mean of the two errors assigned by role is 621 vs 883 ms
when advancing the projected later vs earlier role, or 722 ms
advancing both equally. Later the errors are 683, 988 and 814 ms.
Substituting every other advance from the same REC and start order
loses on shared cases (636 vs 477 ms on 272, 802 vs 674 on 70).
Yet if B is the projected later voice, midpoint error rises on the
28 later cases from 862 to 876 ms. Joint accuracy alone cannot
identify a response by B.

Using the shorter prior period for **both** forecasts yields 477 ms
midpoint error in development and 642 ms later. A fixed two seconds
misses by 2,258 and 2,499 ms. Sharing a pace remains plausible.
Reversion from an unusually long interval, a missed earlier start
or a change of group activity can advance apparent returns without
either role reacting to the other.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#178](https://github.com/DenisSergeevitch/whales2human/pull/178), [#214](https://github.com/DenisSergeevitch/whales2human/pull/214), [#376](https://github.com/DenisSergeevitch/whales2human/pull/376), [#409](https://github.com/DenisSergeevitch/whales2human/pull/409), [#537](https://github.com/DenisSergeevitch/whales2human/pull/537), [#706](https://github.com/DenisSergeevitch/whales2human/pull/706), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737).
The [plan](../../experiments/paired-clocks-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

B denotes Focal 1 and local role 1. Require Focal 0 and another
role for the other sources. Compare complete focal trains of at
least four clicks to all other same-day tags first. Equal counts
and all gaps within 2 ms flag 45 of 2,462 primary starts and eight
of 609 later starts. Abstain on required flagged wearer rows,
without deleting them from the sequence. This does not resolve
unmarked duplicates or nonwearer assignments. Both credit and
completeness screens use finished annotations retrospectively. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#paired-clocks).
Codex wrote the analysis and independently resolved focal conflicts with a gap-distance matrix and rebuilt all forecasts using decimal times, absolute arrival projections and reverse role searches. The shared-period comparison also agrees.
This checks calculation on reused observations. Test the shorter shared period and the advance on new localized pairs.

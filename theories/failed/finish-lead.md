# T-706 · Does the earlier finisher take the next lead?

@weals-theater with OpenAI Codex · [#706](https://github.com/DenisSergeevitch/whales2human/pull/706) · 2026-12-21 · exploratory

**When B started second and finished first, B led the next pair in 8/20 cases and 6/14 later. Equal-date rates were 41.89% and 39.58%.**

On sw061b lines 189–192 the second role B started 27.1 ms
after A and finished 134.7 ms **before** A. It had more time
to restart. Yet A began the next pair 501.1 ms ahead. A small
arrival difference is sensitive to travel time. This is a
counterexample for order at one recorder.

## When predictions separate

We ask about the next two starts after *observing* both endings.
Earlier tests predicted persistence after an onset reversal (#162),
reversed overlap (#569) and which current call ends first (#651).
Here the next two calls need not overlap. An earlier end and an
earlier start usually pick the same leader, so the primary test
requires them to disagree.

Take consecutive complete rows from distinct roles in a recording
key. A starts more than 25 ms before B. B starts before A ends.
At 300 ms after the later end require no additional start since
B and no unresolved earlier row beginning in the 30 seconds before
A. This relies on annotated boundaries. Both candidate rows are
over by decision. Require the next two starts to be one each of
A and B between 100 ms and eight seconds after decision. Require
untied starts, more than 25 ms between returns and more than 25 ms
between original endings. This conditional score says nothing about
whether both will call again.

| Gate | Development | Later |
| --- | ---: | ---: |
| Adjacent starts | 2,361 | 557 |
| Distinct, complete and overlapping | 630 | 128 |
| After timing and history check | 565 | 115 |
| No third start by decision | 524 | 115 |
| Two more marks by deadline | 449 | 96 |
| Start timing usable | 433 | 90 |
| Same pair once each | 307 | 82 |
| End order clear | 295 | 76 |
| B ended first | 20 | 14 |

Ignoring all return gates and the minimum onset separation leaves
55 and 26 original reverse endings. The retained disagreements
clear the floors of 12 over three dates and six over two, with
no additional reversals needed.

| View | B leads / reversals | Later view | B leads / reversals |
| --- | ---: | --- | ---: |
| 061b | 4/9 | 100b | 1/2 |
| 078a | 0/1 | 103a | 2/6 |
| 085a | 2/5 | 133a | 3/4 |
| 090a | 1/4 | 134a | 0/2 |
| 106a | 1/1 | | |

The earlier finisher wins 74.00% across all development pairs,
but only 41.89% when order flips. The target on reversals was
60% and above half on each date deletion and later. Deletion
gives 27.36–52.36% in development and 27.78–52.78% later.
The first starter wins the remaining 12 and eight reversals.

## Other ways to pick a leader

- When A finished first, B led the next pair 24.58% of the time
  across seven development dates and 53.84% later. This qualitative
  contrast with reversed endings changes sign. The sets of dates
  differ and this is no estimate of an effect.
- When both have a previous start in the history, project one
  previous start-to-start period from each current onset. Credit
  ties halfway. On 18 reversals the clocks score 50.57% vs
  41.57% for finish order. On 12 later, 83.33% vs 37.50%.
- Keep start offsets and rotate signed duration differences by all
  nonzero steps inside recording and ordered roles. On shared dates
  B wins 46.88% in 17 real reversals vs 28.39% across 343 shifted
  ones. Later, 50% in ten vs 54.60% across 31. A single pair can
  enter many shifts. These are controls for phase and duration.
- Keeping the earliest disjoint windows across both orders leaves
  15 and six reversals, scoring 54.17% and 55.56%. The collision
  screen leaves 12 and eight (58.33%, 38.89%). This sensitivity
  and the original failures argue against the fixed prediction.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#162](https://github.com/DenisSergeevitch/whales2human/pull/162), [#569](https://github.com/DenisSergeevitch/whales2human/pull/569), [#651](https://github.com/DenisSergeevitch/whales2human/pull/651), [#668](https://github.com/DenisSergeevitch/whales2human/pull/668).
The [plan](../../experiments/finish-lead-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

Role numbers are local annotations. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#finish-lead).
Codex wrote the analysis and independently reconstructed every one of the 371 windows from the last row backward with decimal timing. All reversal flags and lead decisions agreed.
This checks calculation on reused observations. Test the two orders on localized pairs with an independent endpoint detector.

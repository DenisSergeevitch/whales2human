# T-771 · Which competing voice matters as the wearer starts?

@weals-theater with OpenAI Codex · [#771](https://github.com/DenisSergeevitch/whales2human/pull/771) · 2026-12-21 · exploratory

**The three comparisons have 3, 6 and 15 cases across at most two development dates. Even searching every earlier pair gives no later case.**

In one sequence on March 2 the wearer label started after two
different roles. One projection put the third wearer click close
to a competing mark. The second gap was 337.07 ms, barely different
from the previous 338.51. Moving away from the projected mark
predicted 363.51 ms. This case (sw061b lines 990–993) was the only
one of six with a mark in either selected other row within 50 ms
of the *actual* third click.

## What was available at the first click?

Earlier work tested overlapping voices as an entry cue (#416),
the timing of entry (#548 and #737) and the order of two returns
(#668). Here the wearer label B has already started. We use an
untied arrival in one REC and the immediately preceding B row P,
complete and ended before B, within 20 s. Use the latest entries
of the two most recently heard other roles in that history, A then
C, each with a second mark at least 100 ms before B. No skipping
unusable latest rows. Require all three earlier starts untied.
The B outcome must be complete. This is retrospective selection.

| Gate | Development | Later |
| --- | ---: | ---: |
| Wearer starts | 955 | 228 |
| Two other roles in history | 167 | 23 |
| Both openings available with timing checks | 129 | 13 |
| Usable P and credit | 121 | 12 |
| Complete target B | 119 | 12 |
| Any future projected click of A or C through click five | 33 | 3 |
| Both roles have a prior period, separate check | 78 | 3 |

There were eight and one unusable P histories, two and zero
incomplete targets, no further contested credits at this step.
These counts precede the distinct situations below.

## Three forecasts, all inconclusive

Each comparison requires 15 cases over three development dates,
a saving against P surviving date deletion, a win over its rival
and a positive saving on at least eight cases over two later dates.
Errors are mean absolute errors. No comparison reaches the initial
date requirement. The observed losses cannot establish general failure.

| Test | 061b / 078a cases | P | Update | Rival | Saving required |
| --- | ---: | ---: | ---: | ---: | ---: |
| H1 · first log gap | 3 / 0 | .02788 | .04680 | .05988 | .005 |
| H2 · second gap, ms | 5 / 1 | 10.21 | 23.77 | 33.13 | 2 |
| H3 · duration, ms | 14 / 1 | 57.71 | 231.77 | 69.94 | 20 |

- **H1 · Earlier voice projected to finish later.** Project both
  openings through five clicks by repeating each first interval.
  Only three orders reverse, even before requiring P. Move P's
  first gap one quarter toward A in natural logs, versus moving
  toward C. On lines 864–867 the prior 287 ms nearly repeated at
  285 ms while A opened with 440 ms. All three are disjoint in
  one recording key and only one passes the collision check.
- **H2 · Avoid interference.** Forecast B's third click by repeating
  P's first two gaps. Find the closest projected A or C mark
  strictly after B onset, preferring earlier on ties. Within 50 ms,
  move P's second gap 25 ms away, later on coincidence. The rival
  moves toward it. Error increases on both dates, by 11.52 and
  15.60 ms. Four cases have both cues after P. Five are disjoint,
  three clear of competing marks at 2 ms. Projecting through
  five clicks can invent marks after a call ended.
- **H3 · Make room for a restart.** Repeat the last period for
  each of A and C. If the earlier projected restart falls strictly
  inside P's duration measured from B onset, shorten the predicted
  duration halfway toward that restart. The rival uses the later
  restart, with no lengthening. A start of either other role
  actually occurred during B in 10/15. The update still loses
  174 ms on those ten. Across all 15 the two dates lose 225 and
  123 ms respectively. Twelve cases have both cues after P, 11
  are disjoint and ten pass the collision check. On lines 345,
  347 and 348, cutting a prior 1,068 ms prediction to 820 ms
  overshot the observed shortening to 1,000 ms.

## How much could choosing a different pair help?

[After the original scores](../../experiments/competing-voices-check.md)
we kept B, P and the 20 s limit, allowing any two distinct other
roles and any of their eligible openings, including older ones.
For H3 each chosen row keeps its immediately preceding period.
Give each B just one choice, even allowing inspection of the target.

| Test | Legal assignments | Different B rows | Dates | P | Best choice | Worst choice |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H1 | 26 | 23 | 4 | .08710 | .08088 | .08322 |
| H2 | 36 | 7 | 2 | 9.88 | 22.60 | 22.60 |
| H3 | 35 | 23 | 2 | 59.87 | 180.83 | 220.63 |

H1 could acquire support in development by changing *which*
histories count. That result is selected after scoring. H2 and H3
cannot reach three dates even with that freedom. None permits
any case on the later panel. These are finite archive limits at
the stated timing and role gates, with no implication of silence.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#105](https://github.com/DenisSergeevitch/whales2human/pull/105), [#245](https://github.com/DenisSergeevitch/whales2human/pull/245), [#416](https://github.com/DenisSergeevitch/whales2human/pull/416), [#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#668](https://github.com/DenisSergeevitch/whales2human/pull/668), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737).
The [plan](../../experiments/competing-voices-plan.md) was committed locally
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

[Replay and row audit](../../experiments/README.md#competing-voices).
Codex wrote the analysis and independently rebuilt all 24 primary scores with decimal timing, a separate focal-distance matrix and direct enumeration of all 97 broader assignments. The counts and primary errors agree.
This checks calculation on reused observations. Collect three localized tracks with competing projected clicks and restarts on more dates.

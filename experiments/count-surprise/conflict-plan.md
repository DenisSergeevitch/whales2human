# Which return should repeat when the opening and recent counts disagree?

2026-12-28 · @ormeilu with OpenAI Codex · exploratory audit of
[T-1741](../../theories/current/count-repeat-transfer.md) for the
[coda choice guide](../../theories/current/coda-choice-summary.md).

On the same seven development and five later S01 dates as T-1741, a
repeat after the larger opening mismatch **despite a lower recent share
of that count**, with the ordering robust to either value of the earlier
answer, would favour the pairing over a return to common counts.
The [original](../../theories/current/count-surprise.md) and transfer
tables, examples and [T-684](../../theories/failed/opening-memory.md)
are known. The latter chose between two counts by proximity.
[#4240](https://github.com/DenisSergeevitch/whales2human/pull/4240)
bounds constant copying of A's visible count at B entry on overlapping
development recordings. Here the cue is the ratio of two opening gaps
before entry. We check whether a matched contest can partly select its
own winner. No fit or new holdout. This tests identification of a
ranking, not the original regression, movement or absence of response.

## One view per date

Use Sharma et al., CETI and DSWP [S01](../../SOURCES.md#s01-dominica-dialogues),
[dialogues CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
(SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2)
and @lemonleks' [T-3074 list](../../tools/coda-pairs.md)
(61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b).
Use [parent](plan.md) and [transfer](transfer-plan.md) tags and release
limits below, seconds exclusive, otherwise through last annotation.
No sensor files, sensor end cap or motion checks. This is a question
about the annotated schedule. Do not pool in S04, S19A-only 103a or
clock-disputed 133. Keep all [sibling views](../../tools/encounters.csv),
reannotations and excerpts on their date. Use tag from REC characters
3–6 over ambiguous date spellings. No other tags or partial dates.
All dates spent. Report the two panels separately.

| Date | Primary | Other S01 for credit only | Stop |
|---|---|---|---|
| 2014-04-16 | 106a | 106b | 30625 |
| 2014-04-24 | 114b | 114a | 23360 |
| 2014-04-29 | 119a | 119b | 33440 |
| 2015-03-02 | 061b | — | 26800 |
| 2015-03-19 | 078a | 078b,c | 35570 |
| 2015-03-26 | 085a | — | 34230 |
| 2015-03-31 | 090a | 090b | — |
| 2015-04-01 | 091a | 091b | — |
| 2015-04-07 | 097a | — | — |
| 2015-04-10 | 100b | 100a | — |
| 2016-04-24 | 115b | — | — |
| 2016-05-13 | 134a | — | — |

## Issue and follow-up

* In each exact REC start at its first row by TsTo, then CSV line
  (header 1). Add ICI1 through ICI(nClicks−1) cumulatively to TsTo,
  rounding each field separately to nearest 0.1 microsecond, ties even.
  Stop on missing or nonpositive required gaps. No clock shift. For
  each Whale 2 (A), require two clicks, unique onset and click two
  before stop. At that click require the immediately preceding start
  to be unique Whale 1 (B) within 30 s of A onset inclusive, with at
  least two marks visible and none from A onset through issue. Reject
  any other row's mark from 2 ms before A onset through issue inclusive.
* Only use marks through issue. n is the visible count of B. Predict
  repetition of n by two scores. M = larger / smaller first gap of A
  and B (same ordering as absolute log mismatch). F = fraction of
  Whale 1 starts in [A onset − 30 s, A onset) in this REC having n
  marks visible, including B. Higher favours repetition. Use exact
  fractions. Check prefix invariance. These are ranks, not probabilities.
* Require the very next start after A to be unique Whale 1 beginning
  0.1–5 s after issue inclusive, ending before stop. Reject if B
  continued after issue. Reject if B or return is also credited to
  Whale 1 on a sibling by equal count >=2 with every gap within 2 ms
  inclusive or by a dialogues link in T-3074. Never skip blockers.
  Outcome is full return count equals n. Report exclusions and all
  locators. No inference of silence, individual, direct path, reception
  or order at an animal. Roles can restart, calls may be missing,
  echoes, detachment, clipping and clock uncertainty unresolved.
* As one stricter check drop cases with disputed Whale 1 anywhere in
  F, [known](../../tools/known-faults.csv) lines 52 or 129 or any
  gap under 15 ms in the triple or those history rows, or return onset
  at or before A's final mark. This retrospective screen uses full rows.

## What makes an informative contest?

Take all chronological pairs of scored triples in one REC with the same
n. Count strict opposite M and F orders before inspecting outcomes.
Report agreement, ties and same-outcome contests. In conflicts with
exactly one repeat, M wins if that repeat had higher M, else F wins.
This is a retrospective comparison of issued ranks. A bias is possible
even if every forecast used only the past. When the earlier return is
counted in later F, a change can depress that score by construction.

1. For the primary comparison reject pairs sharing any triple row.
   If the earlier return is in later F, replace just its contribution
   by 0 and by 1, keeping the denominator and all else fixed. Require
   the same strict F order both ways. Otherwise keep F unchanged.
   Report raw and robust counts. This check addresses direct reuse
   only. Also report the subset with no earlier return in later F.
2. On these same robust conflicts swap only the two A opening gaps,
   keeping B, histories, eligibility and outcomes fixed. Score the
   resulting M order (tie half). This offline decoy breaks assignment
   within scene and count but can change timing feasibility. Count
   strict reversals. Repeat step 1 and this control on the stricter
   screen. No parameter tuning.
3. Average wins within date over conflicts with one repeat, then equally
   across informative dates. Show leave-one-date range and remove each
   return line in turn (omit pairs containing that target, no refit).
   Empty means undefined. Pairs can reuse histories and answers.
   Candidate ranking needs >1/2, beats decoy and stays >1/2 after
   each deletion and on stricter screen, with >=2 informative dates
   in each panel. At or below half fails that panel's ranking. Missing
   support is inconclusive. No biological claim or progress check.
   Independently reconstruct decisive comparisons from raw rows.

Run from root with Python 3.11+ standard library and an external CSV:
`python3 -I experiments/count-surprise/conflict.py dialogues.csv`.

# NEW | Can the W01 comparison use each recorded coda just once?

@antonakulov with OpenAI Codex, 27 December 2026. Exploratory audit,
frozen before downloading or scoring either source for this study.
[Ending guide](../../theories/current/ending-guide.md) and
[W01](../../discoveries/closing.md). No new encounters or progress check.

[The closest test, T-843](../../theories/current/disjoint-peers.md),
on these same seven Dominica dates found +4 to +11 extra hits in 28
disjoint pairs, but two *rows* can represent one *call*. A maximum set
with zero or negative excess after replacing the view screen or omitting
one date would refute the corresponding robustness claim. A single
repeated control (line 129, used 27 times) also has a known missing click.
Could both forms of reuse together explain the advantage?

I read the earlier scores and methods, including [T-78](../../discoveries/closing-retagged.md),
[T-1187](../w01-overlap.md), [T-2697](../second-view/README.md),
[T-2698](../../theories/current/ending-sound.md) and
[T-3074](../../tools/coda-pairs.md). They already give ordinary counts,
shared comparisons or separate checks of duplicates. The new test
rebuilds the three nearest peers on **unmodified** rows, bounds every
largest single-use selection in each table and on their common edges,
and repeats after removing suspect marks. No copied timing or type.
The logs, discovery reviews, data exchange #1062 and open PRs were
checked. No unseen split, training or setting search.

## Inputs and effective groups

Use [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) by Sharma
et al. and [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag
et al., both from the Dominica Sperm Whale Project. Verify bytes against
[inputs.sha256](../inputs.sha256), respectively
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` and
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Verify [coda-pairs.csv](../../tools/coda-pairs.csv) at
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
Tables stay external. Count the CSV header as line 1.

Use all annotated rows from these [development days](../README.md#which-recordings-count)
before filters, grouped by the first six REC characters. Bind all views,
excerpts and bouts of a date in both releases. Other dates, including
the six spent F04 dates and sw103a, enter only source and link inventory.

| Date | Recorders in scope |
| --- | --- |
| 2014-04-16 | sw106a,b |
| 2014-04-24 | sw114a,b |
| 2014-04-29 | sw119a,b |
| 2015-03-02 | sw061b |
| 2015-03-19 | sw078a,b,c |
| 2015-03-26 | sw085a |
| 2015-03-31 | sw090a,b |

Follow [T-1187](../w01-overlap-plan.md) before any screen. Link across
releases on the same recorder with positive first two ICIs, onset
(TsTo) and both ICIs each within 1 ms inclusive, using exact decimals.
Accept only mutual unique matches. Count missing, ambiguous and unique
links and repeat at S19A onset shifts of −30 and +30 seconds. Any
unique shifted link makes the common comparison inconclusive. Do not
force missing links. Require both known S01 rows 52 and 129 to map
uniquely for the exclusion check or stop and report the failure.

## Replays and faults

Inventory every ledger pair in dialogues and S19A, check line/tag
agreement and count usual_rule=0 for the whole release, development
dates, both ends reaching nine, and both ends retained as eligible by
the legacy screen. Count distinct removals separately. The published
128 of 461 is an all-S19A link count, not a forecast denominator.

Follow [closing.py](../closing.py) and [retagged_closing.py](../retagged_closing.py).
Require nClicks ≥9. Read ICI1 through ICI(nClicks−1) as seconds.
Exclude missing or nonpositive internal intervals in S19A. For S01
subtract adjacent absolute click times formed by adding TsTo to each
running sum of gaps starting at zero. Use S19A gaps directly. Use Python
floats and built-in sum as in the originals. In file order, before the
opening screen compare these two policies separately.

- **Old**. Skip a row if an earlier retained row on another recorder
  that date has equal length and every absolute gap difference strictly
  below 2 ms. This differs from the ledger's inclusive usual_rule flag.
- **List**. Replace that test with the complete [T-3074 rule](../../tools/coda_pairs.py).
  For each pair remove click_twice if supplied, otherwise the larger
  line. Take the union over the entire release, including part links,
  independently of later eligibility. Never resurrect a view if its
  partner fails. Record all changes to eligible rows and surviving links.

Ran `python3 -I tools/known_faults.py S01` and
`python3 -I tools/known_faults.py S19A` before this plan (10 and 12
entries). The recorder map handles mixed dates. The capped, sorted
DominicaCodas table and S82R sheets are excluded. sw133a/b and sw091a
are outside the split. No cross-tag time subtraction, movement joins,
notebook, role, focal credit, IPI, type or wearer assignment. Number
resets, conflicting wearers, loudness and uncertain voices cannot
identify a caller. No listener, travel, silence or coverage inference.

Rebuild both policies with these additional screens **after** the view
decision, before matching, without refilling deleted views.

1. **Lost** removes S01 52 and 129 and their S19A counterparts, as
   targets and peers, following [T-2698](../../theories/current/ending-sound.md).
2. **Strict** adds to Lost a conservative mark check. Remove either
   endpoint of a part link, any internal gap below 15 ms (original
   decimal fields), sw078c onsets at or after 16,346 s, the possible
   missing S19A pair 2188/2475 and [T-2524](../../theories/current/second-voice.md)
   echo lines 901–904 (zero-based data indices 899–902), plus the
   unique S01 counterparts of those six S19A lines. Remove rows sharing
   a click within 1 ms inclusive with any other development row of the
   same recorder, even a short or excluded row. Compare decimal onset
   plus cumulative original gaps, stopping at the first absent or
   nonpositive gap. This may discard coincidences and genuine overlaps.
   It cannot remove all echoes or restore unmarked calls.

## Forecast, alternatives and gates

Screen the first eight gaps twice, before and after rounding each gap
to seven decimal places with Python round. Minimum 0.015−1e−8 s, first
two at most 0.23+1e−7 s and before rounding at most 0.23+1e−10 s.
If the larger of the first two (earlier on ties) is ≥0.1−1e−10 s, take
the median of the next six gaps, otherwise of the first six. Require
0.030–0.060 s inclusive. Use the post-rounding pace and gaps thereafter.

Issue at the click completing the first gap ≥0.100 s from gap eight
onward, else abstain. At gap number k (one-based) a hit means at most
two further marked clicks, including zero. A same-date peer must reach
gap k, have no such crossing in gaps 8 through k and differ by ≤0.100 s
in elapsed time through k and ≤0.010 s in pace. Rank by absolute elapsed
difference plus four times absolute pace difference, stable file order.
Keep the nearest three or all if fewer. Allow later-triggering peers.
Without a peer keep the raw forecast only. Record all misses, counts
and control identities. Expected matched hits E sum the per-forecast
mean of peer hits at k, using exact fractions. O counts matched hits.

- Verify the old implementation against S01 71/74, 52/54 vs 98/3
  and T-843's 28 pairs, +4 to +11, and S19A 65/70, 49/51 vs 187/6.
  Stop on disagreement. Report the [T-78 gate](../retagged-closing-plan.md)
  on both for context. Require ≥30 matches on ≥4 dates, O−E ≥5,
  (O−E)/matches ≥0.10, more positive than negative dates and O−E
  positive after any date deletion for PASS. With support and O−E ≤0
  report FAIL, otherwise INCONCLUSIVE if not passed.
- **Primary**. In each table use the directed forecast-to-peer edges.
  Each row can appear at most once across both roles. Maximize the
  number of pairs, then bound total forecast hits minus peer hits
  across all maximum sets. Preserve edge direction for scoring. Report
  maximum size, minimum L and maximum U by date and overall. Reproduce
  [T-843's gate](../disjoint-peers-plan.md) separately per table and
  policy. PASS if L >0 overall and after every one-date deletion, FAIL
  for a nonpositive minimum, INCONCLUSIVE if no pairs remain overall
  or on any deletion. The main robustness claim requires both List
  tables to pass on the unmasked data. Lost and Strict are separate
  stress verdicts. Never select a forecast using a future outcome.
- **Common support**. Retain an S01 edge only if both ends map to an
  S19A edge in the same roles at the same k. Use the smaller of the two
  signed scores on each shared edge, counting disagreements. Compute
  the same bounds and gate. This asks what survives both annotations
  under one selection. It neither pools them nor requires suffix agreement.
- **Date calibration**. Preserve zero-support dates in the audit.
  For each table and common comparison within each mask use the union
  of dates contributing pairs under either policy. Resample these d
  dates as intact blocks, enumerating all d^d ordered draws of size d
  with replacement, with the same draw for both policies. Give 2.5%
  and 97.5% nearest-rank percentiles of summed daily L and paired
  List minus Old change in L. Show exact positive/tied/negative date
  counts and descriptive one-sided fair-sign tail for L >0 among
  nonzero dates (1 if all tied). No independence of rows or formal
  significance gate. With few reused dates, these describe sensitivity,
  not a population interval. Omit resampling if d=0.

Run `python3 -I analyze.py "$D"` and independently
`python3 -I recount.py "$D"` here with the manifest paths under D.
Compare exact outputs including per-date results and case locators.
No new cutoffs after scoring. The next test needs continuous, independently
marked encounters, enough dates and verified sound past the apparent end.

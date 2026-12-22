# T02 · Does the last other role start next when A approaches its opening?

@weals-theater with OpenAI Codex · 20 December 2026 · local plan before scoring

[Shared rhythm](../theories/current/shared-rhythm.md) · [Previous test #217](https://github.com/DenisSergeevitch/whales2human/pull/217).
That test changed B's odds with A's slowing alone. Here a change must be in the direction of **this B's earlier opening**. An opening has two gaps g1 and g2. For the same events make two separate predictions. A shorter or longer opening can favor B in either rule.

1. **Span.** A approaches B in D = g1 + g2. For positive D set distance to B to max(D/B, B/D), using B's D. Raise B's odds when old distance divided by new distance is at least 1.10. Lower them if the reciprocal is at least 1.10. Otherwise hold.
2. **Shape.** A approaches B in q = (g2 − g1)/D, invariant to stretching both gaps together. Distance is absolute difference from B's q. Raise B's odds when old distance minus new distance is at least 0.10. Lower them for a difference at most −0.10. Otherwise hold.

For each, compare A's previous opening (old) and current opening (new) with the same B. Multiply history odds by 3/2 for a rise and 2/3 for a fall as in #217. These are fixed, deliberately coarse forecasts. The two margins have different units. Never combine the rules or select the best of two as a discovery. Competing accounts include ordinary changes in B's activity or pace and shared changes in form independent of the last B.

## Population and preprocessing

This is exploratory. We have seen outcomes in #217, other work using these data and the sheet inventory. No forecast from these two rules has been calculated. Related tests include [#47](https://github.com/DenisSergeevitch/whales2human/pull/47), [#61](https://github.com/DenisSergeevitch/whales2human/pull/61), [#111](https://github.com/DenisSergeevitch/whales2human/pull/111), [#151](https://github.com/DenisSergeevitch/whales2human/pull/151), [#186](https://github.com/DenisSergeevitch/whales2human/pull/186), and [#219](https://github.com/DenisSergeevitch/whales2human/pull/219). These dates have no claim to be pristine held-out evidence.

Use the checksums in [inputs.sha256](inputs.sha256) and [S19A](../SOURCES.md#s19a-retagged-deployment). No fitting. Split into three panels.

- Development [S01](../SOURCES.md#s01-dominica-dialogues), one view per date as #217. Only REC starting sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090a. No six spent dates. Separate [S19A](../SOURCES.md#s19a-retagged-deployment) deployment Tag sw103a, 12 April 2016. Use Whale as local label, TsTo as onset, first nClicks−1 ICI columns as successive gaps. Ignore inferred pairs.
- Transfer [S04](../SOURCES.md#s04-may-recordings) May 20 and 23, 2018. Use 27 pinned XLS first sheets, omit two disputed sheets sw140b_Coda_27 and sw143a_Coda_8 and any sheet with a nonbinary or missing role in column two after header, as [#108](../theories/failed/early-entry.md). Omit disputed sheets first. Use nonempty absolute times from column five onward. One sheet is one excerpt. sw140* is May 20 and sw143* May 23. The two roles are wearer (1) and pooled other (0).
- Round input seconds to integer nanoseconds (decimal representation, ties to even) before adding CSV gaps or differencing sheet ticks. Keep original file line numbers with header 1. Sort by onset within exact REC or sheet. No cross-excerpt forecasting.

## Algorithm, in exclusion order

1. Each row in turn is A. Require a unique onset t, two positive initial gaps with sum at most 900 ms. Decision at t+900 ms. No details after click three as features. Reject a tied start anywhere in [t−30 s,t). Require a prior A and a prior other role in that window, in that order. B is the **most recent** other role. Use only the last row for each. Require previous A, then previous B, to have two positive opening gaps with third click strictly before t. No prior span cap. Never substitute an earlier usable row.
2. Count baseline (1 + occurrences of B)/(2 + number of starts) in the last five starts of that window plus current A. For history use that baseline, and when there are two B starts in the window compare projected returns. For each role add its most recent start interval to its latest onset (A includes t). Multiply B odds by 3/2 if B is earlier, by 2/3 if later. No change on ties or missing pace. Apply each proposed rule separately to history.
3. Take the immediately following row only. Exclude no next row or lag over 8 s, then tied next start, then lag below 1 s from t. Include single clicks. Outcome 1 if its label equals B, else 0 (A and third separately). Never jump an intervening mark. The gap to the decision is at least 100 ms on the recorder. Missing annotation cannot demonstrate silence or hearing. Labels may use future information. This only forecasts a conditional annotation, including on the two 2018 dates.

## Tests and verdict

Score mean squared probability error (Brier), history minus candidate, including holds. Average within each date then equally over represented dates within each panel. Report exclusions, starts, clicks, excerpts, changed directions, losses and per-case predictions. Show delete-one-date variation and extremes. Do not treat adjacent rows as independent.

- For each rule require at least 40 changes on at least three development dates, else inconclusive. With coverage, gain below 0.005 fails as in #217. A candidate must also beat count alone, show positive gain after every deletion, and pass all development controls below. No search over margins, forecast times or weights.
- Score all panels even on failure. For transfer require at least five changes on 103a and five on **each** May date, else identify undercoverage separately for each. With coverage require positive gains on each date. These additional recordings are different from the development recordings. They do not validate who made a click.
- Challenge specificity using a stale B. Replace only the template with the second latest B from the same window if its opening is valid, compare only common cases. Rotate each cue by one valid case within excerpt, last to first, restricting both scores to excerpts with at least two cases. Swap the two gaps of current A for the shape rule only, holding span fixed. Require lower loss than each applicable control on development. No coverage leaves that comparison unresolved.
- Check for positive development gains after excluding a case if any of the first three clicks (all available if shorter) of current A, prior A, latest B or next row is within 2 ms inclusive of a different row's click on the same CSV tag or same sheet. This retrospective check cannot distinguish multipath. Separately report B=1 only and recompute all history after pooling non-1 labels in the CSVs as a bridge to May. These last two descriptive screens cannot rescue a failed rule.

Run Python 3.11+ with xlrd==2.0.2 from the project root. Use `python -I experiments/approach_three.py D --cases` with the pinned CSVs at D/S01/sperm-whale-dialogues.csv and D/S19A/retag.csv and sheets at D/S04/. Independently reconstruct eligibility, labels, forecasts and scores from inputs. Keep the first plan commit and all failures.

### Extra diagnostics fixed before any new scores

A check of [#114](../theories/failed/masked.md) flagged unusually short gaps and a different choice of tags. Keep the main 27-sheet inventory (already omits three overlapping views) and all gates above. Report May again using only sw140b and sw143a and, separately, dropping cases with any gap below 30 ms in the three input openings. Never add sensitivity counts to the main totals. May coverage is by date, never by number of tags.

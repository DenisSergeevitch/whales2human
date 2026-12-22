# T02 · Does a late click from an ongoing series predict a longer next gap?

@weals-theater with OpenAI Codex · 20 December 2026 · freeze before scores

At B's third or later click, can the timing of a **continuing** series A within B's last completed gap forecast B's next gap? We expect a later A click to lengthen B's next interval and an earlier one to shorten it. B may simply repeat its own rhythm. Error in the time shared by the last and next intervals can manufacture this direction. Compare against a synthetic click generated entirely from B and an alternate phase without the shared endpoint.

[#11](https://github.com/DenisSergeevitch/whales2human/pull/11) and [#183](https://github.com/DenisSergeevitch/whales2human/pull/183) concern a new onset. [#22](https://github.com/DenisSergeevitch/whales2human/pull/22) tested projected collisions. [#91](https://github.com/DenisSergeevitch/whales2human/pull/91) forecast an unfinished gap. [#156](https://github.com/DenisSergeevitch/whales2human/pull/156) asked about third-click errors. Here A has already started before the measured gap and we wait for B to close that gap. Same data as [#230](https://github.com/DenisSergeevitch/whales2human/pull/230) with a different target. Earlier data, metadata and publications were seen. This is exploratory, with no fitted parameters or new independent source assignment.

## Population

Python 3.11+ with xlrd 2.0.2. Use the same 29 original files, hashes and subset as #230. Never combine excerpts. Use exact REC for CSVs and file stem for May. A role is local.

- [S01](../SOURCES.md#s01-dominica-dialogues) development only sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090a. One tag per date, no six spent dates. Report [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a on 12 April 2016 separately. Take Whale, TsTo and the first nClicks−1 ICI values. Round seconds individually to nanoseconds (decimal, nearest even) before accumulating.
- [S04](../SOURCES.md#s04-may-recordings) first sheet of 27 pinned files, skip disputed sw140b_Coda_27 and sw143a_Coda_8 then sheets with any missing or nonbinary role in column 2 after header. Absolute click seconds from column 5, round as above. Role 1 is putative wearer, 0 pools the rest. Group sw140 by May 20, sw143 by May 23 in 2018. Test dates separately, never count tags as dates. Pinned inputs in [manifest](inputs.sha256) plus the S19A ledger hash.

## Selection in time order

Consider **each B row** once, all labels. Within B, scan k = 3 through its last click inclusive, one-based. Stop at the first decision meeting all gates below, including if it has no next B click. Use only observations up to Bk during selection. Roles may themselves have been annotated with hindsight.

1. Let P and G be B's penultimate and last completed gaps. Require each in [30,300] ms with max/min ≤ 1.2 as in #11. Write L = B(k−1) and R = Bk.
2. Among *all other rows* in this excerpt require exactly one click in the closed interval [L,R]. Call it a. Require a−L and R−a both strictly over 2 ms. Its row A must have a different label, a previous click strictly before L and a gap from that click to a in [30,300] ms. No requirement on later A clicks.
3. If eligible, forecast the very next inter-click gap Y within B's row. If k is last, record missing and stop. No bridging to another row, no interpretation of missingness as silence, no exclusion based on Y. Keep source line or sheet row including header as 1 and indices for both clicks. Count first gate failure per scanned position and final status per series.

## Fixed rules and challenges

Predict at R. Baseline M=(P+G)/2, also test repeating G. Set s=sign(2(a−L)−G) with exact ties zero. Forecast M + 5 ms × s. A fixed step follows the scale in #22, with different timing and sign. Report errors in ms. No fitting, no tuning, no transformations of Y.

- Reverse the sign. Also put an artificial click at L+P/2, giving s=sign(P−G) without observing A's phase. Separately replace G by P **only in the sign of the real cue**. Do not discard out-of-window synthetic or rescaled positions. Compare on the same rows.
- Rotate the real signs forward by one scored case inside exact excerpt ordered by R then B line, wrapping last to first. Compare on excerpts with at least two scored cases. This is a retrospective control.
- Perturb R alone by −2 and +2 ms on the same selected rows. Change G and Y accordingly, recompute M, signs and scores, no reselection. Count sign flips. Check whether equal timestamp error can drive a gain.
- Report separately B role 1 only, R−a at least 50 ms, first position k=3, and a clean screen excluding any competing click within 2 ms inclusive of B's clicks k−2 through k+1 and of A's selected and previous click. For this screen compare to every other row on the same selected CSV tag or within one sheet, and also exclude pairs using S01 lines 2100 or 2152 flagged by [#114](https://github.com/DenisSergeevitch/whales2human/pull/114). Count B(k+1)−a under 50 and under 100 ms descriptively. No guards based on these future times. Also show how many B series share an A row and remove repeated A rows by keeping the first scored R per A, ties by B line, as a sensitivity check. None of these data establishes perception or resolves echoes.

## Decision

Average absolute error per date and give each represented date equal weight in each panel. Gain is baseline minus proposed MAE. Report counts and wins/holds/losses, exclusions, support by date, all failures, examples, and delete-one-date ranges. No case-level independence assumption. Require 30 nonzero updates across at least three development dates total, else inconclusive. With coverage retire the rule for gain below 1 ms. For a candidate require at least 1 ms, lower error than persistence, reverse, B-only and rotated control on common cases, positive gain after every date deletion, both timestamp shifts, the alternative divisor, clean and 50 ms screens. Untestable guards remain unresolved. Report every additional date even on failure. For transfer require positive gain and at least five changes per additional date. Mark coverage shortfalls separately. The same recordings cannot provide independent confirmation.

Run `python -I experiments/within_gap_phase.py D --cases` with D/S01/sperm-whale-dialogues.csv, D/S19A/retag.csv and D/S04/*.xls. Recount decisions and forecasts directly from the source rows with a second implementation. Retain the plan and any deviations.

# Is the fifth arrival still there when the match stops at four?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory.
S01 dialogues from Sharma et al., DSWP and Project CETI, revision
7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256 in pair-range.sha256.
Previous work saw the complete data, including outcomes. I know the full
matches in #297 and #489, within-call lag spread in #395, and examples in
#81 and #303. #485 checked a disputed fifth pulse on S04. Here test
**all eligible S01 prefixes**, withholding the entire suffix from matching.
No fit, new encounter, reserved confirmation or behavioral forecast.

## Competing explanations

The same train recorded twice should preserve its next arrival. Selecting
all intervals for similarity can manufacture agreement. Repeated rhythm,
path changes, overlapping trains, echo selection, copied marks or a
different row boundary can also explain successes or misses. A and B are
tags in lexical order. Neither caller, recipient nor hearing is assigned.
The check happens offline after A5 is known, hiding B5. Horizon is one
annotated interval from B4. Target is a fifth mark on this same B row.

## Lock the links

Use every same-day pair of REC[2:6] tag codes in the CSV. Read only tag,
row number (header 1), TsTo and the first three gaps up to the first
nonpositive gap. Candidate pairs need three gaps on each side differing
by strictly under 2 ms each. Anchor on a unique most frequent second of
B1 minus A1 (nearest, ties to even), at least five votes, else abstain.
Keep candidates within 1.5 s inclusive. Require degree one on both sides
in that window. Then veto rows sharing any of their first up to four
marks within 2 ms inclusive with a different row on that tag, including
short rows. Finally remove all links reusing any row across tag pairs.
Repeat independently at anchor ±30 s without re-estimating the anchor.
Freeze IDs and print SHA-256 of sorted numeric A/B row pairs, one per
line including trailing newline, before looking up ICI4. No total count,
role, exact excerpt, duration or later marks in any match step.

## Decision

For **every** retained A with positive ICI4, place B5 at A5 plus the
median of the four B minus A lags. Success requires positive B ICI4 and
absolute error ≤1 ms, the single-lag allowance in #489 used here as an
agreement scale. Missing B5 is a miss and cannot establish silence.
Require ≥90% success and strictly more hits than repeating B's last gap
on every qualifying date (≥5 opportunities), ≥3 qualifying dates, and
zero successes across shifted windows. These are practical screens for
reusable links. Any contrary qualifying result rejects the screen.
Too few dates alone is inconclusive. No population test.

Report per pair counts for both, neither and one-sided fifth marks,
timing misses with row IDs, and median absolute errors on both-present
links. Compare copying A's next interval directly onto B4, and pooling
all nonzero cyclic rotations of A's positive fourth gaps within pair in
A1 then row order (including misses, skip singletons). Also reverse A/B,
halve the error budget, drop each date and each exact REC in turn, and
remove overlapping four-click windows on either tag among retained links
(remove both, inclusive). These checks cannot rescue the main prediction.
Group by date throughout. The two views are dependent and selection on
four good marks limits coverage. Agreement cannot calibrate clock bias
or validate independent callers, absolute arrival errors or a response.

Replay with Python 3.11 or later, standard library, from the repo root.
Run `python3 -I experiments/fifth_arrival.py DATA` with
`DATA/S01/sperm-whale-dialogues.csv`. Independently recount from the CSV.

## Additional diagnostics after seeing 310/321

[#513](https://github.com/DenisSergeevitch/whales2human/pull/513).
[Original plan](https://github.com/weals-theater/whales2human/blob/d2691ee769ab5ffad4b350ef78415b651ab5e8d3/experiments/fifth-arrival-plan.md).
Keeping all eleven timing misses. Copying A's fourth gap gave 312 hits,
repeating B's third gave 16. Neither shifted window supplied a comparison.

1. Challenge rhythm specificity. For each opportunity replace A's fourth
   gap with that of the *other* retained A in the same pair most similar
   on the first three gaps (minimum largest absolute difference, then
   smallest row). Require nonoverlapping prefixes on both tags. Pick the
   donor before looking up its suffix. Keep the original lag correction.
   Count a missing donor fifth as a miss. Report the same opportunities
   under both rules, including the subset with differences strictly
   below 2 ms. No close donor means no conclusion at that precision.
2. Do errors persist? On the eleven original misses, check whether the
   sixth marks on the same rows are within 1 ms using the unchanged
   prefix lag. Report missing marks separately. Agreement there would
   narrow where to check the waveform. Also report the fifth error on
   #489's two influential 119 links if retained. No relinking, shifts
   of click index, corrections to annotations or changes to #489.

Same spent data. These descriptive checks were proposed after the
primary result and cannot strengthen the original decision threshold.

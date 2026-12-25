# Can a personal forecast use the order or the available prefix?

2026-12-21 · local seqcheck/prefix-dec21 · @weals-theater with OpenAI Codex.
Base 9fd51e07215717dc339d3bd649c5a0ab28373ac2. Exploratory throughout.
No new recordings. Before this commit I saw the earlier private within-turn
report, its code, its 13 homogeneous test transitions and six other changes,
the repo results (including spent F04 dates), the file schemas, example lines
and label sets. I have not computed the historical links, cross-label agreement,
expanded losses or position comparisons. Preserve the earlier plan and results.
This test is motivated by #82, #284, #540, #593, #815, #842, #890 and #907.

## Question and fixed boundaries

At the first click of the next annotated coda, given that it belongs to a
screened continuation by this same named wearer, predict its timing category.
The alternatives are stable individual use, repetition, and a dependence on how
many calls have already occurred after controlling for the previous type and
pause. No listener, behavior, change of speaker or ending is predicted.
Quality and attribution define a retrospective sample. Pitch, duration of
the target, subsequent calls, eventual length and final position are never inputs.

Use the unchanged [prior screen](screen-plan.md) on S19A, S01 and S58B.
Repeat the original analysis exactly as a benchmark. For the extension also
allow shortened sw061b00 only when a unique full S01 section is recovered
by tag, time (1 ms), count and role. Require identical resolved full REC
on both sides, tag, date, IDN and Bout, consecutive within-role numbers and
consecutive marks in both full streams. Veto any extra S82R mark in the span.
No jumps over disqualified, unknown, overlapping, disputed or other voices.
Freeze **0 < first onset minus last click ≤ 3.000 seconds**, positive valid
intervals, adjacent median IPI change ≤0.10 ms. No gap optimization. Preserve
separate tags within the date block, which is the minimum encounter unit.
Use only consistent named focal tag annotations. A source conflict is a veto.
If those labels fail, stop at coverage. These overlapping releases cannot
certify acoustic completeness. Count only evidence from the annotated segments.
For unconditional continuous speech require documented uninterrupted review
and independent source separation. Report any missing evidence explicitly.

## Historical frequencies without invented transitions

Use one timing vocabulary across eras, **S01 DominicaCodas.CodaType** on
both sides, via codaNUM2018. The 25 non-noise categories in the release are
fixed nominal labels. Verify alphabet cardinality from the schema before
scoring. Compare S19A labels separately. Reject noise and conflicting or
absent IDs, units, counts, dates or first gaps (>1 ms). Never skip a rejected
call to form an edge. Reproduce #82's key checks for the first 4,930 records,
one plain four-digit individual code (exclude 9999), consistent unit, remove
both credits with exact equal sequences of ≥3 gaps that day. Require agreement
on unit with the named tag, and at least one known prior call to score.
These early observations supply counts only. Never infer order or times from
their rows. Use all retained earlier timed calls, including singletons.
Show three panels, timed alone, extended history, then extended with S58B
pair support as in the original. Flag the fraction without personal edges.
Publication depends on a new reproducible distinction beyond the old report.

## Run and decision before viewing these results

Score entire calendar days forward, with no updates during a day. Measure mean
negative log2 probability per target within day, then equal days, and show
individuals, misses and losses by day. Drop each test day and each wearer
(refitting when necessary). Contrast A, individual counts + 0.5 per category,
with B, counts of earlier personal destinations given the previous type with
4 pseudo-observations of A. D uses all prior personal destinations ignoring
the previous type. R uses one personal repeat probability (Jeffreys half
counts) and A conditional on switching, falling back to A without edges.
Report ordinary losses on changes and conditional log loss after excluding
the old type and renormalizing, only when a change is given. These are
diagnostics. No earlier personal edge means B=D=A by construction.

Primary position check given #540. G updates B with personal counts by
previous type and pause (≤1, 1–2, 2–3 s). P splits that cell by second vs
third or later since the last boundary. Both use B as prior at weight 4.
If the ordinal cell is empty, return G. M gives G's empirical proportions
exactly the same training weight as P and the same prior B. Compare G−P
and M−P. Count support where both ordinals occur and the forecasts can
differ. Also report results for a shared transition count as a diagnostic
for first visits. Use the same personal A but **all** strictly earlier
screened timed edges for the updates B,D,R,G,P,M, even from unscored days.
Distinguish this pooled assumption from learning the individual's order.

Randomize labels uniformly within each timed run, holding lengths, contents,
gap slots, dates and ID fixed, refit and rescore, re-identify switches each
time. Enumerate all distinct orders up to 50,000 combinations, else use
9,999 draws (Random seed 211226). Report upper tails with ties (plus one
for Monte Carlo), central 95% ranges and undefined denominators. For position
also permute prefix classes within date, IDN, previous type and pause band.
These are diagnostics, especially with dependent slots and coarse pauses.

Insufficient with fewer than three informative dates, two individuals or 20
informative forecasts in the contrast. Require ≥0.01 bit/date-averaged gain
surviving every date and wearer deletion and upper tail ≤.05. For order
beyond repeats require B better than D and R and conditional changes better
than A, with eligible training transitions. For position require both G and
M beaten and nondegenerate position control. A loss fails direction if
coverage suffices. Small or structurally tied samples remain inconclusive.
Recount from raw keys and verify probabilities independently. Next, freeze
on untouched continuously reviewed revisits with blind labels and source tracks.

Replay from repo root with python3 -IB experiments/prefix-order/analyze.py INPUT OUTPUT.
Original four hashes in screen-plan.md, S82R Results.xlsx
eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29 and
S01 DominicaCodas.csv 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45.

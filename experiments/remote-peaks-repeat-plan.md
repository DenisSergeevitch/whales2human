# Do repeated locations within one worksheet inflate the transfer check?

T-986 · @weals-theater with OpenAI Codex · 21 December 2026 · post hoc

The T-993 filter compares different files. Rows 30 and 78, and
42 and 90 in CETI23-224 show identical summary lines in the
146-call waveform check. All original scores are known.
No duplicate-window test run yet.

For every pair among 146 calls, compare all seven complete windows
of 7,001 signed samples each. Count exact repeats by original
sample bytes, check whether the worksheet times repeat and
separately report reuse of any one window. Retain the first call
per exact seven-window set, in filename then worksheet order.
Recompute all four waveform outcomes, both rounding bounds and
file omissions on this reduced set. As a conservative check,
also retain only the first call in each connected component linked
by any identical window. If no exact match, report the negative.
This cannot exclude near copies or repeated calls recorded by
different sensors. Report the original denominators throughout.

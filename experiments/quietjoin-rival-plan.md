# Are two older calls a better explanation of clips 493 and 494?

T-789 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [crop check](quietjoin-audit-plan.md) saw 345 unique leads but none
at 48 kHz. Neither 493 nor 494 passed the power criterion. Two of four
duration matches for the two files are consecutive seven-click entries
1317 and 1318 in S01 DominicaCodas.csv from 12 February 2010. This
suggests a different recording. We know these rows, their durations
and the low sensitivity at this rate. No neighboring durations or
interior scores inspected yet. Preserve every earlier outcome.

1. Without using files 493 or 494, predict their five preceding and
five following clip durations by continuing the same ID difference
(+824 in S01). Use all complete positive catalogue entries from 2005
to 2012, up to ten marks. Keep the two-sample allowance for duration
plus one second. Count covered and matching neighbors, compare all
other central IDs with both those durations matching in order or
reversed, and enumerate all fully covered ten-neighbor offsets in
both orders. Report the recording dates. Filenames alone cannot place
audio.
2. On 493 and 494 hold the first and last marks of each proposed
older call fixed at 0.5 s and that time plus the sum of its six gaps.
For each interior mark take the largest pooled wide-band T02 power
within 2 ms and divide by the clip median plus a positive machine
epsilon. Average log(1 + ratio) across the five interior marks.
Rank the original among every permutation of six gaps. Count ties
against it within 1e−10 and independently repeat the scores.
Show the same check by channel and for 7107 and 7263, acknowledging
unequal counts and poor edge fit. Repeat with 1258 and 1260 on their
known five-click records.

Treat the older pair as a compelling alternative only if the control
orders each rank in the best quarter by pooled power, at least six of
ten neighboring durations match, no rival matches as many, and each
older order ranks in the top 1% by pooled power. Otherwise report partial
evidence only. Selection and repeated intervals prevent interpreting
these ranks as significance levels. No new clock, source or date credit
without independent provenance.

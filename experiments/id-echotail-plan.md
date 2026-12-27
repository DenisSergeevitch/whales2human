# Does a delay fitted to three clicks hold on the fourth?

Exploratory check by @alitsvin with Codex on the published
[#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975)
[Pacific catalogue](distil-echoes/pacific_calls.csv). The [earlier
analysis](distil-echoes/who.py) used all clicks to choose a lag and
reported 19/38 near pairs and 0/124 controls as copies. Those counts,
the faint-call caveat and the duplicate are known. No pair labels or
full-call choices enter here. [#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247)
and [#3265](https://github.com/DenisSergeevitch/whales2human/pull/3265)
compare pulse and ground-echo features. [#3118](https://github.com/DenisSergeevitch/whales2human/pull/3118)
tests synthetic paths using waveforms. Here test held-position
consistency in annotated rhythms. Similar starts could recur by chance.

## Fixed before scoring

Within deployment and file order all calls by decimal start seconds,
breaking ties by input line. Count every pair of different rows with
start separation in [0,0.5) seconds as near, and [1,3) as control.
Retain duplicate rows. Group by UTC date of the earlier start using
the recording timestamp plus elapsed seconds. Do not select by level,
overlap, duration, count, parent identification or later clicks.
Include short rows in pair totals and report missing support.

Use exact decimals in milliseconds. Compute the three signed delays
of later minus earlier clicks of the same ordinal position from starts
and the first two intervals. Fix their median. Require all three
within 0.75 ms inclusive of it. Test only the fourth delay against
that unchanged median with the same tolerance. Never search for a
different alignment. Missing clicks make their stage unavailable.
This is retrospective. The fourth click on one side could already
have occurred by the end of both prefixes. Count such cases and
the subset where both fourth clicks follow both prefixes. The
catalogue detector itself used entire sequences.

Expect more than half of measurable near prefix passes to continue,
including after each single deployment and day omission. For a
matched comparison require greater continuation among prefix passes
than for controls, giving equal weight to deployment × UTC day cells
with both denominators. If no such cells exist, report no conditional
comparison. Separately compare the joint event of passing both stages
among all pairs in cells with both bands, counting missing as no
demonstrated match. Report pooled, by deployment, and leave one
deployment and one UTC day out. Calls and pairs can repeat. No
independent validation, path identification or response claim.

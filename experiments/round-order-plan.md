# Which rhythm descriptions change when a clock rounds the click times?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The exact repeats in [T-962](https://github.com/DenisSergeevitch/whales2human/pull/962)
depend on precision. Does that matter even if one describes the
order of pauses instead of matching their durations? We know the
previous S01 DominicaCodas and S02 Pacific v2 seven-mark panels
in T-968. No new descriptor scores seen. These are properties of
one annotated call, without a known recipient or any real-time
forecast of an animal. No assumption about actual clock errors.

Use T-968 rows with six positive gaps, seven clicks and two usable
calls per calendar date. Require all six intervals ≥1 ms. Remove
dates shared between the two files from BOTH panels. Use original
decimal gaps. Derive cumulative times from zero. Round times to
the nearest ms with one offset shared by all marks, then difference.
Integrate exactly over uniform offsets spanning one ms, halfway up.
Compare to rounding gaps directly without a shared clock.
For each of the following compare the full descriptor against its
native value (one changed call even if multiple components change).
For positions keep the full set of all ties, for signs retain zero.
First half = gaps 1–3, second = 4–6.

1. Set of positions of the longest gap among all six (primary).
2. Set of positions of the shortest.
3. Set of positions of the largest absolute adjacent change.
4. Set of positions of the smallest absolute adjacent change.
5. Count of strict interior local maxima.
6. Count of strict interior local minima.
7. Length of longest contiguous strictly rising run of gaps.
8. Length of longest contiguous strictly falling run.
9. Number of inversions (earlier gap strictly longer).
10. Set of adjacent positions where direction changes from rise
    to fall or vice versa, with neither step tied.
11. Sign of second minus first half total duration.
12. Sign of second minus first half median.
13. Sign of second minus first half range.
14. Sign of sum of odd gaps minus sum of even.
15. Number of increasing corresponding pairs (gap i+3 > gap i).
16. Set of positions of the largest absolute second difference.
17. Sign of least-squares slope of gaps on positions 1 through 6.

Expect at least one percent of descriptors to change, date-weighted,
in BOTH archives under each clock procedure. The rival is stability
of coarse descriptions despite fragile exact matches. Report both
rates, by-date and case counts, discordant examples and offset
sensitivity. Require 30 calls and five dates per archive. Fail this
specific sensitivity prediction on a supported rate below 1%.
Require positive margins over 1% for both 95% date bootstrap lower
limits (9,999 draws seed 45962) and every omitted-date average in
both archives and both methods to support it here. Otherwise open.
Recount independently. This is a 17-part measurement family in a
50-question screen, with no multiplicity adjustment. No biological
confirmation or hearing claim.

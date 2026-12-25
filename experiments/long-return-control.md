# Can the probability gain come from confidence alone?

Development only, after [c418cfa](https://github.com/Waland2/whales2human/commit/c418cfa).
Reading all 40+ gaps during the prefix audit first failed (ICI41 missing).
Reading the four needed fixed that error before scoring. Sound got 30/34
and movement 32/34. The original accuracy target failed. But adding tempo
reduced Brier from .040816 to .020397. The history probabilities already
put **34/34** on the right side of one half. The extra confidence could
come from the prior alone. Neither 103a nor the spent comparison has been
scored. These additional checks are exploratory. Keep both original scores.

1. On exactly the same rows and probabilities, double the odds when the
   history vote favors long, halve otherwise. Compare Brier to the tempo
   update and print every row where they differ. If this does as well,
   the improvement over smoothed votes does not require the opening's
   tempo here. This is the one new probability comparison.
2. Could the history vote itself exploit elapsed opening time or marked
   activity? As a timing diagnostic, reconstruct the same five-neighbor
   majority using **only** speed, depth, pitch and time since the last
   completed visit, ending at the speed endpoint one second before
   onset. Use zero elapsed at that endpoint if shallow for five seconds.
   Use the same scales, grouping and fixed sample. Count correct majorities
   and show misses. The selection of which instants to evaluate still
   requires the call, its role and the eligibility screen at five.
3. Quantify reuse of [W02 trips](dive-events.csv) by same tag and same
   preceding sustained visit. Report the matched count, never pool the
   old and new answers. Repeat the two diagnostics on the planned later
   samples with primary development neighbors, no fitting on later dates.

Stop with the fixed-rule decision. Even if one control loses there is no
new confirmation sample. An independent calculation should check that
the conclusions survive reconstructing the trips on the raw sensor grid.

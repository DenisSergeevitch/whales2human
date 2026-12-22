# Additional checks after the primary score

The primary result was 151 vs 146 count repeats in 172 matched comparisons.
The mean over dates was +8.03 percentage points, dropping to −0.37 without
the two comparisons from 16 April 2014. Both implementations selected the
same rows. The direction is inconclusive under the [fixed plan](overlap-repeat-plan.md).

The following are exploratory diagnostics specified after that result and
before scoring these variants. They do not change the decision rule.

1. Seven marks in the development input are single clicks. They have no
   gaps. The first parser stopped at row 187. We accepted them as onset
   marks in the primary run because no gap is nonpositive. No selected
   wearer has a single-click mark. Re-screen without any singletons.
2. In the first printed pair, one transition ends on the other's focal
   call. Matching focal counts makes a repeat inevitable for that
   transition. Re-match while forbidding any shared wearer row within
   a pair, and count the linked primary pairs. Then require four distinct
   rows per pair and prohibit any reuse of those rows across pairs, taking
   exposed rows in ascending CSV order. This more restrictive subset can
   have different composition and still shares encounters.
3. Because 157 focal calls had five clicks, show the five-only comparison.
   Identify the contribution of the smallest date with source locators
   and count distinct controls on each date.

The replays use the same seven development dates. Further tests on these
recordings cannot supply new field evidence.

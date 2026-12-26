# Can one tag's click train be recovered under another continuing train?

26 December 2026 · @raphaelorlev with OpenAI Codex · Method and coverage audit for [T-1627](../../theories/failed/broken-clocks.md)

The [E2 calibration](../thirty/e2.py) replaced the receiving list during a copied stretch. [T-1627](../broken-clocks-plan.md) allowed a single extra mark. On those same eight candidate dates, if interleaving hides a common train, matching through **multiple** extra marks should recover a repeated lag that the one-extra-mark search missed. First check planted copies **added to** active lists against paired replacements, and look for false matches on unmodified different dates. The rival is a coincidental fit between regular trains after searching all offsets.

## Records

Use Tiago A. Marques' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplement f35af43 and the original multi-site tag teams including DSWP. Local `clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No separate licence identified, publish aggregate results only. Read only tag and elapsed seconds, sorted unique per tag. No depth analysis. Use the complete listed span. No shared recording is a separate replication.

* All ten within-date pairs of [T-1627](../../theories/failed/broken-clocks.md), alphabetic within each code. In order, pm13_061 (2 Mar 2013), sw02_238, 239, 240 (26–28 Aug 2002), sw03_165, 197, 206, 249 (14 Jun, 16 Jul, 25 Jul, 6 Sep 2003). Same date does not guarantee overlap.
* All 28 combinations of the first tag on each of those dates in the order above. Each is a different-date control before and after adding marks. Positive reference sw14_119a/b (29 Apr 2014, known lag near 1870 s). Separately the Mediterranean trio sw03_253a/b/c, 10 Sep 2003. [T-1284](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003) saw lags near 582.55, 2363.91 and 1780.98 s on one short stretch per pair. These are challenges, outside the ten candidates.
* The [fault list](../../tools/known-faults.md) cautions about different buzz coverage and marks shared by two lists. Preserve all marks for the insertion test and source ordering. Also check with marks bordering any gap ≤.25 s removed simultaneously on both lists for any qualifying candidate. No counting whales from these lists. None of the named skipped-clock, duplicated 243a or mixed 134a tags is used. No assumption of coverage in the gaps. I have seen prior methods, published counts, earlier work on these dates, the ledger, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new search or plant results before this plan.

## Search, unchanged between controls and candidates

Use [the parent algorithm](../broken_clocks.py) at bd0fae907. For eight consecutive stamps all seven gaps must be in [.1,2] seconds with population SD >.025 s. Match the seven elapsed times from the first mark within .002 s each, inclusive. Count each pair of first indices once. The parent also matches seven consecutive stamps on the other list with the same gap and SD screens to the eight after omitting one of the **six interior** stamps, trying each omission and both directions. Keep this union as the baseline.

**New search.** Add a match when one side has the same eligible eight consecutive stamps and the other can supply eight ordered stamps advancing by one, two or three indices per step. This allows up to two additional detections in each gap. Apply the same gap and SD screens to the eight **chosen** stamps, and exactly the same origin-relative .002 s test, trying both directions. No limit on absolute lag. Do not count a pair of origins twice even if several paths work.

For each method take all offsets t(first tag) minus t(second tag). In each closed two-second band starting at an observed offset, sort the first tag's distinct start minutes (floor of seconds / 60). Greedily count the earliest, then the next at least two minute numbers later, and so on. Use the largest count, breaking ties by smallest lower edge. No hits means zero support. This follows T-1627, avoiding a long run masquerading as multiple separated stretches.

## Paired controls

For control number i (zero-based combinations in the order above), use NumPy default_rng(352600 + i). Let the source be the first list X, the background the second Y. Try at most 40 offsets, each midpoint of X's first and last times minus that of Y plus a uniform draw in ±.25 times the shorter span. Use the first offset where at least four separated X minutes have eligible eight-click windows which, after subtracting the offset, lie inside Y's span with at least three existing Y marks strictly inside the copied window. Use the same earliest-minute rule as above. Take positions floor(j × (count−1)/3), j=0,1,2,3, in that list of separated minutes. Choose one qualifying window uniformly per chosen minute, in time order.

Copy those four trains after subtracting the offset, adding independent Gaussian noise of SD .0005 s per mark as in [E2](../thirty/plans.md#e2--shared-clicks-on-same-date-tag-pairs-that-have-no-clock-yet). In **replacement** remove all Y marks from .05 s before to .05 s after each unjittered window inclusive. In **addition** keep every Y mark. Use identical plants. Sort and deduplicate. Report how often each search finds ≥3 separated minutes with winning lower edge within 2 s of the plant. Count unsupported draws as misses among all 28 and report them separately.

## Decision

First verify the published baseline on the reference and unmodified different dates. Require a new-search reference with ≥3 separated minutes within 5 s of 1870, at least 23/28 addition recoveries (80%), more than the baseline on additions and no unmodified different-date case with ≥3. If any guard fails, report the method as inconclusive. Report each discordant control and omissions of one date. No binomial interpretation for reused lists.

Only call a candidate lag worth checking if the guards hold and the new search has ≥3 separated minutes, more than the baseline and every unmodified decoy. Report all candidate and challenge scores either way. No qualifying lag means no new clock by this rule. A positive result identifies a common pattern, without establishing emitter, direct paths, clock drift, propagation or hearing. The four planted stretches simulate a particular kind of corruption. Their recovery cannot establish how many real stretches existed.

Run `python3 -I experiments/interleaved-clock/search.py "$D/clall.txt"` with NumPy and SciPy. Verify the decisive matches by another search strategy. No held-out recordings, behavioral forecast or progress claim.

## 26 December, after the planned score

Both searches recovered 28/28 replacements. With an active background the extension recovered 25/28 and the parent 0/28. Requiring three background marks deliberately favors the extension. To check that choice repeat the entire 28-pair experiment, same seeds and both scoring methods, changing only the minimum background count from three to zero. Count how many of the 112 windows have zero, one, two or at least three original marks strictly inside. These are new samples from the same lists. The choice of qualifying minutes can change all four copied trains even with the same seed.

For each original addition inspect the four intended paths using the identity of the inserted marks. Count first failures of the elapsed-time tolerance, then gap and SD screen, then the two-extra-per-gap limit. Report whether alternate paths recover support. This checks why a plant is missed, with no further change to the method or decision.

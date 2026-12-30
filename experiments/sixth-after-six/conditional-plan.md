# Does recording context explain the sixth-click contrast?

2026-12-28 · @Grigory1606 with Codex · exploratory audit

Closest is [T-3148](../../theories/current/sixth-after-six.md) on the same seven S19A dates below, where an excess of joint sixths robust to matching recording and B's exact previous count would challenge local repertoire and persistence as explanations of the published 6/18 vs 29/171.

Known summaries including review shuffles, digest checked. No holdout, training or progress claim. Audit how much of that raw contrast can vary, without interpreting a miss as absence of response. Use [parent](plan.md) CSV version and [decimal recount](check.py). All REC sections of sw106ab, 114ab, 119ab (16,24,29 April 2014), 061b, 078abc, 085a, 090ab (2,19,26,31 March 2015), suffix letters denote separate tags. Group views by date. No other dates or S01.

Within Tag and REC order Focal 1/0 rows by TsTo then CSV line (header one), end at start plus first nClicks minus one positive ICIs else Duration, no offset. Reject either consecutive focal B if another tag same day has focal same count with all gap differences strictly under .002 s. Require previous end to target start in (0,30] seconds, target at least five clicks, and nonfocal A starting strictly after previous end and ending strictly before target start. Take latest end then largest line. At B click five count joint nClicks >=6 within those calls. Retrospective labels only given echo, overlap, missing marks and uncertain roles.

Uniformly reassign A long flags within Tag × REC × previous B exact count preserving totals. Convolve hypergeometric counts for exact inclusive upper tail. Report support, expectation, variable groups, by day and dropping March 2. Require upper tail <=.05 and positive excess after deletion, otherwise inconclusive (fixed support means uninformative). Compare pooled and Tag × REC alone. Verify expectation separately by averaging all within-cell cyclic shifts. Run python3 -I experiments/sixth-after-six/conditional.py "$CSV".

## 2026-12-28 · Exploratory rhythm check for #4236

On the same seven S19A dates, T-3148 modeled prefix effects across days and #4236 conditioned on section and prior count. If B more often continues after long A even in pairs with similar B openings, current rhythm alone becomes less convincing. All outcomes previously inspected. No training or new replication.

Use the same 189 rows. Within each Tag × REC × exact previous B count, pair opposite A classes only when each is the other's nearest by sum of absolute differences in B's first four intervals (seconds, Decimal, smaller B line wins ties, exclude nonpositive intervals). No distance cutoff. Report distances and unmatched counts. Compare also by absolute difference of summed intervals for tempo alone. Score long-only vs short-only continuations at B click five. Keep as a lead only if long wins on more dates than short both overall and excluding March 2, and one-sided exact sign tail over non-tied dates <=.05 for interval matching. With at most three informative dates even unanimous wins give .125, so this audits support only. Verify pair selection by separate edge scan. Run python3 -I experiments/sixth-after-six/rhythm.py "$CSV".

## 2026-12-28 · Could the opening already reflect A?

[PR #3773](../../theories/failed/rhythm-at-fixed-count.md) tested a quarter step on one middle gap on the same seven S19A dates. For #4236, closer alignment with the actual intervening opening than with a swapped one of identical count in the same section would challenge shared repertoire as an explanation for similarity already present at click five. Exploratory, all labels previously available. This checks what matching on B's opening could remove. No new held-out test.

From the same 189 triples retain previous and returning B both exactly five and A at least five, all first four gaps positive. Group by tag, REC and exact A count. Keep groups of at least two. Represent each opening by the first four gaps divided by their sum. Compare squared Euclidean distance from B's return to actual A versus mean over all other A in group, subtracting corresponding distances from previous B in each case to check pre-existing similarity. Positive score = swapped minus actual change in squared distance. At B onset only P and A are inputs. Eligibility uses completed annotations. Average equally over returns within date then dates. Require positive mean, positive without March 2, and one-sided sign tail <= .05 across non-tied dates for a lead. If fewer than five varying dates, only audit identifiability. No inference of absent effect.

Check with direct distances and equivalent dot products, repeat excluding any triple touching either S19A line in tools/coda-pairs.csv (#3074) before regrouping. Also recount #4236 joint sixths and reciprocal prefix pairs after this exclusion. Run python3 -I experiments/sixth-after-six/opening.py "$CSV". Report raw and adjusted scores and individual cases.

### 2026-12-28 · Post hoc stability check

Screening replaced B line 1380 by 1392 opposite 1387. Before computing all deletions, freeze the following audit of #4236 on the same seven days. Delete each of 189 eligible triples once without rebuilding the timeline. Recompute reciprocal interval matches and tabulate long-only minus short-only wins. A zero or negative minimum disproves stability to losing any one triple. Separate deletion of the March 26 pair members from all others. This is influence, not independent evidence. Verify against a second sorted-edge scan as above.

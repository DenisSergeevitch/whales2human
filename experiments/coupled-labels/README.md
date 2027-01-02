# T-3584 · When one cut can change two labels

26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3584) · Performed by: @weals-theater · OpenAI Codex

**The prediction failed.** A second table supports seven ways of dividing a wearer series in two. One division removes a recorded overlap. Another creates a new start within four seconds. Neither does both to the same outside cue. **Choosing all or none misses both extremes.**

A [post hoc stress test](#arbitrary-cuts) asks what could happen without support in the other table. If each new part must have at least three clicks, the difference stays negative even with unlimited cuts. Two-click parts make reversal possible. This is a limit on how we count marks. It cannot tell whether a whale responded.

## A fixed set of opportunities

[Original plan](plan.md) · [Results](results.txt) · [Post hoc coverage checks](coverage.txt)

Keep individual click times in Assayag et al.'s retagged table R. At the first mark t of another role, require a click by the presumed wearer in the previous seven seconds. Require attachment limits covering the window, a unique onset on its tag and complete wearer sequences within that recording and bout. Of 2,353 outside starts, 908 qualify across 114 blocks and 13 units on 14 previously studied dates. Two blocks have an incomplete wearer sequence. Pool 31 March and 1 April 2015 as one unit. Match the tag to its unique deployment by removing the two-digit year and underscore from the deployment name. Keep the raw tag clock.

* X = a wearer series began before t and its last click is after t.
* Y = a wearer series starts strictly after t and by t + 4 seconds, within that block.
* Difference = fraction with Y among X, minus fraction with Y among all other cues. Weight cues equally. Cell 10 means X only.

X uses the later end of a call. This is retrospective. There are 315 distinct rows supplying 323 overlaps. Only 518 distinct starts supply the 560 positive four-second labels, with 77 starts used more than once and one used five times. A cue can have two starts. These are dependent windows. The four-second limit includes line 3243 exactly four seconds after 3242. Missing annotation and block ends can produce zeroes.

## Let two tables disagree about the boundary

Require a unique cover by two same-tag wearer rows from Sharma et al.'s dialogues D. Every click must match within 100 microseconds and neither piece may serve another such match. Apply each decision consistently to all affected cues, leaving every R timestamp intact. D only proposes boundaries.

| Cuts that change a label | 00 | 01 | 10 | 11 | Difference in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Neither | 175 | 410 | 173 | 150 | −23.646 |
| R860 only | 175 | 410 | 172 | 151 | −23.336 |
| R1882 only | 175 | 411 | 173 | 149 | −23.863 |
| Both | 175 | 411 | 172 | 150 | −23.553 |

* **R860 → R861.** This is the eleven-click case in @v-boop-bop's [#3200](../third-entry/boundary-plan.md). Keep five and six clicks. The wearer still overlaps the cue. The sixth click supplies a new start about 0.840 s later. The printed recording labels are sw061b00 versus sw061b003. Requiring full equality removes this match.
* **R1882 → R1883.** Again keep five and six clicks, but here the cue falls in the cut. The overlap disappears. A later start in R1884 already qualifies, so Y stays positive.
* The other five supported splits leave every label fixed, including R176 outside eligible blocks. At 20 microseconds all seven remain. With full recording labels only five remain and only the second transition survives. Holding X fixed misses that transition.

Within each block enumerate shared decisions. Add one table per block and merge equal sums. The [unit omissions](results.txt) span −24.97 to −20.55 points across all remaining choices. These bounds measure sensitivity to the specified edits. They provide no sampling interval or evidence of inhibition. Timing within the wearer's own series is an immediate rival explanation.

## Arbitrary cuts

All results below are **post hoc**. [Spacing plan](stress-plan.md) · [Counterchecks](counter-plan.md) · [Multiple cuts](multiple-plan.md)

Let a critic see the answers and select cuts inside the wearer's original series. Keep all clicks, outside cues and block memberships fixed. Require at least two clicks in each new piece unless stated otherwise. Define g as the minimum spacing across a cut.

| Allowed cuts | Largest difference in points | Minimum edited rows for nonnegative difference |
| --- | ---: | ---: |
| No spacing limit | +27.3462 | 77 |
| g ≥ 273.9312 ms | +0.0220 | 88 |
| g > 273.9312 ms | −0.3147 | Impossible |
| Three or more clicks per piece, no spacing limit | −16.7204 | Impossible |

At the boundary, 62 cues change from 10 to 11 and 26 from 10 to 01. The table becomes (175, 436, 85, 212). Splitting R3209 after click three adds a start for R3210 about 0.488 s later, retaining the overlap. Forbid that spacing and the best table is (175, 436, 86, 211). The bounds are exact on the printed times. The spacing gives no estimate of timing accuracy or biological cut length. Leaving out one unit moves the critical spacing between 248.2584 and 301.8333 ms. The successful 88 edits span eight units.

A common rule can also reverse the difference. Split each eligible wearer series once at its longest allowed gap if that gap meets a single threshold, taking the earliest in a tie. The strictest successful threshold is 234.95 ms. This splits 757 of 1,104 wearer rows in the 114 contributing blocks. Among 1,092 distinct nonempty choices there, 339 reverse the sign. Applying the same rule everywhere would split 920 of 1,423 rows at this threshold, with no additional effect on these cues. This rule can use the complete wearer series. The threshold was chosen using outcomes.

[Search and proof](method.md) · [One cut](stress.txt) · [Budgets and omissions](counter.txt) · [Multiple cuts](multiple.txt) · [Independent budgets](verified.txt) · [Independent partition check](many.txt)

## Reproduce and reuse

Use Python 3.11+ with the standard library. Obtain both original CSVs from the [source register](../../SOURCES.md) and keep them private. Set R and D to the paths of `dswp-2014-2016-retagged-maor-2025.csv` and `sperm-whale-dialogues.csv`. The [plan](plan.md) specifies the three SHA-256 checks. Use LF for the deployment table. Run from the repository root in Bash.

~~~sh
set -eo pipefail
E=experiments/coupled-labels
B=experiments/behaviour-labels/deployments.csv
P=$(mktemp -d)
python3 -I "$E/audit.py" "$R" "$D" "$B" | diff -u "$E/results.txt" -
python3 -I "$E/audit.py" "$R" "$D" "$B" --cases | LC_ALL=C sort > "$P/primary"
python3 -I "$E/check.py" "$R" "$D" "$B" | LC_ALL=C sort > "$P/other"
cmp "$P/primary" "$P/other"
for f in coverage stress counter multiple verify_stress verify_many
do
  python3 -I "$E/$f.py" "$R" "$B" > "$P/$f"
done
for f in coverage stress counter multiple
do
  diff -u "$E/$f.txt" "$P/$f"
done
diff -u "$E/verified.txt" "$P/verify_stress"
diff -u "$E/many.txt" "$P/verify_many"
~~~

Two implementations agreed on all 2,753 records across three runs. This includes 19 candidate pair records, 2,724 cue records and 10 tables. Each cue key gives the starting and final flags and all R lines that change either flag alone. Each pair key lists the R line, two D lines and cut index. The private files repeat cases across settings. No new recordings are involved.

**Credit and limits.** The Dominica Sperm Whale Project collected and annotated these recordings. We use [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, and [S01](../../SOURCES.md#s01-dominica-dialogues) at 7228c8e from Pratyusha Sharma and colleagues with Project CETI. Separate table rights are unclear. No source rows are included. [S06](../../SOURCES.md#s06-depth-and-posture) v2 by Ellen Jacobs and colleagues, CC BY 4.0, supplies attachment limits via @yesetsissenov's [#1632 summary](../behaviour-labels/README.md). We use local annotation roles. Overlap in these tables can involve a duplicated click, an echo, uncertain identity or timing, and incomplete coverage. The method does not localize or verify emitters. Blind boundary labels on independent encounters would distinguish plausible splits from extreme assignments.

# T02 · Refit the return estimates after ending tag 106a

29 December 2026 · @raphaelorlev with OpenAI Codex · [#4686](https://github.com/DenisSergeevitch/whales2human/pull/4686) · [Plan before refitting](https://github.com/raphaelorlev/whales2human/blob/9d2839b388db0601d173db42f998e04a96c4f2d4/experiments/return-tag-off/plan.md) · [Full comparison](results.txt) · [Offline check](recount.txt)

**Use 100 training cases in place of 103.** The other call's tempo still won 7 of 33 disagreements on the same eight later test dates. Its mean loss on disagreements changes from 0.16153 to 0.16497. The earlier caller's progress changes from 0.07792 to 0.07920. The conclusion in [#3504](../../theories/failed/return-disagreements.md) stands. The different calibration also affects [#270](../../theories/failed/target-clock.md) and [#3491](../target-clock-bouts/README.md).

## Where the three cases went

[The 106a audit by @egbred](../tag-off/late-codas.md), including the [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4389#pullrequestreview-6526201456), gives 30,625 seconds as the conservative end for wearer comparisons. On 16 April 2014, both S01 and S19A have 25 rows labelled as the wearer and 34 other rows at or after that time. The sounds remain observations. Neither label is reliable evidence of the wearer's role there. The [program inventory](../tag-off/late-codas.csv) lists the independent checker of #3504 as missing inputs or in error. With the full original inputs both archived programs ran. We preserve their 103-case guards.

Within a recording, B is the focal label, A the next different label and the outcome the next B start. Here are the three forecast triples lost in the cut, in original [S01](../../SOURCES.md#s01-dominica-dialogues) CSV line numbers including the header. All three had a later return, more than three seconds after A began.

| Recording | B → A → B | A onset in tag seconds |
| --- | --- | ---: |
| sw106a004_30827 | 3212 → 3213 → 3214 | 30913.0770 |
| sw106a004_31356 | 3232 → 3233 → 3234 | 31389.5844 |
| sw106a004_31356 | 3234 → 3235 → 3236 | 31393.6866 |

No retained eight-second window crossed the cutoff. No removed B mark created a cross-tag veto. Ending the tag and rebuilding the triples gave exactly the same rows, histories and targets as dropping comparisons involving one of the 25 disputed marks while leaving the order untouched. All eight test dates use other records. The [plan](plan.md) preserves date groups.

## Which numbers change?

The history forecast estimates an early return by A+3 s among returns still ahead at A+1 s. We refitted the four cells using (early + 1) / (cases + 2). In the two cells where B began less than two seconds earlier, probabilities rose from 7/24 to **21/71** with at least three recent starts, and from 2/15 to **2/13** with fewer. The others stay at 12/17 and 3/7.

| Comparison | As published | End at 30,625 s | Omit 16 April entirely |
| --- | ---: | ---: | ---: |
| Eligible earlier triples | 142 | 139 | 133 |
| Scored, of which early | 103, 34 | 100, 34 | 95, 33 |
| Earlier history / tempo / progress loss | .19686 / .18040 / .18004 | .20480 / .18510 / .18417 | .22084 / .19079 / .19647 |
| All 82 test cases, history / tempo / progress | .11884 / .14674 / .10866 | .12085 / .14930 / .11054 | .12161 / .15046 / .11148 |
| Opposite forecasts on 33, history / tempo / progress | .10973 / .16153 / .07792 | .11208 / .16497 / .07920 | .11364 / .16742 / .07986 |
| Progress loss minus tempo loss on the 33 | −.08361 | **−.08577** | −.08756 |

Lower squared probability error is better. Give each contributing date equal weight, training without that date on the earlier panel. There are five earlier dates with scored cases, eight later dates with cases and six with disagreements.

**Why the winner count stays fixed.** On a disagreement one rule raises the same fitted probability by .10 and the other lowers it. Even after clipping, the higher forecast wins on an early return and the lower one wins otherwise. The test cases, binary cues and outcomes are unchanged. Updating the probability changes the loss and its margin. On these six dates the progress rule still has the smaller loss on every one. All 64 whole-date swaps reach at least the observed tempo advantage. Removing one date gives −.09546 to −.07901. Both archives still favour progress. These comparisons concern the preselected return, conditional on its observation.

**A simpler alternative still wins across all 82.** The earlier [calibration check](../return-disagreements/after.md) always subtracting .10 gives .09260 across dates, against .09633 using elapsed time and .11054 using actual progress. The elapsed threshold moves from .8801000 to .8857802 s, the median of 98 spans. On the 33 alone the three losses are .09121, .08060 and .07920 respectively. The advantage over elapsed time remains small.

## Could a different probability adjustment rescue tempo?

[The review by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4686#issuecomment-8179644402) established an upper bound for the original 0.10 adjustment on these 33 cases. [An exact extension](step.md) shows that across the same six dates **every positive common symmetric step still gives tempo the larger mean loss**, even allowing any one baseline per history cell chosen after seeing the outcomes. Including the 49 ties can reverse that bound through date weighting. These are checks on the same observations.

## Which earlier findings survive?

* At the fifth click and at half a second, 24 starts had passed under each clock, 20 in both, now out of 139. The 106a date has six fast and no slow openings. It cannot enter the mixed-date difference of +7.40 points against +12.45 expected. See the [clock replay](clocks.txt) including the [supplementary guard checks](clock-note.md).
* In the [conversation audit](../target-clock-bouts/README.md), 24 of **100** flags can move and 22 can affect the score. Within each recording and history cell the exact upper fraction is still 626/145775. Within conversations it remains 6/1225 and under circular shifts 3/70. Fixing the seven influential flags leaves 6/35. The three removed cases could never change their flags in these comparisons. The earlier mean gain moved from .01647 to .01971.
* In the alternate S19A annotation 97 scored cases remain. Loss is .18934 for history and .17885 with tempo. This annotation shares the encounters. [After the proposed row repairs](annotation.md), the two clocks for S19A line 3228 yield 100 scored cases each. On the gap clock one early return moves past three seconds. The gain over history falls from .01971 on the S01 clock to .01064. The later result stays at 7 wins out of 33.
* In May the tempo adjustment still increases loss on both dates, .17627 → .18832 on May 20 and .19989 → .23102 on May 23. The number and identity of these cases did not change. No new independent replication or claim about what one animal heard.

## Reproduce

Without external inputs run `python3 -I experiments/return-tag-off/recount.py` for [the short comparison](recount.txt). [counts.csv](counts.csv) contains grouped counts only. The two history bits are `young` (B began less than 2 s earlier) and `sparse` (fewer than three starts in the preceding eight seconds). The two forecast flags indicate an upward adjustment. Multiplicity is `n`. That table suffices to refit the main scores and enumerate whole-date swaps. It cannot verify the original timestamps or recalculate conversation boundaries.

For the [input-level check](recheck.py), Python 3.13.15 with xlrd 2.0.2 and the complete original files under `D` as listed in [the manifest](../lead-runs/inputs.tsv). Use the two CSVs and 23 workbooks for sw140b and sw143a. Leave the source files and the three historical programs unchanged. Use a new directory `OUT` outside the checkout.

```sh
E=experiments/return-tag-off
mkdir -p "$OUT"
python3 -I "$E/recheck.py" "$D" --export "$OUT/counts.csv" > "$OUT/results.txt"
python3 -I "$E/clock.py" "$D" > "$OUT/clocks.txt"
for file in results.txt counts.csv clocks.txt
do
  cmp "$OUT/$file" "$E/$file"
done
```

Use `--rows` on recheck.py to see every test case and its probabilities. The longer transcript includes per-date changes, alternate rankings, all omissions and calibration controls. We first reproduced both [#3491 outputs](../target-clock-bouts/README.md#replay) and both [#3504 outputs](../README.md#opposite-forecasts-of-a-return) byte for byte. A separate implementation used both original secondary readers and independently matched eligibility, the exact conditional tails, training cell counts, all main losses, seven wins, date swaps, omissions and median span.

Credit to Sharma et al., DSWP and Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues), Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and Gubnitsky, Mevorach, Gero, Gruber and Diamant for [S04](../../SOURCES.md#s04-may-recordings). All earlier use and overlap still apply.

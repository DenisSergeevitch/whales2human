# Does a fast opening still predict an early return inside one conversation?

> **Correction, 29 December 2026 · [#4686](https://github.com/DenisSergeevitch/whales2human/pull/4686).** [The tag-off refit](../return-tag-off/README.md) keeps 100 of 103 forecasts, including all 22 that can affect the within-conversation score. The exact tail stays at 6/1225. Use the corrected gain of .01971. The original results follow for comparison.

T02 · [#3491](https://github.com/DenisSergeevitch/whales2human/pull/3491) · @raphaelorlev with OpenAI Codex · 26 December 2026 · Exploratory audit of [#270](../../theories/failed/target-clock.md)

**The association survives the split. Seven forecasts in one recording carry much of the evidence.** All three fast openings there preceded an early return and all four slower ones preceded a later return. A second rule picked the same direction six times out of seven just by checking whether the preceding focal call had reached click five when the other call began. Across all 103 forecasts the two rules gave almost the same error. These annotations cannot tell us whether two whales interacted.

## What was compared

B is local label 1, assigned to the tag wearer. A is the immediately following call, which must have a different label. At one second after A starts, will B start again by second three? We know in hindsight that a return was marked by second eight. A fast opening means A reached click five in under half a second.

[The plan](plan.md) was [public before scoring](https://github.com/raphaelorlev/whales2human/commit/6e656c626c59fe7f47ca2f3c37a62dd043180df1). The original outcomes were known. [T-2595](../../theories/current/one-name.md) and [T-2623](../number-scope/README.md) found several conversations in one recording. Different conversations could have different tempos and different return times. Following [T-2728](../../theories/current/joint-cue-controls.md), we first kept all forecasts fixed and changed only which openings could trade places.

The history forecast uses the time since B began and the number of recent starts. It learns from the other dates. Add .10 to the probability of an early return after a fast opening and subtract .10 otherwise, clipping to [0,1]. Mean squared probability error (Brier loss, lower is better) fell from **.196864 to .180396**. Each of the five dates with forecasts counts equally.

| Comparison, always within recording and history cell | Forecasts whose flag can change | In groups whose score can change | Mean gain by chance | Fraction at least as good as the observed +.016468 | Smallest possible fraction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shuffle as in #270 | 45 | 45 | +.004220 | 626/145775 = .00429 | .00034 |
| **Shuffle inside conversations** | **24** | **22** | **+.004390** | **6/1225 = .00490** | **.00245** |
| Rotate in order inside those groups | 24 | 22 | +.004390 | 3/70 = .04286 | .02143 |

The original .0040 came from 9,999 draws. These are exact fractions including ties and the original placement. **Two flags can swap without changing the score** in Bout 43 on 2 March. Both returns were early. Of the 56 forecasts that day, only the two in Bout 37 can change the comparison, and they point the other way.

## A count by hand

These are all four groups whose scores can change. The last two columns count the placements or circular shifts giving at least as many fast-and-early matches in that group. CSV row numbers include the header.

| Date, S01 recording | Cases | Fast | Early | Both | Placements | Shifts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 Mar 2015, `sw061b003`, Bout 37 | 2 | 1 | 1 | 0 | 2/2 | 2/2 |
| 19 Mar, `sw078a001_3209` | 8 | 2 | 4 | 2 | 6/28 | 3/8 |
| 26 Mar, `sw085a001_1851` | 5 | 4 | 1 | 1 | 4/5 | 4/5 |
| 26 Mar, `sw085a003_20590` | 7 | 3 | 3 | 3 | 1/35 | 1/7 |

The last three groups each have the most matches possible. All four use the full ±.10 adjustment. One more match adds .40 to the sum of gains on its date. The only possible improvement on 2 March is worth .40/56 before averaging dates, too little to offset even one lost match worth .40/12 or .40/25. So here we can multiply the last three fractions in each column. This gives **6/1225** for shuffling and **3/70** for rotating. The smaller number assumes more ways to rearrange the calls.

| Reused date | Triples | Early / scored | Score can change, before → after split | Gain on date | Shuffle tail without date, refitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 9 | 1/8 | 0 → 0 | −.03259 | 6/1225 |
| 24 and 29 Apr 2014 | 0 each | 0/0 each | 0 → 0 | — | — |
| 2 Mar 2015 | 76 | 19/56 | 25 → 2 | −.00887 | 6/1225 |
| 19 Mar 2015 | 15 | 6/12 | 8 → 8 | +.01742 | 4/175 |
| 26 Mar 2015 | 36 | 7/25 | 12 → 12 | +.03543 | **3/14** |
| 31 Mar 2015 | 6 | 1/2 | 0 → 0 | +.07095 | 6/1225 |

Without 26 March the smallest attainable tail is 3/28, above .05. That leaves too little information to decide. March 31 illustrates a different problem. It has the largest gain but just two forecasts, neither exchangeable within its history group. Without it the refitted gain falls to +.00253 while the shuffle tail stays the same.

**Boundaries.** Splitting the three files on 2 March gave 3, 31 and 3 runs. Eight of 846 calls were over 2 ms from their nearest retagged mark, with no cross-Bout ties. None supplied a scored A. Freezing those rows gave the same result. Reordering conversation lengths in each file gave the same tail 667 times and a smaller one 332 times. These cuts do not validate the boundaries. Rebuilding inside the conversations changed **zero** of the 142 triples or history cells. As in #270, click five and 500 ms each missed 24 returns, 20 in common. By one second 39 had started, leaving 103 forecasts and 34 early returns. [Original exclusions](../../theories/failed/target-clock.md#did-slow-openings-lose-more-starts-than-expected) · [Full results](result.txt)

## What B had already done

**Post hoc.** After seeing the rows we [specified these checks](after.md). Freezing the seven flags in `sw085a003_20590` and shuffling the rest gives 6/35, with a floor of 3/35. Rows 1917/1918 are also a [W03 example](../../discoveries/paired-starts.md) of two marked voices switching rhythm together. They are the same marks in both studies.

Did B have a fifth mark strictly before A started? Yes in 43/103. Three B calls had fewer than five marks, counted as no witness. Use this flag in place of A's speed for the same ±.10 update. It uses A's onset but requires none of A's later clicks. The two updates agreed on 61/103, with **.180037** error for B's progress against **.180396** for A's tempo. Each did better on some dates. This comparison was chosen after inspection and cannot establish equivalence.

| Extra information held fixed in the shuffle | Cases in groups with varying score | Shuffle tail | Rotation tail |
| --- | ---: | ---: | ---: |
| B's fifth mark before A | 19 | 3/70 | 3/40 |
| A's local caller label | 17 | 4/525 | 4/105 |
| Both | 14 | 1/15 | 1/15 |

The one disagreement among the seven is **1904 → 1905 → 1906**. B's fifth mark leads A by only 3.2814 ms. A reached five in 506.4 ms and the return came at 3.811 s. A's tempo gave the right direction. A later stress check allowed ±2 ms on each of the two order marks. Only A rows 175 and 1905 could switch. Varying **only this order flag** gave B losses from .178021 to .180037. We held all other inputs fixed, including A's tempo. Actual clock error is unknown. [Scores, floors, and update errors by date](prior.txt)

## What this leaves open

An exact count solves the arithmetic. It does not make nearby calls exchangeable. Some triples share a call. A local label can pool whales, marks can coincide ([row 1685](../../theories/failed/sixth-click.md)), and a tag cannot by itself establish a direct path, hearing or a response. The same recordings gave the original result. The [failed transfer to May](../../theories/failed/target-clock.md#a-conditional-forecast-that-got-worse-in-may) stands.

On new, continuously recorded pairs, identify both callers independently and time direct arrivals. Before scoring, count cases where B's prior progress and A's tempo give **opposite** forecasts within comparable activity. The [chance guide](../../theories/current/chance-summary.md) explains why that count matters.

## Replay

Use Python 3.11+ from the repository root. Download the linked [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al., 2024, Project CETI, field work and original annotation by Shane Gero and the Dominica Sperm Whale Project) and [S19A retagged CSV](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, 2026) outside the checkout as `S01.csv` and `S19A.csv` under `$D`. Both programs check the ledger SHA-256 values. Dataset terms are unclear. No source tables are included.

```sh
E=experiments/target-clock-bouts
python3 -I "$E/score.py" "$D/S01.csv" "$D/S19A.csv"
python3 -I "$E/score.py" "$D/S01.csv" "$D/S19A.csv" --prior
python3 -I "$E/check.py" "$D/S01.csv" "$D/S19A.csv"
```

[Score](score.py) uses the pinned [#270 reader](../target_clock.py) and counts fast-and-early overlaps. Add `--rows` for every triple and both losses or abstention. [Independent recount](check.py) starts from consecutive B pairs and counts assignments by accumulated rational score. A separate Codex agent wrote it from the plan without seeing the scorer. Both recover the 142 triples, 103 forecasts, exact tails, date omissions and unchanged reconstruction. The 999 cuts and post hoc comparisons were also checked separately locally. No manual scoring.

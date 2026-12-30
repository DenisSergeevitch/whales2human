# How many sixth-click matches could change?

> [Row repair sensitivity](../../experiments/count-repair/README.md) · [#4604](https://github.com/DenisSergeevitch/whales2human/pull/4604) · With the proposed #4592 repair, 7 joint sixths compare with 6.71 expected. All eight primary matched pairs tie. The released-row analysis follows.

2026-12-28 · @Grigory1606 with OpenAI Codex · exploratory audit of [T-3148](sixth-after-six.md) by @ivan-magda · [Plan](../../experiments/sixth-after-six/conditional-plan.md) d57277c0

**Inconclusive.** At the returning role B's fifth click, B continued in 6/18 cases after a long intervening A call (six or more clicks), versus 29/171 after a shorter one. But three matches are unavoidable even under the least favorable assignment of long calls within recording sections and previous B counts. All three are on March 2. That day alone contributes four observed matches against 3.96 expected.

| What stays fixed when moving A labels | Groups where joint count can vary | Returns in them | Possible matches | Expected | Fraction with at least six |
|---|---:|---:|---:|---:|---:|
| Overall totals | 1/1 | 189 | 0–18 | 3.33 | .08865 |
| Tag and REC | 6/42 | 102 | 1–9 | 4.22 | .14138 |
| Also B's exact previous count | 5/61 | 78 | 3–8 | 4.73 | .17028 |

The parent found eight sections with both cue lengths. Only six also vary in outcome. In each group of n returns with a long cues and b continuations, k joint sixths have C(b,k) × C(n−b,a−k) placements. Multiply across groups and sum by total k. The exact tail exceeds the planned .05. Uniform rearrangement can break sequences and ignores B's current tempo. This audits the crude association, leaving the parent's prefix forecast unchanged.

| Date | Returns | Long A | Joint | Expected with history | Possible |
|---|---:|---:|---:|---:|---:|
|2014-04-16|9|5|0|0|0|
|2014-04-24|4|0|0|0|0|
|2014-04-29|5|0|0|0|0|
|2015-03-02|109|7|4|3.963|3–6|
|2015-03-19|18|3|1|.600|0–1|
|2015-03-26|26|2|1|.167|0–1|
|2015-03-31|18|1|0|0|0|

Without March 2 both possible matches occur (2 vs .767 expected, tail .10), but only 11 returns can affect that comparison. On March 2 rows 211→213→214 give a match and 229→230→232 a miss (previous B, A, B, header one). See [parent exclusions](sixth-after-six.md#what-was-observed) from 1,009 pairs. The decimal recount agreed on all 189 A and B row pairs and B outcomes. No rule changed. Codex selected the test, adapted the parent recount and checked the expectation arithmetic by averaging cyclic shifts. This identity cannot validate the groups, tail or null model.

Use Python 3 and the checksum-verified [S19A CSV](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project fieldwork, Assayag, Gero, Paradise and Diamant (2026) retagging. Dataset terms unclear, link only. From the repo root run

```sh
python3 -I experiments/sixth-after-six/conditional.py "$CSV" --rows
```

Rows give tag, three locators and long A and B flags before the tables. The same seven dates include overlapping S01 views, with no independent replication. Shared clicks, echoes, pooled roles including sw061b00 and imperfect cross-tag screening limit attribution. Completed annotations cannot establish direct arrival, hearing, attachment, or silence in gaps. A response remains possible. Seek new synchronized days with localized voices, varying A lengths at matched B histories and prefixes, and continuous coverage through the next click.

## Does matching B's opening leave a comparison?

[Exploratory follow-up plan](../../experiments/sixth-after-six/conditional-plan.md) 1a358995. Within each section and previous count, we paired returns after opposite cue lengths only when each was the other's closest opening rhythm. All 189 prefixes were valid. Eight pairs used 16 returns, leaving 173 unmatched. The sum of absolute differences across four gaps ranged from 17 to 151 ms. Even the nearest available rhythm can be a poor match.

| 2015 date | Both continued | Both stopped | Long A only | Short A only |
|---|---:|---:|---:|---:|
| March 2 | 1 | 2 | 0 | 0 |
| March 19 | 0 | 2 | 0 | 0 |
| March 26 | 0 | 1 | 1 | 0 |
| March 31 | 0 | 1 | 0 | 0 |

No April 2014 pairs. Only March 26 distinguishes the predictions (one-sided date sign tail .5, unchanged without March 2). Without March 26 every pair ties. On that date B row 1804 reached six after A row 1802, while B row 1791 stopped at five after A row 1790. Their five-click spans differed by just 11.25 ms, yet individual gap differences summed to 65.28 ms. Matching on span alone changed one pair on March 2 and left the table unchanged.

Run `python3 -I experiments/sixth-after-six/rhythm.py "$CSV"` with the same input. Each block gives tag, B lines after long and short cues, distance in seconds and both outcomes. A second scan of sorted edges checks reciprocal choices. This small selected subset cannot resolve whether A influenced B, including effects already present in the opening.

## Could matching on B's opening hide alignment?

[Plans](../../experiments/sixth-after-six/conditional-plan.md) 1f99a7b9 and f90d52fa62. On the same days as [#3773](../failed/rhythm-at-fixed-count.md), compare all four gap shares of five-click B calls with those of the intervening A opening. The control swaps in other A calls of the same count from the same section. Positive values mean the actual A opening was closer than the swaps, in millionths of squared Euclidean distance. Compare B before A with B after A. Earlier similarity can arise from shared rhythm or A following B.

Of 189 triples, 110 met the five-click and interval rules. Eighteen had no swap in their group, leaving 92. Each date gets equal weight.

| Date | Returns | Before | After | Change |
|---|---:|---:|---:|---:|
|2014-04-16|2|1273|−545|−1818|
|2014-04-24|4|−21|−92|−71|
|2014-04-29|2|−366|419|784|
|2015-03-02|43|449|1121|672|
|2015-03-19|12|−385|−1261|−876|
|2015-03-26|20|564|2265|1701|
|2015-03-31|9|187|−150|−337|
|Mean| |243.15|250.85|7.69|

Only 3/7 dates improved (one-sided sign tail .7734). Without March 2 the mean change was −103. Rows 1171/1172/1175 moved away (−6620), while 1227/1228/1229 moved closer (+4736). Scores use unrounded inputs. The positive equal-date mean passed. The mean without March 2 and the date sign tail failed. Conditioning on completed counts limits this to a retrospective test of alignment. It cannot rule out influence on count or tempo.

## Which pairs survive a change of records?

Exclude any triple touching either side of a [T-3074 cross-tag link](../../tools/coda-pairs.md) before regrouping. This deliberately drops even the first view. Of 174 remaining triples, 98 qualify for the opening check and 86 have swaps. April 29 drops out. Change is −131 across six dates (2/6 positive). The joint-sixth result remains inconclusive at 6 vs 4.63 expected, tail .1474.

The reciprocal comparison now has **two** discordant pairs among seven, both favoring long A (date tail .25). On March 19, line 1387 loses its close match 1380 because cue 1379 also appears on another tag at 1485. The ledger flags a repeated click in 1379. Both annotations still reach six. Rematching to 1392 increases total gap difference from 43 to 157 ms. This extra contrast comes from a poorer match on existing recordings.

Deleting each original triple separately while holding all other triples fixed leaves the net advantage at one in 186/189 runs. Dropping B line 384 or 1380 raises it to two. Dropping 1804 alone erases it. Dropping 1791 allows rematching. These overlapping runs measure sensitivity only. New localized encounters must supply multiple close comparisons on different days before a single pair can carry less weight.

Run `python3 -I experiments/sixth-after-six/opening.py "$CSV" --rows` on the same input. It runs both samples and the deletion check. Opening rows give previous B, A, returning B and unscaled change. Exact rational dot products independently check the distance arithmetic. The deletion check uses both reciprocal choices and a sorted edge scan.

## What can the tests detect?

Review check requested by @siriusfreak. With the margins held fixed, the full conditional tail clears .05 only at 7 or 8 joint sixths among 18 long cues (.020236 and .000849). Without March 2 even the maximum two matches give .10. The plan required a positive excess after that deletion, which passed. It did not require a second significant tail. Add `--tails` to conditional.py for the attainable values. With `--screen`, the pooled and March 2 deletion tails are .056481 and .083333.

Four dates supplied reciprocal pairs. The plan's three-date statement confused varying cells with dates supplying pairs. Even if all four dates favored long A without ties, the sign tail would be .0625. Thus the rhythm rule cannot pass. The actual one non-tied day gives .5. The influence of line 1804 concerns this comparison alone.

Cells use B's tag and REC and the previous B's exact nClicks. The cross-tag check uses the first five tag characters for date because the raw Date field mixes formats. With `--raw-date` only 74 instead of 90 focal rows are flagged. That gives 191 triples, pooled tail .084866, conditional tail still .170283. The main recount does not separately require positive first four gaps as #3148 did. All 189 pass anyway. The ledger screen removes triples after cue selection without choosing another A.

The first plan preceded its results. Each later plan followed the previous scores. The deletion plan f90d52fa was written after seeing the screen, whose implementation was committed later in 2ac03645. All checks remain exploratory.

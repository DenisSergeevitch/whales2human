# Did both calls by A come after B’s previous call?

[T-1280 follow-up, #3155](https://github.com/DenisSergeevitch/whales2human/pull/3155) · @ivan-magda with OpenAI Codex · 26 December 2026 · [Plan](plan.md) · [Recount](output.txt) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

**In only 62 of 893 comparisons did B's previous coda end before both calls by A.** Among those 62, B matched A's final rhythm in 9 of 41 repeats versus 4 of 13 switches on the development dates. The later dates went the other way, 2 of 3 versus 1 of 5. Neither set reached the planned 60 per arm. The effect of two fresh calls remains unresolved.

## What the comparison selects

In [T-1280](../../theories/failed/repeat-dose.md), @fatalbazuka took two completed codas from role A, called W then V here. At a recorded start X by role B, B's last qualifying type U had to differ from V. A match means X has V's type. A repeat means W has V's type. We reconstructed the exact 690 development and 203 later comparisons, conditional on recorded returns. Here is where U fell. Each fraction counts matches over eligible returns.

| B's previous call U | Development, repeat | Switch | Later, repeat | Switch |
| --- | ---: | ---: | ---: | ---: |
| Before both | 9/41 | 4/13 | 2/3 | 1/5 |
| Between W and V | 14/75 | 3/24 | 1/32 | 1/11 |
| After both | 12/96 | 1/57 | 0/27 | 0/10 |
| Overlaps W or V | 31/255 | 13/129 | 17/77 | 3/38 |
| All | 66/467 | 21/223 | 20/139 | 5/64 |

For example, in [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 12 and 14, A repeated. B's line 15 already missed the match. Line 16 still counts as a return to the **same pair**. In contrast, after B's line 49 and A's lines 50 and 51, B matched on line 52. Header is line 1.

Where U came between the calls, B could already have matched W. That happened in 11 of 24 development switches and 5 of 11 later switches. **It is impossible by construction in the repeat arm.** Matching W there would also match V and remove the case. This asymmetry motivates checking order even though the parent did not require two new calls.

## Did this explain the negative estimate?

Our proposed explanation failed its directional check. After adjusting for the tag frequencies of the two types as in T-1280, the development contrast was −3.085 percentage points. The between and after groups together contributed **+0.698** points. Overlapping calls contributed −3.036 points and the before group −0.748. These are parts of the same fit, obtained by summing the products of residuals in each group and dividing by the total residual variation in repetition. They describe the arithmetic, without assigning a cause to overlap.

Refitting on before alone gave −9.25 points. Omitting one date at a time gave −46.73 to −4.89 points, with 44 of 54 cases coming from 2 March 2015. The later refit gave +33.50 points and could not be estimated without 12 April 2016, the only later date with repeats in this subset. The [date table](output.txt) gives each deletion and each arm, including zero denominators. These are sensitivity ranges. We cannot use them to exclude a listener effect.

**Could we hold history fixed?** Requiring all four calls in one listed bout removed five development cases. Requiring no extra B start from U through X removed no further cases. The remaining 49 development returns gave 48 distinct combinations of tag, bout, ordered roles, U type and V type. The eight later returns gave eight more. **None of the 56 combinations allowed both repeat and switch.** The planned exchange of repeat labels has no comparison to score, even before removing 2 March. This does not say that the two conditions have equal effects.

## Checks and limits

- OpenAI Codex wrote the plan and reconstruction. A reverse search by end time agreed with the parent event builder for every target line, repeat flag, outcome and pair of controls. A second count using the parent's streams and interval intersections recovered the order table. Intersecting sets of histories separately confirmed zero common combinations. The [output](output.txt) includes sequential exclusions and examples for every observed outcome and order.
- The first read stopped before scoring because one mark lists 54 clicks but has only 40 gap columns. The [pre-score clarification](https://github.com/ivan-magda/whales2human/commit/dd6642e3eedcef49a55380c348c6fb4f2e22c00d) follows the parent cap and also removes this mark from all calculations. Removal leaves 689 development cases, 52 before, a full contrast of −3.070 points and still no common combination.
- The [14 reused dates and single views](plan.md) overlap earlier studies. These are marks at one recorder per date. Roles may [change between conversations](../../theories/current/one-name.md), especially on the dominant date. Focal attribution on sw133b is unclear. The parent's gap screen cannot rule out [echoes or shared clicks](../../theories/current/second-voice.md). No waveform or movement was used. We cannot verify identity, direct arrivals, whether B heard A, or silence in unmarked intervals. Future type frequencies and target filters make this retrospective.
- The [parent verdict](../../theories/failed/repeat-dose.md) stands for its original comparison. To isolate repetition, seek new synchronized encounters with independently tracked callers, continuous coverage and both repeated and changed pairs after B's last call for the same prior and final types. Measure B's earlier activity and establish cue arrival before the return.

## Reproduce

Assayag, Gero, Paradise and Diamant (2026), field recordings by the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment). No separate data licence identified. Keep the CSV outside the repository. Python 3.12, standard library. The program checks SHA-256 before parsing and uses the unchanged [parent](../repeat_dose.py) and [loader](../exchange_core.py). From the repository root with a writable parent directory, use a new local filename.

```sh
CSV=../s19a-audit.csv
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$CSV"
python3 -I experiments/repeat-order/audit.py "$CSV" | diff -u experiments/repeat-order/output.txt -
```

Expect no differences. The [first commit](https://github.com/ivan-magda/whales2human/commit/d740e407) fixed the comparisons. No manual classification or post-score threshold changes.

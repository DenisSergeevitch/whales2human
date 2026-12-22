# A missing click can hide which rhythm was recorded

[T02](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · [prediction before scoring](../../experiments/missing-mark-plan.md) · [replay](../../experiments/README.md#one-missing-interior-click)

**The predicted ten-point advantage failed.** A fixed rule usually recovered a common five-click rhythm from four remaining clicks, whether a vessel detector fired or stayed off. It also called **22 of 28 recorded fours** examples of that rhythm. A second rule with perfect protection against false alarms on older calls exposed **19 of those 28** to possible false alarms on later dates. At the recorded times the second rule called 14 of 28 fours H. The count reaches 19 when each interior time can move by ±0.5% of the span and the span by ±20 ms. Of those 19, twelve come from 16 April 2014 and five from the EC2 date, 12 April 2016. This clustering limits what the pooled count tells us about other encounters. A sequence of four clicks could already be complete.

Consider two synthetic sets of gaps in milliseconds.

| Gaps before loss | Both early gaps longer than both late gaps? | After losing click 2 |
| --- | --- | --- |
| 350, 350, 200, 200 | Yes | 700, 200, 200 |
| 150, 550, 200, 200 | No | 700, 200, 200 |

In fact every qualifying five has a rival. Give the first gap 10 ms and the second the rest of the same sum. Losing click 2 produces the same observation. Can we distinguish the rhythms that actually occur in the archive?

## The test on later recordings

For gaps a, b, c, d of at least 10 ms call a five **H** when both early gaps exceed both late gaps and 5(a+b) ≥ 7(c+d), following [#204](https://github.com/DenisSergeevitch/whales2human/pull/204). This names an interval pattern only. Learn from 2005–12 [S01](../../SOURCES.md#s01-dominica-dialogues) EC1 recordings. On separate tagged dates use [S82R](../../SOURCES.md#s82r-recording-identifiers) focal annotations from [Diamant and colleagues](https://doi.org/10.1016/j.ecoinf.2026.103881). These come from repeatedly studied Dominica Sperm Whale Project recordings. URN 1 indicates detection, 0 no detection. The detector can use later audio. Neither flag measures sound at a listener.

Erase one interior click. Express the two surviving interior times as fractions of the span. Pick the closest older example by the larger of the two discrepancies. Compare against all three possible deletions of each older five and every recorded four. A tie goes against H. Count an H success only if the rule wins for **each** of the three possible losses separately. The flag never enters the rule.

Match within date, tag, recording label and 200 ms span band. Average equally over calls per flag in each cell, cells within recording label, labels within date and dates. Only three dates contribute among 14 screened, all in March 2015. The nine cells across five recording labels just clear the [support checks](../../experiments/missing-mark-checks.md).

| Date | URN 0 | URN 1 | Difference in percentage points |
| --- | ---: | ---: | ---: |
| 2 March | 81.88% | 80.48% | −1.40 |
| 26 March | 92.50% | 100% | +7.50 |
| 31 March | 100% | 100% | 0 |
| Equal dates | 91.46% | 93.49% | **+2.03** |

Leaving out 26 March reverses the sign. No matched rival has flag 1. Across all eligible recordings the false H calls on fours split 12/17 and 10/11. Some fours could themselves have lost a mark. Three checks separate these problems.

- **Restore a mark anywhere inside either matched four.** Under fixed weights and the same library the sharp contrast is **+2.026 to +2.255 points**, even allowing selective loss. But if just one observed five was actually a damaged six, removing it can reverse the sign.
- **Change the label alignment.** Moving one transition by one eligible row can change +2.03 to −1.58 points. This post hoc check assumes no particular rate of labelling error.
- **Let each surviving interior time move by up to 0.5% of the span.** At the reported times 194 of 221 H survive every deletion before weighting. Only **9 of 221** are guaranteed throughout those timing ranges. This exact post hoc test goes beyond the planned sufficient margin, which certified none. The tolerance is hypothetical.

## Could any rule do better?

On the **older catalogue alone**, give a rule access to all the answers while designing it. Require correctness across every deletion and allowed displacement of a credited row. If two rows can produce the same observation with opposite answers, at least one must lose that guarantee. An [exact count of these conflicts](../../experiments/missing-mark-caps.md) gives a best balanced accuracy of **81.51%** at the same tolerance. This clears the proposed 80% screen. Even a 50 ms duration band alone gives **85.41%**. The two questions use different information.

After seeing these results we asked how many of the 1,741 H rows could be guaranteed while limiting false alarms. Use a deterministic rule. Count a rival as a possible false alarm if any allowed observation can pass.

| Information and allowed mistakes | Best guaranteed H count |
| --- | ---: |
| Shape alone, zero false alarms | 8 |
| Shape alone, 5% of all 1,522 rivals pooled | 593 |
| Shape alone, 5% separately on 486 recorded fours and 1,036 other fives | 399 |
| Independently known to have started with five, 5% of other fives | 1,216 |

Every pooled optimum sacrifices 62 of the 486 fours. That is 12.76% of a group that may be common among four-click observations. With all fours included and an unknown common fraction of other fives entering through loss, a single rule meeting 5% at every fraction can guarantee at most **400**. These are exact limits for this collection. A rule can memorize the archive. No transfer or real-world loss rate follows.

## A test the catalogue cannot answer by itself

A decoy showed why we needed a transfer test. Keep the specific 24 fours and 52 other fives permitted by the 400-hit solution. Adding an unrelated random number per row and letting the rule memorize it raised expected recovery from 400 to about 807. A rule fixed before fresh random numbers cannot exceed 448 in expectation under a 5% cap in expectation at every common entry fraction. [Calculation and assumptions](../../experiments/missing-mark-caps.md#could-an-irrelevant-number-help).

We then [fixed a new test](../../experiments/missing-mark-transfer-plan.md) on familiar but chronologically separate recordings. Keep duration within ±20 ms alongside the two timing fractions. Take all older H that can be guaranteed with **zero** possible false alarms on older rivals. Accept exactly the observations needed to do that. The rule protects 1,015 of 1,741 older H. On 670 later H, it recognizes 350 at the recorded times but guarantees only **10** over the timing ranges. Span alone guarantees 225. The joint rule needed at least 268 and had to outperform both single rules.

Using only those timing coordinates, the same tolerances and the same rule across periods, **every** rule preserving those 1,015 guarantees risks calling at least 19 of the 28 later recorded fours H. A post hoc check found that limiting possible false alarms to 5% separately on later fours and other fives costs at least 170 older H guarantees while protecting all older rivals. All 19 exposed fours could each be a damaged H, but so could seven of the other nine. Removing only 18 would still leave at least one potential error among ten. The original emitted click counts are unknown. [Full transfer comparison](../../experiments/missing-mark-transfer.md).

## What to measure next

Preserve the total span and seek an independent count of the original clicks, for example on a second recorder with verified source alignment. Test on new encounters with complete four-click controls under both flags. The best current evidence concerns which timing cues can survive an observation error. We did not identify callers, resolve echoes, measure a receiver's exposure or test a behavioral response. The apparent difference does not establish a change in production, adaptation or meaning.

[Field details and counterexamples](../../experiments/missing-mark-checks.md) · [Historical bounds and certificates](../../experiments/missing-mark-caps.md) · [Sources and overlap](../../SOURCES.md#which-recordings-overlap)

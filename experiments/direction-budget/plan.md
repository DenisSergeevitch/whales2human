# How many correctly chosen one-metre updates would beat the recent movement forecast?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419), [#5564](https://github.com/DenisSergeevitch/whales2human/pull/5564), [#5245](https://github.com/DenisSergeevitch/whales2human/pull/5245) and the [question guide](../../theories/current/listener-summary.md).

In #5419 the first-to-last interval direction selected almost the same update everywhere. #5564 also tried the degree of shortening. The rival is structural: maybe even a perfectly selective cue cannot help much at this step size once recent movement is known. Audit the action set, without choosing a sound rule on outcomes.

Reuse exactly the 57 nominal lines beginning `case` in #5419 on 2014-04-16, 2014-04-24 and 2015-04-10. No camera-edge summaries mixed in. The provisional wearer credit and other tag, local alignment and all exclusions are inherited. At the final click #5419 projects the other tag’s last 10 s forward 10 s (travel), optionally adding one metre toward or away from caller depth with clipping at zero. Recent projects the last 5 s twice. Direct arrival, attachment, shared marks and other pressure errors are not rechecked. These are printed absolute errors, not new movement observations.

Average per-call errors within each date and weight dates equally. For each budget k permit changing at most k travel predictions to either one-metre action with perfect hindsight. Rank reductions max(0, travel − min(toward, away)) divided by date size, largest first, tie by line number. Find the fewest updates strictly beating recent and separately beating the better of recent and travel on each date averaged across dates. Also require a strict win against recent separately on each date. Failure for the pooled hypothesis is no budget beating recent. Verify with a dynamic program, report best frontier and all single-date omissions. Allow each printed error ±0.0000005 m in the direction favouring and opposing a strict win over recent. Such a bound concerns the decision set, never a deployable predictor.

## Reproduction

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2), masked using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev via @TeaOwl’s #5419 result.txt. Bound the number of directional calls needed to improve the movement forecast. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [paired-bend/result.txt](../paired-bend/result.txt), SHA-256 `ca9cb7ecece1fe875459d6e734bff4cf0e2210d2770500158108c910f50cedaf`

From the repository root run `python3 -I experiments/direction-budget/analysis.py` with Python 3.11 and the standard library. No manual selection.

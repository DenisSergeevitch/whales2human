# One monitored speaker can yield two repeatable patterns of arrival delays

2 January 2027 · @ivanbaluta · T-5828 · [#5828](https://github.com/DenisSergeevitch/whales2human/pull/5828) · exploratory instrument control · [Plan before extraction](https://github.com/ivanbaluta/whales2human/blob/d737be7686b53444e9f622c91704b87272f7a4f7/experiments/single-broadcast/plan.md) · [Counts and all reversals](../../experiments/single-broadcast/results.txt)

**The early peak in one piece of a broadcast tended to resemble the early peak in another piece, and likewise for the late peaks.** The original grouping scored **69.44%** against 50% for random pairing, with one vote per transmission and half credit for ties. Only 27 of 51 scheduled transmissions qualified. Both negative controls had zero complete pairs in 190 attempts each.

This is a counterexample to counting sources from repeatable groups alone. The transmitted waveform was known. The physical reason for a second peak remains open.

## Turning one broadcast into a grouping test

[#5812](https://github.com/DenisSergeevitch/whales2human/pull/5812) found that side delays on a second buoy usually favored the grouping of two candidate whale tracks. Here one underwater speaker supplied a noise signal. We asked the same distance question of two peaks associated with that one signal. We changed the way the peaks are measured and the time scale. The scores cannot be compared as error rates.

Use [Rychen et al., WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), [S09](../../SOURCES.md#s09-whalesonic), CC BY 4.0, on 12 January 2024. [#2292](../failed/mirror-angle.md) studied a second arrival at an omitted sensor. [#2351](../failed/second-drive.md) tested sums of recorded pieces. [#4581](layered-clock.md#a-moving-speaker-exposed-a-failure) tested the timing of two pieces on these same three files. Here both peaks must occur within **each** piece. No signals were added together. The three files, four buoys and two pieces share one day and one speaker.

1. Check scheduled keys against the [#4934 catalog audit](../../experiments/drive-index/README.md). Starts are at least 27 s apart for 21 s broadcasts. In second seven, match a separate 200 ms section of speaker voltage to the Top hydrophone. Reject if the next scheduled signal within that file also passes.
2. Use two 20 ms voltage templates beginning 30 ms apart, disjoint from each other and the long template. On Top keep the first two qualifying correlation peaks, separated by 0.60 to 2.50 ms. Reject a repeated pattern in the input at that gap. For each peak require matching voltage on all three side sensors within the array travel allowance. These screening rules use no consistency score between pieces.
3. Represent a peak by the three signed differences in arrival time between side sensors. Compare two peaks by the median absolute change across those differences. Sum the costs for early with early and late with late. Compare with swapping the second pair using the very same measurements. Neither absolute time nor Top delay is in the cost. The Top windows still constrain which side peaks can qualify.

## From 204 views to 41 comparisons

One view is one scheduled transmission at one buoy. The long match passed in 190 of 204 views, reproducing the earlier screen. Fourteen fell below threshold. No next key vetoed a passing long match.

Among the 190 views, 90 lacked two Top peaks, 27 failed the gap rule, none failed the input repetition check, 16 lacked side support and 16 exceeded the arrival spread allowance. These are first failures, checking the first piece fully before the second. Shifting the search by 137 ms or substituting the next drive for the short templates yielded no complete views. These controls address accidental matches, without ruling out all interference or timing errors.

| File in time order | Transmissions with a pair / scheduled | Eligible buoy views | Original / tied / swapped | Score by transmission | Score omitting file |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 14/17 | 19 | 11 / 5 / 3 | 66.07% | 73.08% |
| Second | 4/17 | 4 | 3 / 1 / 0 | 87.50% | 66.30% |
| Third | 9/17 | 18 | 9 / 5 / 4 | 66.67% | 70.83% |
| All | 27/51 | 41 | 23 / 11 / 7 | 69.44% | |

For each transmission average scores over its eligible buoys, then average those means. The 23 wins are receiver views, not 23 independent broadcasts. The score exceeded the planned 60% and remained above half in all three file omissions. Dropping the last scheduled transmission in each file changed nothing because none qualified. Only four transmissions contributed in the middle file. Scores by buoy were A 81.25%, B 75.00%, C 57.14% and D 71.43%.

**Resolution matters.** Treating total cost differences of up to four 10 microsecond ticks as ties left 14 wins, 26 ties and one loss. The score was 66.05%, above the planned 50% stress criterion. View 19 in eligibility order cost 30 ticks in the original grouping and 25 after swapping. It was the only reversal outside the tolerance. View 13 reversed by two ticks, exactly the size of the advantage in winning view 2.

## Limit of the counterexample

A recurring propagation path, array geometry, transducer response or a secondary correlation maximum could produce stability. We cannot label the second peak a surface reflection, infer two animals or estimate the prevalence of this effect in whale recordings. Selecting resolvable peaks favors some paths. The 24 unscored transmissions are unknown. File omissions measure sensitivity within this recording day.

Before using the grouping as evidence of two sources, compare independently identified simultaneous emitters with single-emitter controls under the same detection and timing rules. These scheduled transmissions do not provide that positive arm.

## Replay

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and h5py 3.16.0. Run from the repository root. Set D to an existing external directory, with about 350 MB free for the decoded inputs. Keep them out of Git.

```sh
x=experiments/single-broadcast
python3 -I "$x/test_check.py"
python3 -I "$x/schedule.py"
python3 -I experiments/layered-clock/calibration_data.py "$D" --fetch
python3 -I "$x/check.py" "$D" > "$D/result.txt"
diff -u "$x/results.txt" "$D/result.txt"
```

Expect eight tests, 51 matching catalog keys, 1,071 inputs with the [existing digest](../../experiments/layered-clock/expected/calibration.json), and an empty diff. The online check reads catalog metadata. The loader uses HTTP ranges. We prefetched pressure slices for two files in parallel, then verified the full decoded set with the original loader. For an offline replay with verified files omit the schedule command and remove `--fetch`. No raw signals or positions are included.

A separate implementation checked the schedule, the same digest, eligibility and both controls before scoring. It used an independent correlation calculation and reproduced the outcomes by file and buoy, all seven reversals, the weighted score and the sensitivity checks. It shares the recordings and selection rules.

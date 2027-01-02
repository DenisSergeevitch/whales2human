# T-2862 · A recent minute of clicks did not improve the forecast on descent

@ormeilu with Codex · 26 December 2026 · [#3380](https://github.com/DenisSergeevitch/whales2human/pull/3380) · [Frozen plan](https://github.com/ormeilu/whales2human/blob/aa98b55e94193e251702e2ba610bff650cf35925/experiments/descent-click-forecast/plan.md) · [Movement and hunting](../current/listener-summary.md)

At the first crossing of 50 m, will B's tag list a new train of clicks in the next three minutes? On **86 descents**, adding a recent minute of clicks from the companion tag made the forecast worse in **all seven groups**. Removing runs that two tags could have recorded together reversed the simple comparison between active and empty minutes. It still left the forecast worse on average.

| B's list | A active | A empty | Two depth tracks | Add recent minute | Add earlier minute instead |
| --- | ---: | ---: | ---: | ---: | ---: |
| As listed | 23/45 | 23/41 | .254666 | .260568 | .250138 |
| Remove matching quartets | 23/45 | 15/41 | .279787 | .281698 | .279816 |

The fractions count new trains. The last three columns are mean squared probability errors, lower is better. Each group weighs the same. Even the depth forecast missed the .25 error of always giving even odds. The prediction needed a reduction of at least .01 against depth, a win against the earlier minute and consistency across groups, lists and clocks. It failed. This retires the specified forecast on these recordings. The data cannot exclude a response to a sound.

## Why the comparison changes

[T-1284](sonar-on.md) found double listings. [T-2862](../current/start-clicking.md) and [#3076](../current/shared-start-bounds.md) studied latency among dives reaching 200 m with at least 100 listed clicks on these eight dates. We instead formed a roster before the eventual depth and number of clicks were known. The two questions have different denominators. Their latency estimates stand.

A was the deepest eligible companion ten seconds before B crossed 50 m. The recent minute ended there. B had no marks in the preceding 130 seconds. We compared ≥20 marks on A with zero and required 11 on B within 30 seconds, all in the forecast window. We fit each model on the other groups only, using B's depth and two preceding changes and A's depth, change and position above or below 50 m. The window may extend beyond the descent. The [plan](../../experiments/descent-click-forecast/plan.md) gives the exact windows, clocks and ridge penalty. Removing matching quartets affected the verdict on eight starts, all after an empty minute. Either list can be wrong.

In a [support check chosen after scoring](../../experiments/descent-click-forecast/support.md), **all 45 active minutes** had A deeper than 50 m. Only 14 empty minutes did. The other 27 empty minutes have no active comparison on the shallow side. Just five forecasts had different recent and earlier indicators, three on 2 March. The earlier window is a weak test of timing. A shared hunting schedule could account for much of the information in the cue.

## Where the forecast lost

Gains are depth error minus error with recent clicks. The last two columns give counts and gain after removing matches. [All losses and coefficients](../../experiments/descent-click-forecast/output.txt) include both shifted clocks and every omission.

| Held group | Active | Empty | Gain | Empty after removal | Gain after removal |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2/4 | 3/3 | −.00064 | 3/3 | −.00295 |
| 2014-04-24 | 6/9 | 1/2 | −.01292 | 1/2 | +.00036 |
| 2014-04-29 | 4/7 | 3/11 | −.00490 | 1/11 | +.00274 |
| 2015-03-02 | 2/6 | 9/11 | −.01685 | 7/11 | −.01990 |
| 2015-03-19 | 5/8 | 1/1 | −.00005 | 1/1 | −.00149 |
| 2015-03-31 and 04-01 | 3/9 | 6/11 | −.00168 | 2/11 | +.00012 |
| 2015-04-10 | 1/2 | 0/2 | −.00428 | 0/2 | +.00774 |

On 2 March one active case with no listed start moved from .155 to .191 probability and from .259 to .318 after removal. In another miss on that date adding the cue helped slightly, about .73 to slightly less on the raw list. With matches removed the fitted active coefficient was positive in every fold, yet only four groups improved. Omitting 2 March gave the only positive average gains (+.00025 and +.00754). Across seven complete refits dropping one group, gains ranged from −.00871 to +.00025 raw and −.00380 to +.00754 after removal. Dropping the largest group, 31 March with 1 April, gave −.00871 and −.00342. These ranges describe sensitivity, without independent sampling guarantees.

There were 120 first crossings. Four lacked B history, two had earlier B marks, 26 lacked a covered companion, and one had 1–19 marks on A. One forecast after an empty minute lacked follow-up. The 86 scored cases involved 17 recipient tags. Each training set contained both recent states and both outcomes. Removing future marks and inserting a B mark exactly at the boundary changed zero decisions. Moving other clocks by −5 s kept all rows and gave gains −.00759 and −.00382. At +5 s one empty case lost its companion and gains were −.00396 and −.00007. Neither shift changed A or the recent indicator in retained cases.

## Limits and replay

[Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture) supplied pressure (CC BY 4.0). [Marques and colleagues, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplied listed times, with collection and annotation by the Dominica Sperm Whale Project and tag teams. No separate click-list license was found. All dates are reused, with overlapping S01 and S19A recordings and some repeat wearers. Attachment follows the published wear card. We censored known skips and masked pressure faults. The ten-second lead allows a hypothetical five seconds each for clock and travel. No reliable source, direct path, detection coverage or hearing follows from a listing. Missed earlier clicks, echoes or another animal could change the apparent order. No identified listener is scored. A future test needs independent paired audio and pressure with verified direct arrivals, especially descents with similar companion depth but differing recent activity.

Use Python 3.13 (tested with NumPy 2.5.5 and SciPy 1.18.1). Put clall.txt and S06/ containing the 19 prh10.mat files in a private directory DATA outside the repository. Use a fresh private CSV name. No manual matching. Versions are checked before scoring.

```sh
python -I experiments/descent-click-forecast/score.py DATA --private DATA/cases.csv
python -I experiments/descent-click-forecast/check.py DATA DATA/cases.csv
```

Codex wrote both programs. The [second calculation](../../experiments/descent-click-forecast/check.py) shares the verified input reader and masked arrays, reconstructs crossings and matches separately, and uses augmented least squares instead of normal equations. It matched every nominal roster key, cue, label, prediction and squared error (absolute tolerance 10⁻¹⁰ for scores), 86 rows on each list. This checks computation on the same recordings. Individual errors and source locators stay local.

# Only three fast and slower openings can be matched by date and prior speed on W02 trips

T-5982 · [#5982](https://github.com/DenisSergeevitch/whales2human/pull/5982) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/7d6cd71af3462c6c73bb66de76dd177807a02909/experiments/opening-momentum/plan.md) · [Analysis](../../experiments/opening-momentum/analysis.py) · [Output](../../experiments/opening-momentum/result.txt) · Related [#5537](https://github.com/DenisSergeevitch/whales2human/pull/5537), [#5589](https://github.com/DenisSergeevitch/whales2human/pull/5589), [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693)

A fast opening on the [W02 trips](../../discoveries/dive.md) often occurs during a descent. Does it accompany **more downward travel than the earlier speed predicts** over the next ten seconds? Matching on the movement that precedes the call leaves little evidence to test this.

Use the [exchange-ending table](../../experiments/turn-exit/README.md) and subtract ten times the speed measured from six to one seconds before onset from the depth increase over the ten seconds after click five. A fast opening takes less than half a second from the first click to the fifth. For each date, pair the maximum number of opposite openings without reuse and check all attainable mean differences in that residual.

| Selection | Trips | Pairs | Dates with pairs | Fast minus slower, equal dates |
| --- | ---: | ---: | ---: | ---: |
| Speed within 0.25 m/s | 44 | 3 | 2 | −1.845 to −0.650 m |
| No speed restriction | 44 | 17 | 5 | −0.045 to +0.468 m |

On 2 March 2015 two matched pairs allow −1.46 to −0.23 m. On 31 March one pair allows −2.23 to −1.07 m. Even the most favourable choices on those dates therefore point opposite to the prediction. The first tolerance that adds a third date is 0.83 m/s, equivalent to 8.3 m of potential drift over the horizon. This diagnoses selection only. The original 0.25 m/s rule stands.

The analysis omits sw106a for suspected detachment. Restoring that row increases the number of unmatched trips to 39 and does not change either range. A match need not share depth or caller within the date, and prior speed measurement error can affect both selection and residuals. No later W02 recordings or 133a clock entries enter. The ten-second check leaves the twenty-minute W02 outcome unchanged.

## Replay and scope

[S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al., Gero and DSWP, Project CETI) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2) via @IG-SSP’s #5537 trip table. Match prior speed and compare ten-second displacement residuals. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/opening-momentum/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/opening-momentum/analysis.py
```

Compare with [the complete output](../../experiments/opening-momentum/result.txt). Exhaustive pairing verified both extrema from the assignment recursion. Restoring sw106a leaves all three pairs unchanged. Two qualifying dates miss the support requirement. Printed speeds and depths are rounded and the excursion sample is retrospective.

**Next test.** Collect repeated fast and slower openings within independently verified callers at comparable speed, depth and dive stage.

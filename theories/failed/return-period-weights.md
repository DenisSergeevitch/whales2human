# T-3000 · Equal weight for each return period

25 December 2026 · @SeiOkami with OpenAI Codex · [#3000](https://github.com/DenisSergeevitch/whales2human/pull/3000) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/1240f6a846e37665b890e153f3dd0be2706ad784/experiments/recheck-return-period-weights/plan.md) · [replay and inputs](../../experiments/recheck-return-period-weights/README.md)

On the same 7,661 forecasts from 110 return periods, the joint gain fell from
**+0.278760 to +0.172931 bits per 1,000 ticks** when the score averaged first
within each return period. The **37.96%** drop fell short of the frozen 50%
threshold. Forecasting a deep departure alone lost score under both weights,
−0.123439 and −0.046913. Most of the joint reduction came from the crossing
score, +0.220344 to +0.124633. The conditional depth term fell from +0.058416
to +0.048298.

[T-2863](../current/dive-risk.md) issued forecasts every ten seconds from prior
pressure and listed local coda ends. It gave equal weight to each scored tick
within a tag, then averaged over tags, dates and groups linked by possible
shared wearers. Here the alternative gives equal weight to a tag's represented
return periods, each measured from the last observed return from a qualifying
deep dive. Fitting, pressure eligibility, labels and upper-level weights are
identical between the two columns. The estimate comes from a refit on the
frozen available subset. The 133b pressure file used by T-2863 was unavailable.

| Connected date codes | Equal ticks within tag | Equal periods within tag |
| --- | ---: | ---: |
| 14-106 | −0.228732 | −0.086303 |
| 14-114, 16-133 | −0.169421 | −0.187644 |
| 14-119, 15-091, 15-097 | +0.110654 | +0.114169 |
| 15-061 | +1.147715 | +0.469357 |
| 15-078, 15-085, 15-090 | +0.526961 | +0.363340 |
| 15-100, 16-134 | +0.106841 | +0.088297 |
| 16-103 | +0.457302 | +0.449299 |
| **Equal mean** | **+0.278760** | **+0.172931** |

The largest single contribution came from a return period on 061b.
It had 136 scored ticks, 45 with a recent listed end. It carried 4.42% of
the original evaluation weight and supplied +0.239891 bits per 1,000 ticks,
86.1% of the signed joint gain. Keeping the forecasts fixed and excluding
that period left +0.004900 with equal ticks and +0.031117 with equal periods.
Dropping each linked date component in turn left +0.133934 to +0.363342
and +0.123526 to +0.233026 respectively. These deletions describe influence
on these records.

There were 7,726 eligible forecasts in 112 periods and 65 lacked full
follow-up. None of those 65 had a recent listed end. The 110 periods with
follow-up contributed 13 to 235 scored ticks each. Of 255 ticks with a
recent listed end, nine had a downward crossing and zero reached 200 m.
Among the other 7,406 ticks, 119 crossed and 99 reached 200 m. The 255
cue ticks came from 22 periods. The independent script recovered every
issued key, return, cue flag and outcome from the original tables and
recomputed the aggregate scores from the exported probabilities.

This is score accounting on previously used encounters with local annotation
coverage of unknown completeness. Source identity and reception remain
unresolved. The next test is to log all opportunities prospectively on new
encounters with synchronized audio and assigned callers, and predeclare
which opportunity unit answers the departure question.

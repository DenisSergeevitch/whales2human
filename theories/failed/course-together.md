# Course agreement at the same Blake coda loses its advantage without 16 April

T-5945 · [#5945](https://github.com/DenisSergeevitch/whales2human/pull/5945) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/e7f1bad04cd607cb397cffeaa90165ef948f7db3/experiments/course-together/plan.md) · [Analysis](../../experiments/course-together/analysis.py) · [Output](../../experiments/course-together/result.txt) · Related [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112), [#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260)

Could listeners turn together even when the average direction of turning varies from call to call? The [Blake analysis](coda-answer.md) measured a mean toward the caller. Here agreement means a smaller absolute difference between the two course scores at the same coda than across different codas in the same recording.

Each score is the cosine toward the proposed caller in the minute after the coda, adjusted by subtracting 0.3 times the corresponding value in the preceding minute. Of 814 scored rows including earlier controls, 381 are at 191 actual coda keys in 58 recordings. At 105 keys there are multiple rows and 90 have a pair at least 15° apart in bearing. Only 29 also have other multirow codas with comparison directions at least 142 seconds away. This separates the smoothed windows.

| Recording date | Recordings | Same coda | Other coda | Advantage |
| --- | ---: | ---: | ---: | ---: |
| 10 Sep 2018 | 1 | 1.171 | 1.135 | −0.036 |
| 29 Nov 2018 | 1 | 0.577 | 0.569 | −0.008 |
| 16 Apr 2019 | 3 | 0.570 | 0.702 | +0.132 |

The comparison uses 59 simultaneous and 276 directed cross pairs. Averages weight coda keys equally within recordings, recordings equally within dates and then dates equally. The positive mean of +0.02944 fails on dropping April. Even there recording 20190416T180618Z contributes −0.151.

Allowing overlapping windows gives 79 coda keys on seven dates, with +0.00238 and both signs under single-date deletion. The directional score depends on the caller bearing as well as the apparent listener’s motion. Identity switches, smoothed headings and a shared environment can all affect agreement. This limits the inference to a failed consistency check on the published tracks.

## Replay and scope

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO via NOAA, detector by @abarsegov, tracks by @lemonleks) via @sergey-nechaev and @lemonleks’s #3198 score-courses.csv. Compare simultaneous course agreement to other coda moments. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/course-together/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/course-together/analysis.py
```

Compare with [the complete output](../../experiments/course-together/result.txt). An ordered join checked all paired differences. Omitting one date gave −0.022 to +0.062. Three dates supply separated controls. Different directions can share a physical source or common drift.

**Next test.** Measure synchronized, independently located tracks across new calls and equally spaced uncued intervals.

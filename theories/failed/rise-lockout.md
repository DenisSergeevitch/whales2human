# With one warning per 30 seconds, recent codas add two false rise alerts and no extra hits

T-5980 · [#5980](https://github.com/DenisSergeevitch/whales2human/pull/5980) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/e1753af49cad159925112c5a611ce2962befb8f5/experiments/rise-lockout/plan.md) · [Analysis](../../experiments/rise-lockout/analysis.py) · [Output](../../experiments/rise-lockout/result.txt) · Related [#5480](https://github.com/DenisSergeevitch/whales2human/pull/5480), [#5586](https://github.com/DenisSergeevitch/whales2human/pull/5586), [#5647](https://github.com/DenisSergeevitch/whales2human/pull/5647), [#5568](https://github.com/DenisSergeevitch/whales2human/pull/5568)

The [rise forecast](rise-clock.md) issues a probability every ten seconds for a 30-second outcome. Giving each model its own 30-second wait after warning removes nearly half its positive decisions. A recent other-labelled coda still does not improve the warning score.

Of 37,560 original grid times, 194 reached the parent’s activity and pressure screens. Nine tags contributed over six dates. A hit means that the first sustained two-metre crossing within 30 seconds was upward. B uses the existing movement and activity history, C adds a coda end from the past ten seconds, and L instead uses the ten-second interval ending a minute ago.

| Rule at 0.5 | Hits | False warnings | Blocked candidates | Positive ticks left unwarned | Mean score |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | 28 | 26 | 45 | 53 | 0.01604 |
| C | 28 | 28 | 50 | 53 | 0.00924 |
| L | 30 | 22 | 44 | 51 | 0.05783 |

One point per hit and minus one per false alert are averaged per eligible tick within each tag, then by date. On sw14_119a, B warned at tick 212 and blocked tick 213, a positive. C had already warned at 211 and blocked both 212 and 213. A blocked prediction never restarts the waiting period.

The C minus B score of −0.00681 comes entirely from 29 April 2014. Without the wait, C gets 52 hits and 54 false warnings to B's 51 and 48, and the weighted difference is −0.00732. Against L, the waiting rule leaves C behind by 0.04859 with omission differences from −0.06456 to −0.03478. L overlaps the longer history features. The comparison cannot identify a biological response lag.

## Replay and scope

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2), masked using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev via @khakhulin’s #5480 case probabilities. Simulate an alert lockout separately for each published model. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/rise-lockout/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/rise-lockout/analysis.py
```

Compare with [the complete output](../../experiments/rise-lockout/result.txt). Independent earliest-candidate selection reproduced every warning. No date omission gave the recent cue a gain over history. Warnings describe overlapping pressure targets on reused tags. A label does not verify who called, when the cue arrived or how many ascents occurred.

**Next test.** Evaluate a preset warning interval on fresh paired tags with independently timed calls and ascent onsets.

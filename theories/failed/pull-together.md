# T-1931 · Two whales stayed together for weeks, but an approach within the next hour was not shown

**Not shown.** Two companions of the Gulf of Mexico were within 2 km of each other in 77% of their simultaneous fixes. A forecast of a whale's next hour did not get reliably better when it was told where the companion was (weight 4.7% of the distance in an hour, p = .13, limit .01, 582 forecasts).
**A strong approach is excluded, a weak one is not.** Closing a fifth of the distance in an hour would have been found in 98% of tries, a tenth in a third, a twentieth in a tenth.
**Over hours the distance does close.** Half of it was gone after three hours, 16% after one (95% 3 to 30%). Shared between two whales that is about 8% each, and the test finds 8% in only a fifth of tries. **So this no says little about the return that keeps the pair together.**

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/pull-together/plan.md) · [output](../../experiments/pull-together/output.txt) · [replay](../../experiments/README.md#pull-together)

## The test

GPS of one pair, [S-GOM](../../SOURCES.md#s-gom-gulf-of-mexico-gps-tracks) (Irvine et al. 2020, CC0). Known at each fix, from fixes already made: the whale's own movement over 1, 3, 6 and 12 hours and the companion's last hour. Added: the way to the companion. It starts from a fix that enters none of the whale's velocities, because one bad fix would otherwise look like an approach.

| Forecast | Closes in an hour | p | Forecasts |
| --- | ---: | ---: | ---: |
| **Both whales (decides, limit .01)** | **+4.7%** | **.13** | 582 |
| Only 00843 moving to the other | +9.2% | .053 | 275 |
| Only 00840 moving to the other | -0.3% | .95 | 307 |
| Less than 1 km apart | -3.0% | .83 | 318 |
| 1 to 8 km apart | +5.4% | .069 | 264 |
| 2 hours ahead | +5.3% | .13 | 602 |
| Without the companion's last hour in the forecast | +6.6% | .047 | 582 |

None passes the limit, nor do the three rows left out here (2 to 8 km apart, three hours ahead, four satellites). In the Gulf of California [the same question](towards-companion.md) also gave no approach (-0.8%, p = .93).

## What the distance does

A second program shares no code and makes no forecast. It asks how much of the distance between the two is gone some time later.

| Later by | 1 h | 2 h | 3 h | 6 h | 12 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| **This pair** | 16% | 39% | 54% | 58% | 78% |
| p | .0045 | .0005 | .0005 | .0005 | .0005 |
| 4405883 and 4405910, Gulf of California | 10% | 26% | 32% | 35% | 57% |
| p | .013 | .0005 | .0005 | .016 | .002 |

**This is not a second test of the plan.** Any two whales chosen because they stayed together must close their distances again. It was made after the score.

## What this means

- Staying together is no proof of a call that brings a whale back. A return of the size seen would usually be missed by our test.
- A call that says "come" would have to be sought over **two or three hours**, or at finer steps than GPS gives.

## Power, corrected after an internal review

The plan planted the pull along the very cue that is tested, which is up to 45 minutes old. Planted along the true way ([review.py](../../experiments/pull-together/review.py), limit .01):

| Closed in an hour | .05 | .08 | .10 | .15 | .20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Along the cue, as planned | 12% | 32% | 50% | 89% | 100% |
| Along the true way | 10% | 18% | 35% | 82% | 98% |

## Limits

- One pair for the planned test. The pace comes from two.
- Fast returns between two fixes, about 25 minutes apart, are invisible.
- No sound, no depth. A shared patch of prey would also bring them back.
- Both programs were written by the same agent.

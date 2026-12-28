# T-1931 · Whales that dived while a companion was hunting hunted nearer to its depth, but a shared drift of depth explains it as well

**The planned test passed, and then turned out to be too easy.** With a companion within 5 km already at the bottom, the whale that dived next went 14% of the way from its own usual depth to the companion's (247 dives of 8 whales, p = .012, limit .05).
**But made-up whales that ignore each other pass it too,** in 20 to 70% of tries, if 30% of the variation of their depth is a common drift that lasts one to eight hours. Prey that rises and sinks would be such a drift. Against the companion's *later* dives only, a stricter comparison, p = .09.
**So this is no sign yet that one whale goes where the other is.** It is also one of about eight depth questions to the same whales.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/first-down/plan.md) · [output](../../experiments/first-down/output.txt) · [replay](../../experiments/README.md#first-down)

## Why this question

Close companions hunt at a little more alike depth in the same dive than in neighbouring dives ([T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566), open). That test did not ask who was there first. Here one whale is already hunting, and the other has only just left the surface.

## The test

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Irvine et al. 2019, CC0. Forecast: B's hunting depth in the dive that starts now, from its own last twelve dives and its own level. Added: the depth of A over its last five minutes at the bottom. Chance: A's neighbouring dives, taken at the same time since their start. The plan says that a likeness that lasts for hours cannot count then. **That is wrong,** see below.

| A when B dives | Dives | Way to A's depth | Partial r | By chance, 95% below | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **At the bottom, within 5 km (decides)** | **247** | **+14%** | **+.174** | +.139 | **.012** |
| At the bottom for 1 to 5 minutes | 71 | +54% | +.525 | +.360 | .001 |
| for 5 to 15 minutes | 133 | +5% | +.051 | +.142 | .27 |
| for more than 15 minutes | 87 | +11% | +.153 | +.220 | .18 |
| 0 to 1 km away | 97 | +28% | +.328 | +.258 | .007 |
| 1 to 5 km away | 176 | +13% | +.156 | +.170 | .069 |
| 5 to 20 km away | 140 | +1% | +.006 | +.078 | .64 |
| 20 to 300 km away | 159 | -12% | -.130 | +.016 | .69 |

- **Near and fresh is where it sits:** within 1 km, and when A had reached the bottom at most five minutes before. A layer of prey many kilometres wide would not do this, since at 5 to 20 km nothing is left. A local patch would.
- **In metres** the pull is easier to see upwards. When A hunted over 100 m higher than B's last dive, B went 75 m higher than last time (82 dives). When over 100 m deeper, 5 m deeper (46 dives). Returning to one's usual depth is part of these figures.

## Why the comparison was too easy

Found in an internal review after the score, by a second agent of the same kind, and repeated by us ([review.py](../../experiments/first-down/review.py)).

B's own last dives are taken out of the forecast. That also takes out most of what A's *earlier* dives share with B. So they are weak substitutes for A's present dive.

| Substitutes for A's present dive | Their mean r | p |
| --- | ---: | ---: |
| Six before and six after, as planned | +.05 | .011 |
| Only earlier dives | +.01 | .0008 |
| **Only later dives (stricter)** | **+.12** | **.087** |
| Only the one before and the one after, 156 dives | +.10 | .056 |
| Later dives, A at the bottom for 1 to 5 minutes, 73 dives | +.28 | .001 |
| Later dives, A within 1 km, 95 dives | +.17 | .035 |

With made-up depths at the real times of the dives, and no effect of one whale on another:

| Common drift lasts | False yes, 15% of the variance common | 30% common |
| --- | ---: | ---: |
| 1 hour | 27% | 72% |
| 2 hours | 28% | 62% |
| 4 hours | 15% | 43% |
| 8 hours | 14% | 20% |
| 24 hours | 6% | 10% |

Without any common part it is 4%. The power and the 2% of false alarms in the plan were found with one of the substitutes as the truth, so they could not show this.

- A drift of one or two hours with 30% gives a mean r of +.18, as large as the real one. How prey really drifts there is not known.
- **No comparison with other dives cures this.** The first minutes after A has reached the bottom, and the first kilometre, also pass with later dives only. But so do made-up whales that ignore each other ([fair.py](../../experiments/first-down/fair.py)): with 30% common drift over one hour in 47% and 32% of tries. The +.53 of the first minutes would need a drift that makes up more than 60% of the variance. We do not know that it does not.
- **Depths alone cannot tell** whether a whale goes where the other is or whether the prey moved under both.

## Trying to break it

| Change | Partial r | p |
| --- | ---: | ---: |
| Without any one whale as the diver | +.140 to +.226 | .006 to .047 |
| By ranks | +.146 | .029 |
| Chance from A's 2, 3 or 10 dives before and after | +.157 to +.178 | .003 to .016 |
| B's forecast also knows A's last finished dive | +.200 | .006 |
| Also the hour of the day, or B's rest before the dive | +.157, +.172 | .013, .010 |
| Also a mean for each six hours | +.110 | .038 |
| Other limits of depth and bottom | +.180, +.198 | .006, .015 |
| Second program, no shared code, other score, 280 dives | | .029 |

All of these were run after the score except the rows on single whales and on limits, which were planned. Leaving out one half day lowers r to +.105 at worst.

## What this means

- The likeness of [T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566) is also there when one whale is first and the other comes after. Nothing here says that the order matters. (T-1566 moves whole records along and keeps their order, so its comparison is another one.)
- **For other tests in this project:** when a whale's own past is taken out of the forecast, the companion's past dives are not a fair chance comparison. Later ones are stricter but not enough. Test on made-up whales with a common drift first.
- What would tell more: pairs with sound. Does the pull vanish when the first whale is silent at depth?

## Limits

- 247 dives come from 30 blocks of six hours and some 200 different dives of the companion.
- A's time of arrival at the bottom is told from the greatest depth of its whole dive, which B could not know. Judged from the depths so far, the review found the link as strong (149 dives).
- Two groups in one sea, 2007. Many of the dives also entered [T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566), so this is no independent support for it.
- About eight depth questions were asked of these whales. No correction is made for that. With one, p = .012 would not pass.
- The rows on time and distance were not to decide, and they overlap.
- Clocks of the tags cannot be checked ([T-1669](https://github.com/DenisSergeevitch/whales2human/pull/1669)). An error of minutes would change who counts as first.
- No sound. Both programs were written by the same agent.

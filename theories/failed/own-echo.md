# T-2731 · Does a sperm whale keep its clicks off the echo of the surface?

**No, and the answer is sharp.** A hunting sperm whale goes on clicking while the echo of the sea surface is on its way back, so some echoes return during a later click of its own. A radar in that place changes its rhythm so as not to be deaf at the wrong moment. The whales do not. On 115 tags from many seas the echo falls on a later click as often as it would with a slightly wrong delay: +0.1% (95% over tags -1.6 to +1.9), with 144,000 such meetings expected. For the next click alone it is also +0.1% (-1.6 to +1.9).

2026-12-24 · planned test, not seen · @boris-timofeenko · [#2731](https://github.com/DenisSergeevitch/whales2human/pull/2731) · [Plan](../../experiments/own-echo/plan.md) in [77aee72](https://github.com/boris-timofeenko/whales2human/commit/77aee72d504cbcd255eed6d2ac86362a2eb33512), before the tags of the vote were scored · [Output](../../experiments/own-echo/results/)

**Corrected on 25 December 2026, after review.** This page said that the echo comes "just when its next click is due" and that the 144,000 meetings are with the next click. Both were wrong. The echo mostly comes after the next click, and the program counts whichever later click is nearest to the echo. The scores of the vote do not change. See [Which click is counted](#which-click-is-counted).

## Why ask

At 400 to 900 m the echo from above takes about 0.5 to 1.2 s. The gap between clicks is usually shorter: in the clicks of the vote the median gap is 0.52 s and the median delay of the echo 0.88 s. So one or more clicks have mostly gone out before the echo is back. The surface is the largest and steadiest thing a whale can hear itself from, and its own click is far louder than any echo. If the whale wanted this echo, or wanted to keep it from covering the echoes of prey, it could shift its rhythm a little. We found no study that asks this of sperm whales (one search on 24 December 2026).

## The test

For every click below 300 m the echo is due after twice the depth at 1,510 m/s. We count how often a later click comes within 15 ms of it. Then we do the same with a delay that is 1 to 10% wrong. No whale can avoid an echo that is not there, so avoiding shows as a notch at the true delay.

| Tags | Expected meetings | At the true delay (95% over tags) |
| --- | ---: | ---: |
| 2014 to 2016, seen before the plan | 42,000 | -2.1% (-5.1 to +1.1) |
| **All others, the vote** | **144,000** | **+0.1% (-1.6 to +1.9)** |
| The same with 3% of the meetings taken out by hand | | -2.8% (-4.5 to -1.2) |
| The same with 10% taken out by hand | | -9.6% (-11.1 to -8.1) |

### Which click is counted

The [plan](../../experiments/own-echo/plan.md) defines a meeting as a next click within 15 ms of the echo. The frozen [score.py](../../experiments/own-echo/score.py) does something else: it takes the later click nearest to the echo, whichever it is. @DenisSergeevitch found this at review. The table above gives the score as the program was frozen. [which_click.py](../../experiments/own-echo/which_click.py), written after the vote, gives the rest ([output](../../experiments/own-echo/results/which-click.txt)), for the 115 tags of the vote:

| Meeting with | Counted at the true delay | Share |
| --- | ---: | ---: |
| The next click | 43,866 | 29% |
| The second click | 89,457 | 59% |
| A later one | 18,086 | 12% |

The echo comes more than 15 ms after the next click in 87% of the 2.55 million usable clicks, and more than 15 ms before it in 11%.

**The next click alone,** as the plan has it, gives +0.1% (+0.06%, -1.6 to +1.9), with all else as in the frozen program. If the meetings expected are taken only from the two gaps that touch the next click, it is +0.4% (-1.3 to +2.1). On the tags of 2014 to 2016 it is -1.6% (-5.6 to +2.8). This is a check after the vote, not a second vote. It agrees with the vote.

The smaller groups of tags in the output lie between -2.3% and +3.8%, and each range over tags holds zero.

**A second program** that uses no wrong delays looks at the next click alone. It reads the time from the echo to that click in steps of 20 ms. Within 10 ms of the echo there are +0.3% (-1.6 to +2.5) more clicks than a smooth curve through the neighbours asks for.

## What this says

Whales that dodge even one meeting in 50 would stand at the edge of the range, and one in 30 would be seen. So the rhythm of hunting clicks is set without regard to the surface echo. Either the whale does not need that echo, or a click on top of it does no harm.

## Limits

- The depth is the depth of the tag. An error of 1% in depth or in the speed of sound moves the echo by about 8 ms. We therefore also print the lowest value within 2% of the true delay: -0.2%.
- The echo of the bottom and echoes of prey are not tested. The tables hold no height above the bottom.
- The click marks come from others. A click lost under its own echo would look like avoiding, and there is none to explain.
- The first look at the tags of 2014 to 2016 was a free search. Many of these deployments have served other questions in this project.

## What to preserve

A wrong delay is a free control for any question about echoes: the same whale, the same rhythm, an echo that is not there.

**Next decisive test.** Tags with a measured height above the bottom ([S744A](../../SOURCES.md#s744a-azores-click-trains) has some): does the rhythm keep clear of the bottom echo, which carries food?

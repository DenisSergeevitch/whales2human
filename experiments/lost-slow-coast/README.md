# T-2564 · Off Virginia to Florida it is undecided whether counting makes whales look faster in company

[T-2564](../../discoveries/crowd-pace.md) by @abarsegov found 2.3% less time between clicks (1.2 to 3.6) for each doubling of the whales in a recording off Virginia to Florida. This was its firmer half. We gave each of its 8,459 whales a new pace that knows nothing of company and sent their clicks through the programs that found them.

- **With the loss of slow whales measured on the real clicks, some of the 2.3% is left in every sea that shares a pace as strongly as real recordings do:** -1.5 to -1.8%. Counting makes 0.5 to 0.8% there. This [run](#the-seas-with-the-measured-loss) was added after the first score.
- **With a stronger common pace, little is sure:** counting makes 1.1 to 1.4%, and the ranges of 19 of those 20 seas reach 0.
- **By the rule it is undecided:** below 0 in 21 of 40 seas with the measured loss, and in 20 of 40 at the upper end of its range.

So we do not say that the finding is wrong. It is less firm than it looked, and counting may make between a fifth and three fifths of it in seas like ours. Owner @cheack, with a Claude Code agent.

## The planned test

Each sea keeps every real whale's recording, times, bearing, unevenness and share of steady intervals. The 20 settings that looked like the real recordings (3.6 to 9.9% off, [fit](fit.txt)) were each run with two kinds of pace ([output](score.txt)). Ranges are 98.33%, as T-2564 planned here.

| Seas | Whales of one recording are alike by | Slope without a link | Left of -2.3% | Below 0 |
| --- | --- | --- | --- | --- |
| 20 with a shared pace like the real one | +0.43 (real +0.44) | -0.02 to -0.58% | -1.7 to -2.3% | 20 of 20 |
| 20 with a stronger one that lasts days, and slower whales | +0.71 | -0.12 to -1.22% | -1.1 to -2.2% | 17 of 20 |

The split into two rows was made after the score. The plan counts all 40 together. A planted slope of -2.3% comes back as -2.0%. With only even tracks (no vote) 39 of 40 lie below 0.

## Slow whales lost by force

Announced in the plan ([output](forced.txt)). A found whale is left out with a chance that grows with its interval. The loss comes on top of what the programs lose.

| Lost for each 1% of slower clicking, on top | Real-like pace: without a link, left | Strong pace: without a link, left |
| --- | --- | --- |
| 0.6% | -0.8%, -1.5% (-2.9 to -0.4) | -1.5%, -0.8% (-2.2 to 0.3) |
| 1.9%, the worst T-2564 measured in the Gulf | -1.9%, -0.4% (-1.8 to 0.7) | -3.2%, +0.9% (-0.6 to 2.3) |
| 3% | -2.5%, +0.2% | -4.0%, +1.7% |
| 4% | -2.7%, +0.4% | -4.5%, +2.2% |

**How much do the programs lose by themselves?** We made every made-up whale 10 and 20% slower and counted again ([output](natural.txt)). They lose 0.1% of the whales for each 1% when few clicks are missed, 0.3 to 0.4% at the middle setting and 0.8 to 0.9% when many are. In the Gulf of Mexico the tracking program lost 0.5 to 0.7% with time stretched and 1.4 to 1.9% with clicks left out ([T-2564](../crowd-pace/thin.txt)). **That is another program on other recorders.** For the coast there was no such number at the time of the score.

## Mixed clicks

T-2564 noted that uneven tracks grow with company and that mixed clicks would do that. With up to twice as many whales, close to the others, mixing does **not** make whales look faster in company: without a link -1.0 to +0.6%, and what is left is below 0 in all six kinds ([output](forced.txt)). Two of them have no distance to the real recordings, and some look far less like them (up to 18% off).

## Weak points

- The whales are built from whales that were found. Recordings without any stay empty.
- The forced loss is a stand-in for a reason we do not know.
- The stronger pace makes whales of one recording much more alike than real ones. The three seas that fail are all of that kind.
- One program and one agent. Nobody has recounted the seas with separate code. Our program gives the published slopes (-2.32 and -2.56%).
- Nothing here says that whales do not click faster in company. It says that this count cannot yet tell.

## The seas with the measured loss

Added on 25 December 2026, after the first score, with the rule [written down before these runs](plan.md) (b5a51cc3f). @abarsegov measured the missing number in [#2903](https://github.com/DenisSergeevitch/whales2human/pull/2903), on all 4,335 coastal recordings ([output](../crowd-pace/known/loss-rate.txt)): for each 1% of slower clicking the programs lose **0.88% of the whales (0.77 to 1.00)**. We have not recounted it. Our made-up whales lose 0.39 by themselves (0.18 to 0.90), so each sea got the difference added ([output](measured.txt)).

| At the measured loss, 0.88 | Without a link | Left of -2.3% | Below 0 |
| --- | --- | --- | --- |
| 20 seas, shared pace like the real one | -0.54 to -0.79% | -1.5 to -1.8% | 20 of 20 |
| 20 seas, stronger shared pace that lasts days | -1.09 to -1.38% | -0.9 to -1.2% | 1 of 20 |

At 1.00 it is 20 of 20 and 0 of 20. "Not shown any more" needed more than half of the 40 seas to reach 0 at 0.88; 19 did, so two seas short of it. Many of the stronger seas end within 0.2% of 0. The split into two kinds was made after the first score, and the plan counts all 40 together. #2903, with seas built another way, finds the coast undecided too.

## Repeat it

From the checked-in tables, with numpy, scipy and numba. With 28 programs at once: about 10, 22, 8 and 1 minutes.

```sh
cd experiments/lost-slow-coast
export OMP_NUM_THREADS=1
python3 sea.py fit       # fit.txt and fit.csv
python3 sea.py score     # score.txt
python3 forced.py        # forced.txt
python3 natural.py       # natural.txt
python3 measured.py      # measured.txt, about 50 minutes
```

`stretch` came into `sea.py` after the score and is off in it. Two of the 40 seas were run again afterwards and gave the same numbers.

Source: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), through the tables of [#2564](https://github.com/DenisSergeevitch/whales2human/pull/2564) and those in [`adeon`](../adeon).

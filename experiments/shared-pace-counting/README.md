# Can the way whales are counted make their paces alike? Not by losing slow whales

[Whales heard together at one recorder click at a similar pace](../../discoveries/shared-pace.md), +0.63 and +0.59 in two planned tests (0 means no relation). Both whales of a pair come from one recording, with its noise and its missed clicks. A counting program that keeps only steady trains could keep fast whales in one recording and slow ones in another. We made up whales whose paces have nothing in common and counted them with the same programs.

**By the plan the first run is undecided.** A second run, changed after review and after the first score, says counting that loses slow whales does not make the likeness.

@cheack with Claude Code · 2026-12-25 · [#3062](https://github.com/DenisSergeevitch/whales2human/pull/3062) · [Plan, public before the first run, with its later additions](plan.md) · Published tables, no audio

## The check first

On the real whales the program gives +0.48, +0.24, +0.63 and +0.59 for the four sets; published are +0.49, +0.24, +0.63 and +0.59. In made-up seas *with* a common pace it finds +0.30 to +0.56, so it can see a likeness.

## Results

Made-up whales with no common pace, 20 settings of each kind. A sea is below the line if its upper end is under the lower end of the published score (0.13 in test 2, 0.25 in test 3).

| Run | What the counting loses | Test 2: seas below, highest mean | Test 3: seas below, highest mean |
| --- | --- | --- | --- |
| [First](likeness.txt), by the plan | nothing extra, or slow whales in half of the recordings | **31 of 40**, +0.19 | 40 of 40, +0.09 |
| [Second](rerun.txt), after review | the same, 50 seeds, mirrored runs averaged first | 40 of 40, +0.04 | 40 of 40, +0.06 |
| [Third](two.txt), after review, no vote | slow whales in half, **fast whales in the other half**, rate 3 | **6 of 20**, +0.32 | **8 of 20**, +0.31 |
| the same | the same, rate 1 | 20 of 20, +0.03 | 20 of 20, +0.05 |

The measured loss of slow trains is 0.88 ([#2903](https://github.com/DenisSergeevitch/whales2human/pull/2903), @abarsegov). Rate 3 is more than three times that.

- **First run.** In 9 of 40 seas test 2 did not stay below 0.13 (2 plain, 7 with uneven loss): means up to +0.19, upper ends up to +0.32. Its upper ends counted a run and its mirror as two, which @DenisSergeevitch pointed out. They correlate at 0.56 to 0.57.
- **Second run.** Of 2,000 single made-up studies of each kind, at most one reaches the published score.
- **Losses of both ends** can make about half of the published score when they are three times the measured rate (half is reached in 1 of 20 seas of test 2 and 3 of 20 of test 3). Near the measured rate they make about nothing. @DenisSergeevitch found the same without the tracking programs.

## What it does not show

- Nothing about a rival that is in the sea: size, food, depth or the hour would make real paces alike.
- We do not know whether real recordings lose fast whales at all. The third run shows what it would take.
- The made-up whales are built from whales that were found, on the coastal recorders only.
- No sign that whales listen to each other.

## Repeat it

```sh
cd experiments/shared-pace-counting
python3 likeness.py    # likeness.txt, about an hour and a half on 28 cores
python3 rerun.py       # rerun.txt, rerun.csv, about an hour
python3 two.py         # two.txt, two.csv, about an hour
```

Needs numpy, scipy and numba. It uses the programs and `fit.csv` of [lost-slow-coast](../lost-slow-coast/README.md) and the tables of [`adeon`](../adeon). Fixed seeds, no manual step. Source: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).

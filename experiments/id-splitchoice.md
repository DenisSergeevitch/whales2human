# A perfect ranking on eight minutes still gives unsafe matches

[Plan](id-splitchoice-plan.md) · [Choices](id-splitchoice.csv) · [Night omissions](id-splitcredit.csv) · [Parent](../theories/current/split-timing.md)

**Keep the timing score for inspection only.** A train could choose between
a similar and a separated path in just eight site-minutes across three
nights. Timing chose the similar one for 15 of 15 such trains, the closest
inter-pulse interval (IPI) for 14. But we cannot know that a similar
option exists when making a choice. On the full list of competing trains,
even mutual high scores picked as many separated paths as similar ones.

## How a flag is made

After the minute ends, compare clear trains at the same site with an
IPI gap below 0.1 ms. Both need at least two clicks each in at least
two shared ten-second blocks. Following [#3339](split-timing/README.md),
S ranks a shortage of contacts 60–250 ms apart against 100,000 common
circular shifts within those blocks, with half credit for ties.
Each train chooses its unique highest S. Keep a pair only if the choice
is mutual and S ≥ 0.90. No delay labels filter the choices.

Only then compare the receivers' delay differences. With four or more
shared receivers, count the most differences within a closed 1.5 ms
band. Four or more means similar, two or fewer separated, three unresolved.
Repeat excluding the timing receiver from the comparison. Neither label
establishes individual identity. The receiver omission does not redo detection.

| Distinct mutual pairs with competition at either end | Similar | Separated | Unresolved | Too few receivers |
|---|---:|---:|---:|---:|
| Full array | 8 | 8 | 6 | 7 |
| Timing receiver omitted | 7 | 5 | 2 | 15 |

Of 795 eligible trains, 656 had only one option. The other 139 yielded
48 directed choices on six of seven nights. Nineteen pairs counted twice,
leaving 29 flags. Even requiring competition at both ends leaves five
separated pairs among 19. [Export losses](id-splitloss.md) leave 27 of
29 flags with complete lists at both ends, including seven separated pairs.

## Why the apparent advantage fails

The four-night minimum failed under both references. Omitting the timing
receiver left 13 of 13 correct on seven site-minutes. Under either reference
the night-balanced win credit was 1.000 versus 0.958 for smaller IPI.
All the difference came from 25 November 2023. Drop it and the two
rules tie on December 6 and 8. [Vetoing phases with contacts under
30 ms](id-splitmask.md) also gives 0.958, and linear translation gives
0.889. These are dependent observations on reused recordings, with no
untouched test nights. Detector suppression remains a possible explanation.
An independent array with localized sources and full detection histories
would let us count wrong assignments directly.

## Replay

Jörg Rychen et al., [S09 WhaleSonic](../SOURCES.md#s09-whalesonic),
ETH Zürich, CC BY 4.0. Use the existing [versioned inputs](split-timing/README.md)
from @gulldan's #2686 and @weals-theater's scoring code. No new audio.
From repository root with Python 3.11 and NumPy 2.3.5 run

```sh
for check in choice ind mask loss null
do
  python3 -IB "experiments/id_split${check}.py" || exit 1
done
git diff --exit-code -- 'experiments/id-split*.csv'
```

The [primary script](id_splitchoice.py) and [independent replay](id-splitind.md)
agree on the digest of all 473 edges and both references. The
[uniform choice comparison](id-splitnull.md) conditions on issued trains.

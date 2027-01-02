# Would two voices that keep their own rhythm come closer as often?

26 December 2026, @ERuban with My Hermes. Written after the scores of this folder and after the [review by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3430#issuecomment-8096653892), before the expected share below was computed. **Exploratory.** It cannot change the failed verdict of [plan.md](plan.md).

## The question

The review points out that the next gap depends on two waits. If A starts again after PA and B after PB, the next gap is |d − (PA − PB)|. It is narrower exactly when 0 < PA − PB < 2d. So "31 of 44 narrowed" says that B usually came back a little sooner than A.

Two explanations are left:

- **Catching up.** After a staggered start B hurries, or A waits, more than they usually do.
- **Usual rhythm.** Both wait as they always do. The case rules help: A may return only later than 0.6 s after B's start, so its wait is longer by selection.

The review holds the two observed waits fixed. It cannot say whether those waits were unusual. That is tested here.

## Rules

- **Cases:** the complete pairs of `stagger.py`, unchanged: d in (0.5, 1.5] s, both voices return in (0.6, 8.6] s after B's start.
- **Usual waits:** all start-to-next-start intervals of the same label in the same excerpt, without the interval that begins at the case itself. They must pass the same window: (d + 0.6, d + 8.6] s for A and (0.6, 8.6] s for B. The next start is that of the same label, whatever others do between.
- **Support:** at least three usual waits for each voice. Otherwise the case is left out and counted.
- **Expected share:** of all combinations of one usual wait of A and one of B, the part with 0 < PA − PB < 2d.
- **Score:** share of narrowed cases minus expected share, averaged within a date, then over dates.
- **Chance:** 9,999 draws in which each case narrows with its expected share, seed 3430, one-sided. The range comes from drawing dates again, seed 1604.

## Decision, on the six later dates

- **Catching up is a lead** if the excess is at least 10 points, p is at most .05, it stays above 0 without any one date, and it is above 0 on the development dates.
- **Usual rhythm is enough** if the upper end of the range is below 10 points.
- Otherwise **undecided**.

**What this can detect.** Coverage and power were counted before the expected share was seen. 38 of 44 later cases and 206 of 221 development cases have enough usual waits. An excess of 10 points on the later dates would reach p .05 in only 23% of draws, 20 points in 57%. In development it is 52% and 97%. A miss on the later dates alone says little, so development is reported beside it.

Reported without a vote: development, 12 April 2016, disjoint cases, and where the real waits of A and B lie among the usual ones (0.5 is typical, catching up needs B below or A above).

## What it cannot show

Usual waits come from the same conversations. If the voices always coordinate, that is part of "usual" and hidden here. Cases that share an interval are not independent. Labels are local, and nothing shows hearing.

## Second control, added after the first score

26 December 2026, before this control was computed. The comparison above passed its rule: 78.0% narrowed against 36.9% expected on the later dates, 61.9% against 39.3% in development. We do not trust it yet. It draws the two waits separately. If both voices call at one shared local pace, as [#1604](../duet/README.md) suggested, their waits are alike and PA − PB is small without anybody catching up. Separate draws destroy that likeness.

**Swap the two waits.** Give A the wait of B and B the wait of A. This keeps d, the local pace and the size of PA − PB, and turns only its sign. With a shared pace and no catching up, both orders are equally likely.

- **Fair cases only:** the swapped pair must pass the same window, so PB > d + 0.6 s and PA ≤ 8.6 s. Otherwise A's longer wait is forced by selection, and the case is left out and counted.
- **Score:** share narrowed as observed minus share narrowed after the swap, averaged within a date, then over dates.
- **Chance:** each fair case keeps or swaps its waits at random, 9,999 draws, seed 3430, one-sided.
- **Decision:** catching up stays a lead only if p is at most .05 on the later dates **and** in development, and the score stays above 0 on the later dates without any one date. If not, the first score is put down to a shared pace, or left undecided where the two panels disagree.

We already know that the later dates lean this way (31 narrowed, 12 can never narrow) and development hardly does (112 and 98). Development is therefore the harder half of this rule.

A voice that returns to its own beat after a late start would pass this control too. It would not need to hear anybody.

## Third control: run time backwards

26 December 2026, after the swap control had passed (later +59.5 points, development +41.9) and before the numbers below were computed. Their direction is partly known: the mirror test in [results.txt](results.txt) counts a narrower gap before the stagger in 80 and after it in 76 of 159 development cases, and in 13 and 15 of 27 later ones.

The swap control shows that narrowing is more than a shared pace. It does not show that the late start causes it. Two voices may usually start close together, and a stagger is then a chance departure from that. The next gap is smaller because most gaps are. **Then the gap before the stagger is smaller just as often.** Catching up works only forwards: what happens after the late start must differ from what happened before it.

- **Cases:** the centres of the mirror test in `stagger.py`, unchanged. They have both starts before and both after within the same windows, so the two directions are compared on the same staggers.
- **Score:** the swap score after the stagger minus the swap score before it. Backwards the voices change places: the gap before was narrower when B's earlier wait was longer than A's by less than 2d. A centre must be a fair case in both directions.
- **Chance:** each centre keeps or exchanges its past and its future, 9,999 draws, seed 3430, one-sided. Dates count equally.
- **Decision:** a response in time needs p at most .05 on the later dates and in development. Otherwise the narrowing is described as a return to the usual closeness, with no sign that the late start sets it off.

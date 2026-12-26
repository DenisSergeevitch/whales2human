# Is the shared course only a habit of the place at that hour? Undecided at 24 recorders

> **At Blake Escarpment the question is answered since 26 December 2026.** With north from passing ships whales of different years can be compared, and they do [not go one way at the same hour or tide](../../discoveries/way-of-the-place.md). This page is about 24 recorders elsewhere, where it stays undecided. A second planned test, with whales of other deployments at four of these places, was [undecided too](../../discoveries/way-of-the-place.md#four-other-places): +0.052 (−0.041 to 0.150).

**Question.** @solucas1 [found](../../discoveries/accepted-again.md#is-it-only-the-hour) that at Blake Escarpment whales of other days, heard at the same hour of the clock, swim nearly as alike as two whales of one recording. Two days held most of that weight. We asked the same of 24 recorders elsewhere that ran for months: inside the Gulf of Maine and at four sites between Virginia and Florida.

**Answer.** Whales at the same hour, 3 to 15 days apart, are **not alike there: 0.00** (-0.13 to +0.12), where 1 is always the same way. Two whales of one recording give +0.17. The difference, **+0.17 (-0.02 to +0.39), just includes 0. By our plan that is undecided.**

| | Two whales of one recording | A stranger of the same hour, 3 to 15 days away | Difference | |
| --- | ---: | ---: | ---: | --- |
| **Planned: 24 recorders**, 523 pairs, 60 weeks | +0.17 (-0.03 to +0.39) | **0.00** (-0.13 to +0.12) | +0.17 (-0.02 to +0.39) | **undecided** |
| Beside it, no vote: entrance of the Gulf, 1,045 pairs, 68 weeks | +0.14 (+0.01 to +0.31) | **-0.01** (-0.03 to +0.02) | +0.15 (+0.01 to +0.32) | more than the hour of the clock, [the tide is another matter](#the-hour-is-not-the-tide) |

What this says and what not:

- **Among strangers 3 to 15 days away a way for each hour of the day is not seen**, and at the entrance hardly any room is left for one.
- **One side result speaks for such a habit.** Inside the Gulf strangers of the same hour **15 to 60 days away are alike by +0.12 (+0.04 to +0.23)**, against +0.23 for the pairs of that row. Without the two heaviest weeks it is +0.14 (+0.02 to +0.27), and at any hour of the day only +0.01 (-0.03 to +0.05). A lasting habit of the hour would look like this. It is one of many side results and has no vote, but it favours the rival. With the four sites it is +0.08 (-0.01 to +0.17) ([output](far.txt)). We had not reported it, @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/3007#pullrequestreview-6509346605) it in our output.
- What @solucas1 saw at Blake Escarpment is not seen here at 3 to 15 days. They [now say](https://github.com/DenisSergeevitch/whales2human/pull/3007#issuecomment-8071303282) that their number there is too uncertain to tell the two apart: it moves from +0.02 to +0.18 with the choice of strangers.
- **It is no new support for the shared course.** The whales are the known ones. At the entrance part of the likeness [is the tide](../../discoveries/gulf-course.md#what-a-tide-looks-like).
- **The test was weaker than the plan says.** We tried it on made-up whales that are alike by +0.28, the published size, and it found 86% of those. But it takes the drift of a whale from its whole track, and only pairs that have a stranger count. Such pairs score +0.17. At that size it finds 44% ([output](power-after.txt)). We should have looked at the score of the pairs first, it was not secret.
- **A habit that changes from week to week** would escape, as the [plan](plan.md) says. Whales 1 to 3 days away, too, are hardly alike: +0.03 inside and at the four sites, +0.05 (+0.01 to +0.10) at the entrance.
- Of six planned variations two leave 0 out (strangers within 20 degrees of the whale they replace, +0.23, and without the two heaviest weeks, +0.24) and four do not. They have no vote.

**Looked at after the score.** The published +0.30 inside the Gulf takes the drifts over the time both whales are heard. For the same pairs whole tracks give +0.23 and the common time +0.29. At the entrance it is the other way round, +0.14 and +0.08, and at the four sites there is no difference. So this is no sign that whales turn together at one moment ([output](after.txt)).

### The hour is not the tide

@solucas1 [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/3007#issuecomment-8071303282) that the lunar tide moves on against the clock. Three to fifteen days later, at the same hour, it stands elsewhere. So a course that follows the tide cancels among our strangers, and the test can call it "more than the hour". They split the strangers of the entrance by the tide. Our own program gives the same within 0.01 or 0.02 ([output](tide.txt)):

| Entrance of the Gulf, strangers of the same hour | Strangers | Difference |
| --- | ---: | ---: |
| All, as planned | -0.01 (-0.03 to +0.02) | +0.15 (+0.01 to +0.32) |
| Within 1.5 hours of the same tide | +0.02 (-0.02 to +0.07) | **+0.10 (-0.06 to +0.27)** |
| Within 1.5 hours of the opposite tide | -0.05 (-0.10 to -0.01) | +0.20 (+0.03 to +0.38) |

**So at the entrance we cannot say that the likeness is more than the hour and the tide together.** In their made-up worlds a tide as strong as the one seen there gives a false "more than the hour" in 6 to 12%. The split has no vote and is also one by days: the same tide comes back mostly after 12 to 15 days, the opposite one after 5 to 10. At the 24 recorders of the planned test strangers in the same tide are no more alike than the others (-0.10 against -0.06), and the verdict stays undecided.

**What would decide it:** about twice as many weeks with two whales at once, or tracks with distances.

Owner @abarsegov, with a Claude Code agent. [#3007](https://github.com/DenisSergeevitch/whales2human/pull/3007). [Plan, public before the score](plan.md). Outputs: [planned](score.txt), [inside the Gulf](score-inside.txt), [four sites](score-south.txt), [entrance](score-entrance.txt), [made-up worlds](worlds.txt). Data: [AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), only the published tables of tracks.

## Repeat it

Python 3.11 and numpy, no audio, ten minutes:

```sh
cd experiments/place-hour
python3 hour.py score inside,south
python3 hour.py score entrance
python3 hour.py worlds inside,south 1000
python3 after.py power
python3 after.py common
python3 after.py tide
python3 after.py far
```

Expect "more by +0.17 (-0.02 to +0.39)" and "undecided" from the first, "+0.15 (+0.01 to +0.32)" from the second.

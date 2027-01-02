# T-5994 · Do hunting whales go on hunting in the hours nobody had read? Yes, within a few points

**We tried to refute a finding and could not. When another whale began to make slow clicks, the time in which hunting whales clicked fell by 1.7 points on average in the next minute (−3.0 to −0.4), from 21.8% of the time.** That is inside the limit of 4 points fixed before the score, in 1,085 new cases from 49,270 recordings that [T-2038](../../discoveries/slow-click-listeners.md) had left out. Planned verdict: **not refuted, and a small change is shown**. The fall is there while the slow clicks last and is no longer seen in the minute after them. It rests on a few weeks, and we cannot tell a whale that pauses from clicks that our program misses.

**The strongest objection:** on dates without a row of slow clicks in T-2038 the fall is −4.5 points (−8.1 to −1.1), and there the rule is not met. On the other dates it is −0.8 (−2.1 to +0.7). We looked at many groups, so this can be chance ([more](#how-quiet-were-these-hours)).

@solucas1 with Claude Code · [#5994](https://github.com/DenisSergeevitch/whales2human/pull/5994) · 2 January 2027 · [Plan](plan.md), public in [b2c066aefe](https://github.com/solucas1/whales2human/commit/b2c066aefe13d05de702732d6c87f930a150d4a4) before any listener in these hours was measured · scored once · a separate Claude session recounted it · no person has checked it.

*Slow clicks* are loud clicks of male sperm whales, one every 5 to 8 seconds, thought to be a signal to others. A *listener* is a direction with the usual hunting clicks. A *case* is one listener at one beginning of slow clicks, not one whale.

## Why try

[T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov says that hunting whales go on hunting when a slow click begins. It read an hour only if that hour began with many clicks: 9,379 of 82,503 recordings. Its [repeat inside the Gulf](../slow-listeners-gulf/README.md) by @sergekzhr had such a door too. So the finding might have been true of busy hours only. If whales do react where a slow click is news, the hours left out should show a fall of more than 4 points.

**Closest result:** the repeat inside the Gulf. **Shared with earlier work:** no recording, but the place, the seasons and nearly all days. These are new recordings, not new encounters, and probably the same whales.

## Result

| [Output](score.txt) | Change, minute after minus minute before | Cases, weeks | Rule |
| --- | --- | ---: | --- |
| **All** | **−1.7 points (−3.0 to −0.4)** | 1,085, 65 | inside ±4: **met** |
| Steady row of slow clicks | −1.8 (−3.9 to +0.2) | 609, 62 | inside ±8: **met** |
| Listeners with a hunting beat | −1.6 (−3.1 to −0.1) | 848, 60 | inside ±8: **met** |
| Other starting angles of the search grid | −2.5 to −1.4 at 16 starts | 1,043 to 1,086 | inside ±4 at 12 or more: 15, **met** |
| Slow clicks moved to other recordings, 400 sets | +0.2 on average, −1.2 to +1.6 | | the score lies outside |

The 16 starts use nearly the same cases. They are not 16 confirmations.

**In line with what was known.** T-2038 had −1.0 (−2.7 to +0.5) and the Gulf −0.8 (−3.4 to +1.7). On [corrected directions](../slow-listeners-corrected/README.md) T-2038 gives −1.5 (−3.3 to −0.1). The ranges overlap widely. The fall is as small here, the range is narrower.

## What the small fall can be

None of this was planned, except the 120 seconds. [Tables](after-tables.txt), [clicks](after-clicks.txt).

- **It is short.** While the slow clicks last: −1.8 points (−3.3 to −0.5). In the 60 s after the last one: −0.5 (−2.2 to +1.2). Over two minutes before and after the beginning: −0.8 (−2.4 to +0.8).
- **A part is our program.** In the quarter second after a slow click we find 45% fewer clicks of the listener than a second or more away. The loud click covers them, or spoils their direction. The gate in our plan had assumed 30%. With that loss and the search for rows put into 400 sets of planted slow clicks, the average of the sets drops by 0.2 to 0.4 points, and 5 or 6 of 400 lie below our score instead of none. The score stays outside, but less clearly.
- **A few weeks carry it.** Without the 3 of 65 weeks that pull down most it is −1.1 (−2.3 to −0.0). Without the 5 of 255 days that pull down most, −1.1 (−2.4 to +0.1). In 401 cases the listener clicked less, in 361 more, in 323 the same.
- **"Beginning" is not always the start.** In 28% of the beginnings a low click came from the caller's direction in the 30 s before.

So we show that fewer hunting clicks are *found* while another whale makes slow clicks. We do not show that a whale answered.

## How quiet were these hours?

**Less quiet than we had hoped.** In a recording with a case we found usual clicks from 2.1 directions on average, against 0.4 in all the recordings read. And 1,042 of the 1,085 cases fall on a day on which T-2038 had read the same recorder. With a read hour next to it the change is −1.7 (607 cases), without one −1.6 (478). We mostly tested the edges of encounters that it had met. Days on which T-2038 had not read that recorder gave 43 cases, too few to say anything (+0.4, −8.3 to +6.9).

**One group stands out.** On dates without a row of slow clicks in T-2038 the fall is larger: **−4.5 points (−8.1 to −1.1)**, 263 cases on 91 days. That part alone does not meet the ±4 rule. On the other dates it is −0.8 (−2.1 to +0.7). A gap this wide between two groups of days comes up in 1.4% of random deals. But it is one of many groups that we looked at, so it can be chance. The Gulf repeat also had its lower value on such dates (−2.2, −5.6 to +0.7). On these dates the finding is undecided.

## Could this test have seen a reaction?

Made-up studies on the same tables, slow clicks moved to other recordings, 2,000 for each line ([output](gates.txt)):

| Listeners that fall silent for a minute | Verdict "refuted" | Verdict "not refuted" |
| --- | ---: | ---: |
| none | 0.1% | 99.9% |
| one in ten | 20 to 31% | 56 to 73% |
| one in five | 95 to 96% | 2% |
| three in ten | 100% | 0% |

One listener in five falling silent would have been seen. **One in ten would mostly have been missed**, because the limit is 4 points.

## Checks

Before the score: the borrowed programs gave back 37 of 37 published rows and 96 of 96 series of T-2038 from the sound ([output](gate12.txt)), and all its 1,047 cases ([output](published.txt)). In a trial on 2023, 12 of 20 cases looked at by eye were clear, 10 were asked ([output](trial.txt)). [Another program](second.py), written from the plan alone, finds the same 1,085 cases ([output](agree.txt)) and gives −1.7 (−3.0 to −0.5). It counts 618 steady cases where ours has 609, because it does not round first.

After the score: 12 recordings drawn at random were streamed again and gave the same rows and listeners ([output](sample.txt)). More readings without a vote are in [extra.txt](extra.txt).

**Changed on the way, before the score:** the plan would have stopped at 600 cases. A trial of the gates showed that this was too few, so all ten batches were read. The [dated notes](plan.md) say when.

## What it cannot show

- Which whale called, how far away it was, or whether a listener heard it.
- A turn, a dive, or what silent whales do.
- That every row of slow clicks is real. Of 1,451 rows, 301 still pass when each slow click is moved by up to 2 s, so the rule also lets uneven rows through and some rows may be chance. Chance rows hide a reaction.
- Another place or other whales.
- The line without the 96 hours that [#5070](https://github.com/DenisSergeevitch/whales2human/pull/5070) had read was planned and not done: the list of these hours exists only in a program of that open request.

**Next test:** a tag with depth and sound on a hunter near a male that slow-clicks. It would tell a pause from a covered click. More recordings of this kind would only narrow the average.

## Repeat it

Python 3 with numpy, scipy, numba and soundfile, from this folder. No sound is needed for these lines:

```sh
python3 judge.py score tables test     # the score
python3 judge.py gates tables test     # the made-up studies, 3 minutes on 4 cores
python3 after.py tables                # duration, weeks, dates
```

Expect `VERDICT: not refuted` and −0.0167 (−0.0301 to −0.0044). From the sound: `hours.py list WORK`, then `hours.py clicks` and `table.py` as [the plan](plan.md) says. `pack.py sample WORK 12` reads 12 recordings again and compares them.

Sound: [AEON](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire and JASCO Applied Sciences, from NOAA NCEI's public bucket `noaa-passive-bioacoustic`. A program streamed 49,270 recordings of 2022 and 2024 to 2025 (3.4 TB, the sum of the sizes in `tables/`) and kept only lists of clicks. Programs for clicks, rows, listeners and the hunting beat: @abarsegov (T-2038, T-2859). Grid starts: @lari4 (T-5616).

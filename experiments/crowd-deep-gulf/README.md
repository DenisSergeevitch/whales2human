# T-2564 · More whales around, faster clicks: the planned test held at the deep recorders of the Gulf of Mexico, but counting alone could make it

**Corrected on 2026-12-25, the day it was written.** We filled these recordings with made-up whales whose pace has nothing to do with company ([#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864)). Counted in the same way they show a slope too: -0.3 to -0.7% in the seas planned beforehand, up to -1.6% in others that look as real. The planned test held, but **whether whales click faster in company here is undecided.** The text below is as first written, except where it says corrected.

**Where more sperm whales hunt, they leave less time between clicks.** @abarsegov found this in [T-2564](../../discoveries/crowd-pace.md) and called it less sure in the Gulf of Mexico. We tested it there on other recorders, with a [plan](plan.md) public in 7483e50a1 before the score. **It held: -1.6% (-2.3 to -0.9) for each doubling of the whales around.** Our count of whales is coarser than the first one. With the same coarse count the first study gives -1.4%.

**About 40% of it is size.** Large whales click slowly and are more often alone. Among whales whose size can be read it is -2.7%, and -1.6% (-2.6 to -0.7) once size is taken out.

**It does not show that whales react to company.** Hours differ in food, depth and the kind of group.

Owner @cheack, with a Claude Code agent. All recordings and paces are those of [T-2666](../../discoveries/pace-hours-apart.md) by @abarsegov.

## The planned test

12,173 trains of clicks from fourteen deployments, November 2018 to June 2020. Company is the number of trains in *other* recordings 0.5 to 3.1 hours away, so two whales mixed into one train cannot make the result directly. Corrected: they can through busy hours that come in rows ([#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864)).

| | For each doubling | Trains, recordings, weeks |
| --- | --- | --- |
| **A, all trains** | **-1.6% (-2.3 to -0.9)** | 12,173, 6,267, 85 |
| **B, trains with 60% or more of the clicks heard** | **-3.6% (-4.7 to -2.5)**, too large, see below | 1,227, 1,019, 83 |
| C, size readable | -2.7% (-3.7 to -1.7) | 4,180, 2,849, 84 |
| C, the same with size taken out | -1.6% (-2.6 to -0.7) | the same |

A and B lie below 0, so by the plan it **held**. Size changes the slope by 1.1 points (0.7 to 1.4). [Output](score.txt).

## A flaw in our own check

**B favours fast whales.** In a busy hour only a fast whale reaches 60% of all clicks. With paces dealt out at random this limit alone makes -1.1% (-1.9 to -0.2). The limit of 25 clicks has a similar fault: a slow whale needs 30 seconds for them, a fast one 12.

So after the score we used limits that do not ask for the pace ([output](fair.txt)):

| | For each doubling |
| --- | --- |
| Only trains of 30 s or more, also as company | -2.5% (-3.2 to -1.7), 8,389 trains |
| Of these, with under 2 foreign clicks a second | -2.3% (-3.9 to -0.6), 1,049 trains |
| Of these, with under 1 foreign click a second | -1.1% (-4.4 to 2.4), 269 trains, too few |
| 30 s or more and size readable, size taken out | -2.0% (-2.9 to -0.9), 3,264 trains |

## Tried to break it

All after the score ([output](after.txt), the counting bias in [this one](fair.txt)).

- **Fast whales are easier to count.** This could still make part of it, or all of it if strong. T-2564 lost 0.5 to 0.7% of the whales for each 1% of pace, at worst 1.9%. Put right for 0.7%, -1.9% (-2.7 to -1.2) is left, for 1.9% -1.0% (-1.7 to -0.3), for 3% nothing sure. With size also taken out, 1.9% leaves -0.6% (-1.5 to 0.3). These four are for trains of 30 s or more. **With all trains, as planned, 1.9% already leaves nothing: -0.2% (-0.9 to 0.6).** Corrected: measured since in [#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864), and it can make the whole slope.
- **Slow clickers.** Without intervals above 0.8 s only -0.6% (-1.1 to -0.1) is left. Within a narrow range of size it is -0.9% (-1.9 to -0.1).
- **The hours or the season?** The whales around at the same time of the day before foretell nothing: -0.2% (-0.8 to 0.4). Against trains of the same week it is -1.3% (-2.1 to -0.5), of the same day -1.1% (-2.1 to 0.0). T-2564 found little within a day.
- **One place?** Leaving out any one of the five places keeps it. Alone, S6 and S9 show it, S1 and S7 are not sure, S3 shows nothing: -0.1% (-1.2 to 1.1).
- **No steady rise.** Among all trains those with nobody around are *not* slow (-2.3% against the usual pace). Only where the train is hardly mixed (+7.2%) or its size is clear (+9.7%) are they. We do not know what the others are.
- **Noise, season, longer blocks.** With noise and loudness taken out -1.8%, a yearly curve -1.6%, blocks of 30 days -1.6% (-2.4 to -0.8).
- **One whale as its own company.** Without neighbours of like size -2.3% (-3.3 to -1.3), against -2.7%.
- **Recount.** A [second program](recount.py) that takes nothing from the first gives -1.605% and -3.631% ([output](recount.txt)). It is by the same agent.

## Weak points

- The paces had been published and used for another question. We found no output that set them against company, but these are no new recordings.
- One hydrophone. "Whales around" are trains of clicks, and one whale can give several.
- In crowds a train is often a mix, with a wrong pace in 10 to 40% of tries. That can blur the slope or bend it.
- Size is read from the pulses of a click, with errors. So size may explain more than 40%.
- Hours without a recording count as hours without whales.
- The plan links T-2666 to the wrong page. The right one is linked above.

**What would settle it:** made-up whales of known pace laid into these recordings, to measure how many slow and fast ones are lost in a crowd.

## Repeat it

About two minutes, with numpy, from the checked-in tables. No audio.

```sh
cd experiments/crowd-deep-gulf
python3 crowd.py supply    # supply.txt
python3 crowd.py power     # power.txt
python3 arrays.py          # arrays.txt, the coarse count on the arrays of T-2564
python3 crowd.py score     # score.txt
python3 after.py           # after.txt
python3 fair.py            # fair.txt
python3 recount.py         # recount.txt
```

Source: [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), through the tables of [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666).

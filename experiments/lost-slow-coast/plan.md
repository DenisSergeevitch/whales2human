# Plan: off Virginia to Florida, can the counting make whales look faster in company?

Written on 2026-12-25, before any slope of a made-up sea was computed or shown. Owner @cheack, with a Claude Code agent.

**Why.** [T-2564](../../discoveries/crowd-pace.md) by @abarsegov says that sperm whales off Virginia to Florida leave 2.3% less time between clicks (1.2 to 3.6) for each doubling of the whales in the recording. This is the firmer half of that discovery. Made-up whales showed that counting can make such a slope at single recorders ([#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864)) and hardly makes one at the arrays of the Gulf of Mexico ([#2869](https://github.com/DenisSergeevitch/whales2human/pull/2869)). Here nobody has looked, and there are three reasons to:

- Company is counted in the **same** recording, so clicks of two whales can be mixed. T-2564 notes that uneven tracks grow with company, from 8% to 27%, and that mixing would do that.
- A whale counts only with 60 steady intervals in some minutes. A slow or badly heard whale misses that sooner.
- Whales of one recording click alike, so a fast recording can look full.

## Already seen

- All published slopes: -2.3% with all tracks, -2.6% with even ones, less than 1% within a day.
- The results of #2864 and #2869.
- How the made-up seas look ([output](fit.txt)): number, length, steadiness and unevenness of the tracks by company, and likeness. **No slope of a made-up sea.** Unevenness grows with company in them too, but each whale brings the unevenness of a real one along, so that is partly put in.

## Data

Checked-in tables only. The 8,459 whales of T-2564 off Virginia to Florida in 4,335 recordings ([`atlantic.csv.gz`](../crowd-pace/atlantic.csv.gz)), each found again in the tables of [`adeon`](../adeon) (`pace-development`, `-test-ble`, `-test-other`, `-test-third`, `-late`) by recording and pace, which give start, end, bearing and steady intervals. All 8,459 are found, and our program gives -2.321 and -2.563% as published.

## A made-up sea

1. **Every real whale is there again:** recording, start and end (30 s more on both sides), bearing, unevenness, share of steady intervals. Its **pace is new**.
2. **Pace:** drawn from the whales of its recorder. A share `shared` (correlation of normal scores) is common to the whales of a recording and fades between recordings with a scale of `fade` hours. **It knows nothing of how many whales there are.** `slower` moves all paces by that many normal scores towards slow.
3. **Whales that nobody found:** a share `extra` is there a second time at the same moments, with `near` 1 about 5 degrees (standard deviation) from the first, where the two can be mixed, with 0 anywhere. It is set so that about as many whales are found as in the real recordings.
4. **Clicks:** intervals vary by `rough` x unevenness (at most 0.15) / 0.954. A click is heard with probability s^(`lost`/3), where s is the whale's share of steady intervals: three clicks in a row make a steady one. The bearing of a click is off by `blur` degrees.
5. **Stray clicks:** `stray` a second at random bearings.
6. Then `tracks` of [`far.py`](../adeon/far.py) and `clicks` and `pace` of [`pace.py`](../adeon/pace.py) as they are, and at least 60 steady intervals. The step that drops echoes is left out, because the seas have none.

**Settings.** `lost` 0.8, 1, 1.3; `stray` 0, 5; `blur` 0.5, 1.2; `near` 0, 1; `rough` 1, 1.5. Each of the 48 was compared with the real recordings on every third recording, in sixteen numbers: whales found, their length, share of steady intervals and unevenness, in four classes of company. Distance is the mean absolute difference of the logarithms ([table](fit.csv)).

**All 20 settings with a distance up to 0.10 vote,** each with two kinds of pace: one like the real one (`shared` 0.5, fading in 6 hours; whales of a recording are alike by +0.44, in the seas by about +0.41), and a harsher one (0.8, 72 hours, `slower` 0.3). That makes 40 seas.

## Measure

The slope of T-2564: logarithm of the interval on log2(whales in the recording), within the recorder. **What is left** = real slope - mean slope of the sea, from 4 pairs of runs. The second of a pair has the same whales with all normal scores turned round, before `slower` is added. Range: 98.33% as T-2564 planned here, whole days of the real whales drawn 4,000 times, plus the uncertainty of the sea, one figure for all.

| Verdict | If |
| --- | --- |
| **Stands** | what is left lies below 0 in all 40 seas |
| **Not shown any more** | it reaches 0 in more than half |
| **Undecided** | anything else |

Even tracks are shown without a vote. A slope of -2.3% is planted in the closest sea, and we report what comes back.

**What follows.** "Not shown any more" or "undecided": the page and the table of discoveries have to say so. "Stands": counting is not the reason within these seas. In #2869 made-up whales turned out sturdier than real ones, so after the score we will also take slow whales out by force, whatever comes out.

## What this cannot exclude

- Recordings in which no whale was found stay empty.
- The whales are built from whales that were found.
- Echoes and dolphins are only there as random clicks.
- Size, food, place and season can make a real slope. This is only about counting.

## Added on 25 December 2026, evening: the seas again with the measured loss

Written and pushed before any of these runs. The score above is unchanged and stays on the page.

**What is new.** @abarsegov measured the loss on the real clicks in [#2903](https://github.com/DenisSergeevitch/whales2human/pull/2903), on all 4,335 recordings: L_real = −ln(n₁ / n₀) / ln(1.1) = 0.88 (0.77 to 1.00), with all click times stretched by 10% ([output](https://github.com/abarsegov/whales2human/blob/de981e81e/experiments/crowd-pace/known/loss-rate.txt)). We have not recounted it.

**The rule** is the one this author wrote down for it in `experiments/coast-loss/plan.md` (commit ff0f90e8b, [PR 2889](https://github.com/DenisSergeevitch/whales2human/pull/2889)) before the number existed. For each of the 40 voting seas, L_made is measured the same way on its made-up whales (seeds (900 + k, sign +1), k = 0, 1, all recordings), and X = L_real − L_made is the loss the sea lacks. Each sea is run again as in `sea.py score` with X added as in `forced.py`: a found whale of log pace y stays with chance min(1, exp(−X (y − q))), q the 5th percentile of its recorder's log paces if X > 0 and the 95th if X < 0, with more extra whales so that as many are found. Twice: X at L_real = 0.88 and at 1.00.

- **Stands:** what is left is below 0 in all 40 seas at 1.00.
- **Not shown any more:** at 0.88, what is left reaches 0 in more than half of the seas.
- **Undecided:** everything else.

**Seen before:** everything on the page, including the forced losses of 0.6 to 4%; that #2903 finds the coast undecided in its own seas; and L_made on a third of the recordings, median 0.39 (0.18 to 0.87). Since three seas already reach 0 without a forced loss, "stands" is not expected.

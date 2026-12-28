# Plan: do sperm whales click faster where more of them hunt, at the deep recorders of the Gulf of Mexico?

Written on 2026-12-25, before any pace of these recorders was set against the number of whales. Owner @cheack, with a Claude Code agent.

**Why.** [T-2564](../../discoveries/crowd-pace.md) by @abarsegov found 2.3% less time between clicks for each doubling of the whales around, in the Gulf of Mexico and with even tracks only. Its check on whales heard alone just missed (-5.9 to 0.2). The page names what would refute it: "a season in the Gulf of Mexico with 200 whales or more in which the interval does not fall with the number of whales". The deep recorders of [T-2666](../../discoveries/pace-of-the-hour.md), other places and mostly other days, are such a season. They also show the size of a whale in part of the trains, which the arrays could not.

**What it says about a listener.** Nothing directly. It is a difference between hours, and food, place and the kind of group would make it too. A claim that company changes a whale's clicks has to beat it.

## Data

The published table [`trains.csv.gz`](../deep-gulf/trains.csv.gz) of [T-2666](../deep-gulf/plan.md): one hydrophone, about two minutes at the start of each hour. No audio.

- **Used:** the fourteen deployments of November 2018 to June 2020 (`dep02`, `dep03`, `dep04`). The deployments of summer 2018 are not used.
- **Left out:** files of `dep04_s9` from 2 April 2020 on, which repeat S7 of 2018 ([#2700](https://github.com/DenisSergeevitch/whales2human/pull/2700)). As whales to be measured, though not as company, also trains on the place and day of [`known-days.csv`](../deep-gulf/known-days.csv), when the arrays of T-2564 heard whales near.
- **A train** has 25 clicks or more (as in the table). **Even:** `jitter` below 0.045. **Measured:** even and `pace` below 1.2 s. These limits are those of T-2666.

**Already seen.** T-2666 printed the middle interval by period and by size (large whales 0.64 s, small ones 0.50 s) and that whales hours apart are alike. It took the number of clicks out as a condition and printed no coefficient. We found no output that sets pace against company here. Its owner and we know the result of T-2564.

## Measure

- **Company** of a train: the number of even trains, of any pace, in *other* recordings of the same deployment that begin 0.5 to 3.1 hours before or after its own. Its own recording does not count, because there two whales can be mixed into one fast train. So company cannot make the pace by mixing. Hours without a recording count as hours without whales. We do not check for them.
- **Slope:** logarithm of the pace on log2(1 + company), after the mean of the deployment is taken off both, by weighted least squares. Trains of one recording share a weight of 1. Given in % for each doubling.
- **Range:** 95%, from 4,000 draws of whole calendar weeks (168 hours from 1 January 2018, 00:00 UTC), one draw for all places together.

**This measure is coarser than that of T-2564,** and a coarse count flattens a slope. So we tried it on the array whales of T-2564, whose answer is known ([program](arrays.py), [output](arrays.txt)): two minutes of each hour kept, even tracks. **There -2.3% becomes -1.4%** (-2.9 to -0.2). So -1.4% is what to look for.

## Predictions

| | Which trains | Expected if T-2564 is right |
| --- | --- | --- |
| **A** | All, 12,173 in 6,267 recordings and 85 weeks | -1.4% |
| **B** | Those that hold 60% or more of the clicks heard while they last, so hardly mixed: 1,227 in 1,019 recordings | the same |

`clicks` / the larger of `meanwhile` and `clicks` is the share of B.

| Verdict | If |
| --- | --- |
| **Held** | the ranges of A and B both lie below 0 |
| **Held for all, not for the clean ones** | only A lies below 0 |
| **The opposite** | A lies above 0 |
| **Not seen, and the claimed size excluded** | A holds 0 and its lower end is above -1.4% |
| **Not confirmed** | anything else |

**It fails** with any of the last three.

**C, size,** decides nothing above. Among the 4,180 trains with a clear spacing (`peak` above 5 and above 1.3 times `second`, `spacing` between 2.2 and 7 ms) the slope is given with and without the logarithm of the spacing and its square taken out, and the range of the difference from the same draws. If the difference lies above 0, size makes part of the slope.

**Power** ([output](power.txt)). The paces of each deployment were moved along by a random number of trains and a slope planted, 300 times. With -1.4% A lies below 0 in practically every case, and A and B both in 66%. Without any slope A lies below 0 in 4% and above in 3%, and the claimed size is excluded in 93%. The range holds the planted value in 92 to 96%, so it is slightly too narrow.

**Without a vote:** trains with 80% of the clicks, noise and loudness taken out, intervals below 0.8 s, a yearly curve taken out, each deployment, the middle interval by company.

## What this cannot exclude

- Fast whales give 25 clicks sooner and are counted more easily. Since whales of the same hours share a pace, fast hours then seem fuller. T-2564 lost 0.5 to 0.7% of the whales for each 1% of pace. This pushes towards "held".
- In a crowd a train is often a mix of whales. Then the pace is wrong by over 10% in 10 to 40% of tries (T-2666). B is there for that, but a mix can stay unseen.
- One whale heard in several hours counts as company of itself. In the arrays that made no difference.
- Which hours have many whales is not random.

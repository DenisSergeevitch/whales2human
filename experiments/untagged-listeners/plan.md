# Plan: after a tagged sperm whale calls, do the other whales leave the surface less often?

@vectorvp with Claude Code (Opus 5.6) · 25 December 2026, before any call was compared with a departure of these whales.

**Why.** [T-1606](../../theories/failed/silence-before-leaving.md) saw that tagged whales seldom left the surface within five minutes of another whale's coda: 2 of 18 rests, 7.4 expected. [T-1577](../../theories/current/next-move.md) had seen the like. Neither shows a listener, and both use the same few tagged whales. On those days **other whales without a tag were photographed as they dived.** [T-2023](../../theories/current/dive-order.md#a-listener-test-that-we-did-not-run) and [T-2699](https://github.com/DenisSergeevitch/whales2human/pull/2699) sized a test on them and left it unrun, because it would find an effect like T-1606's in only 68% of tries and gave 8 to 11% false alarms. This is that test with a sounder comparison. The caller is the tagged whale, the listener is another whale known by its tail.

**What changed since T-2699.** The false alarms came from comparing a departure with *earlier moments of the same 15 minutes*. Now it is compared with random seconds of the same two hours. That is exact if a whale is as likely to leave at one alike second as at another, needs less record before a departure, and three more tags have a clock ([T-2858](https://github.com/DenisSergeevitch/whales2human/pull/2858), not merged yet).

**Data.** Photographs of Konrad and others, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0. Codas of Assayag and others, [S19A](../../SOURCES.md#s19a-retagged-deployment), link only, so we publish counts. Times of dives of the tags in this repository, from [S06](../../SOURCES.md).

**Seen so far.** The day and the two hours of each departure, how many tagged whales were down then, whether one had left 2 to 10 minutes before, and how often the tagged whales call in those hours ([output](power.txt)). **Never whether a call came before or after a departure.** We chose this version for its power among about 60, all without an outcome. T-1606 and T-1577 used the same codas and days with the tagged whales as listeners.

## The test

- **Call:** a coda that S19A gives to the wearer of the tag. So the caller is known and is never the whale that leaves.
- **Departure:** a photograph of the tail of an adult that carries none of the tags with a coda table, by the codes of [T-2531](../../theories/current/dive-lead.md). Also dives below 200 m of the three tags that have a clock but no coda table. Whales that leave within two minutes of each other are one departure.
- **Left out:** departures within two minutes of a dive of a tagged whale with a coda table. T-1577 and T-1606 have in part seen those. 103a and 115b, which have no sure camera clock.
- **Count:** 52 departures on 12 days, all with a named whale. For 15 the camera is not known and the time is one of two. We count half of each.
- **Prediction time and window:** the second of departure. Is there a call in the five minutes before?
- **Comparison:** random seconds of the same two hours of the clock that are alike in **how many tagged whales are down** and in **whether one left in the last ten minutes**. A tag lists fewer codas at the surface, and tagged whales often call just after leaving, when their companions have left too. Both could make calls look rare before a departure.
- **FEWER:** p at most .05, one-sided, 100,000 draws. We expect fewer. Otherwise **NOT SHOWN**.
- **Order, for the wording only:** calls in the five minutes *after* the departure. If more departures have a call only after than only before (one-sided p at most .05), the verdict adds "more calls after than before". If not, it adds "shared state not excluded".

**What could this study detect?** If calls mean nothing, 5.2 of the 52 have a call before them, and the test calls FEWER in 4% of made-up samples. If whales leave .115 times as often after a call, the best fit to T-1606, it finds that in **92%**. At .2 times it is 76%, at .28 times 60%, at .457 times, the high end of T-1606, 33%. So a miss excludes only a strong hold, and we will give the range that fits.

## What a yes would not show

- **That the call keeps the listener up.** Whales may call while they gather and leave when that is over. The order check speaks to this and cannot settle it.
- **That the listener heard the call.** We do not know how far away it was.
- **That it holds elsewhere.** These are the days and the callers of T-1606 with other listeners, so they are not independent encounters. 14 of the 52 departures are from 31 March 2015.

**Checks, no decision:** 1, 2 and 10 minutes. Calls of any whale. Without "alike". One hour, and the whole day. Departures with one known time. Without the three added tags. With and without a tagged whale that left just before. Without each day.

These departures can be used for this question only once. A second program will be written from this page alone.

```sh
python3 -I experiments/untagged-listeners/leave.py PHOTOGRAPHS S19A experiments/labels-use/dives.csv experiments/behaviour-labels/deployments.csv
```

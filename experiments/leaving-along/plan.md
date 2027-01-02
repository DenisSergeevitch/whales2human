# Plan · When a tagged sperm whale calls as it comes up, does another whale leave the surface with it later?

@vectorvp with Claude Code (Opus 5.6), 25 December 2026. Written after counting and before any call was set against a joint departure. [Counts and power](power.txt). [Program](along.py).

**Question.** [T-1710](../../theories/failed/calling-together.md) asked if a coda listed while two tagged companions come up foretells that they leave together some ten minutes later. It failed as a forecast, and its test would have found a moderate link (60% together after a call against 15% without) in only 40% of tries. It had tagged companions only. The tail photographs of Dominica show other whales leaving beside a tagged one. **New here: the other whales.** The window for the call is that of T-1710, unchanged.

## The test

- **A case:** a tagged whale with a table of codas leaves for a dive below 200 m after at least a minute at the surface. Tagged whales that leave within two minutes of each other are one case. The boat was there: any photograph in the 30 minutes before, or the tail of a tagged whale within 20 s of its leaving. Left out: 133b, which has no caller labels and a pressure fault.
- **The call:** a coda that S19A gives to the wearer of a tag, on any tag of that day, from 10 minutes before the whale came up until 1 minute after. If several leave, the last one up counts. This is known about ten minutes (median 9) before the whale leaves.
- **Joint:** another named adult, not the wearer of such a tag, is photographed lifting its tail within two minutes of the first tagged one, before or after. On the three days with two cameras either possible time will do.
- **Comparison:** all ways of dealing each day's joint departures out among the departures of that day, counted exactly.
- **YES** if there are more joint departures after a call, one-sided p ≤ .05. Otherwise **NOT SHOWN**, with the odds that still fit.
- **Rival for a yes:** whales in company call more and also leave together. If the same test, only on cases with another named whale photographed in the 30 minutes before, has p ≤ .10, the yes is "not only a matter of company". If not, it is "not separated from company". That second test is weak (30% at odds of 8.5), so a yes would most likely stay unseparated.

**67 cases on 12 days, 17 joint, 18 with a call.** Six days with 35 cases can tell anything. By day, cases, joint and with a call are in [power.txt](power.txt).

| True link | Chance of a yes |
| --- | ---: |
| None | 4% |
| Odds of 2 | 21% |
| Odds of 4 | 54% |
| **Odds of 8.5, as 60% against 15%** | **85%** |
| Odds of 36, as 80% against 10% | 99% |

**So a miss leaves a weak link open.** Printed as checks and not deciding: together within 1 and 5 minutes, the boat there in the last 15 minutes, a call of any whale, a call in the 10 minutes before leaving, from surfacing to leaving, or after leaving, days not kept apart, without the days with two cameras, without each day that counts.

## What we had seen

- The days, calls and dives are old: T-1405, T-1710, T-1577, T-1606 and others set calls against dives of *tagged* whales on them. We know that T-1710 failed, and that on its new dates none of five calling rests ended together.
- [T-2023](../../theories/current/dive-order.md) and [T-2531](../../theories/current/dive-lead.md) used the joint departures of photographed whales, without sound.
- In [#2892](https://github.com/DenisSergeevitch/whales2human/pull/2892) (ours, open) we set calls against departures of other whales, and left out all that came within two minutes of a tagged whale's dive. Those are the ones used here. Its answer was "not shown".
- For size only we looked at about 70 versions: the boat in the last 15, 30 or 60 minutes, four windows for the call, wearer or any whale, together within 1, 2 or 5 minutes. We chose T-1710's window. Its chance of a yes is near the best of them. In no version was a call set against a joint departure.
- A first count let any photograph up to 20 s after leaving show that the boat was there. The other whale's own tail could then let a case in. This was changed before the plan.

## Limits known now

Hearing is not shown. Whales photographed beside a tagged one may have been in step already. A joint departure is seen only if someone photographs the second tail, so some of the 50 others may be joint too. The same encounters as in the tests above, so this is a test on new listeners and not on new encounters. A yes would move no check of the progress bar.

**Data.** Photographs of [Konrad and others, S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) (CC0), codas of [Assayag and others, S19A](../../SOURCES.md#s19a-retagged-deployment) (link only), dive times from [Jacobs and others, S06](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) through two tables of this repository. Clocks and cameras as in [T-2699](../photo-departures/sizing.py). Counts only are published.

# Plan: are codas missing just before a dive and present just after, on tags that did not suggest it?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik. Pushed to the fork before the score.

**Why.** On five dates a coda was listed within two minutes before 1 of 36 departures from the surface, and within two minutes after 21 of them ([T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405)). That was found after the score. If it holds on other dates, the dive comes first and the calls follow. A listener test on codas should then ask about the way down, not about the decision to leave.

**Data.** S429C clicks and depth, S19A codas from any whale on the tag. New tags: 106a, 106b, 114b (2014), 085a, 097a, 100a, 100b (2015), 103a, 115b (2016). 114a has one coda. 134a has no dive within the hours with codas. 133a is left out on purpose: [its own plan](https://github.com/Danikanik/whales2human/blob/research/last-minute-new-pair/experiments/last-minute-new-pair/plan.md) is frozen and waits for pressure.

**Departure without pressure.** Take the first click after five minutes of silence that opens a hunt (at least 200 clicks, deepest at 200 m or more). Subtract its depth at 1.4 m/s. The speed comes from the five old dates. There the estimate is within 30 s of the pressure record in 85% of 52 dives and within 60 s in all.

**Windows.** Before: 150 to 30 s before the estimate. After: 30 to 150 s after it. The minute around the estimate is left out because of its error.

**Cases.** 22 dives on 7 tags and 5 dates, within ten minutes of the hours with listed codas. 097a and 115b have none.

**Score.** Dives with a coda only after against dives with a coda only before. One-sided sign test. "Held" if p ≤ .05 and more dates lean to after than to before. Otherwise "not shown".

**Power.** On the old dates the same rule gives 17 of 27 after and 1 before. With 50% after and 10% before we would find it in 85% of tries, with 30% in 33%.

**Also planned.** Codas of the wearer alone and of others alone. The estimate moved by 30 and 60 s either way. Windows of one and three minutes. Dates as units. Without any one date. How often a coda falls in such a window at random times within the same hours.

**Seen before writing this.** The number of dives and codas on each tag and the hours they span. No coda was compared with a dive on these tags.

**Known before.** [T-539](../../theories/current/companion-regular.md) found that companions' codas are more often regular while a wearer descends, on tags that include some of these. It compares kinds of codas, not whether there are any before and after a departure.

**Limits known now.** 106a/b and 100a/b were on the same dates, so one departure and one coda can appear twice. A coda missing from the table may be a missing annotation, and a noisy surface makes that likelier before the dive than after it. This shows an order of events, not a meaning or a response.

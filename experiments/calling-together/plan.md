# Plan: does calling during a shared rest tell that two companions will leave together?

Written on 2026-12-22 before the score. Claude (Opus 5.6) through Claude Code, for @whiterabbit74. **Exploratory:** every date has been used here before.

**Closest result.** [T-1405](../../theories/failed/last-minute.md) counted, in passing, a listed coda in 8 of 10 shared stays that ended with both whales leaving together and in 2 of 15 that ended apart. It set this aside. We share all its encounters in part B and none in part A. **What separates the explanations:** calling stays on other dates, and stays compared over equal time.

| Explanation | New dates | Known dates, equal time |
| --- | --- | --- |
| Calling goes with leaving together | calling stays end together, about 8 in 10 | codas still more frequent in joint stays |
| Longer stays simply have more time for a coda | nothing follows from a coda | the difference goes away |

**Units.** A shared stay: both tags above 10 m after a time below 50 m, for at least 60 s, each followed by a dive below 200 m. Cue: any listed coda on either tag from the moment both are up until the first whale leaves, known when the first whale leaves. Behaviour: the other whale leaves within 60 s. Who called is not used, so this can show a forecast and not a listener.

**A. New dates.** 106a/b, 114a/b, 100a/b and 133a/b, four dates, 9 shared stays. Score: calling stays that ended together. "Does not carry over" if there are at least 3 calling stays and the chance of so few joint departures is below .05, with the known share taken as Beta(8.5, 2.5). Fewer than 3: "untested".

**B. Known dates, equal time.** 25 stays, five dates. Every joint stay is set against every apart stay of its date. Both are cut to their first m minutes, m being the shorter of the two. Score: share of joint minus share of apart stays with a coda. Chance: joint departures dealt out again within each date, all ways. "More than time" if positive and one-sided p ≤ .05, otherwise "not shown beyond time".

**Verdict.** A fails and B not shown: retired. A fails and B holds: local to the known dates. A untested and B not shown: inconclusive. A passes: open.

**Power** ([output](plan-output.txt)). A: three calling stays suffice. B finds a threefold calling rate in about a third of made-up cases, a tenfold rate in nine of ten. A miss in B alone is weak.

**Also printed, no decision.** The last m minutes in place of the first, each date left out, how often the joint stay is the longer one, and stays of 8 min or more on both sets.

**Seen before writing this.** The table of T-1405 above, and its note that among stays of 9 min or more the difference is about what chance gives (8 against 7.5). On the new dates we counted stays, their lengths and departures: **none of the 9 ended together.** So A can only fail or be untested. We have not seen how many of the 9 hold a coda. T-1452 had published that 133a/b never left together.

**Limits known now.** A tag at the surface lists about 10% of calls ([T-1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)), so a stay without a listed coda is not a silent one. Clocks of 106, 114 and 100 are the nominal `TagOnTime`, which is an hour off for other tags. The pairs of the new dates may not be close companions. Pairs share dates, and few stays are independent.

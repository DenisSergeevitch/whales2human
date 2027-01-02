# Plan: with clock times, does the next Pacific coda repeat the type? (idea 11, written 28 December 2026 before the score)

**Known before.** whales2human calls its Pacific table S02 "without times" in at least six places (day-style, session-trend, w01-previous-template, long-hello, odd-calls, coda-lead-matrix). It cites Bermant and others 2019 for method and used only the Dominica file of that paper (T-2635). `ETP.xlsx` is not named there. T-2984 found that neighbours in the *list* of S02 are alike in length (+.20, 147 of 162 days). So a yes to the main question is expected; new are the true order, the wait in seconds and the comparison with Dominica. Ours: KNOWLEDGE section 3, 83% against 39%, wearer's own calls on Dominica tags within 10 s, `guy_coda_type`, chance from all tags together, not from the same day.
**Seen before the plan.** The match of the tables, times, days, waits, counts of types, some 60 printed rows. No share of repeats in time order.

**Data.** `times.csv` (from `prep.py`) and S02. Main set: 1985 to 2000, without days on which any row has doubled gaps (their clock may be off too) and without 2013-14 (stamps 9 s apart, order inside a stamp unknown). Type = `coda_type` of S02 (3 to 10 clicks); calls without a type break the step. A second marking of one coda is dropped: same clicks (4 or more), within 2 s, every gap within 1 ms.
**Session.** Calls of one day without a pause over 300 s.
**Main score.** Each step from one time stamp to the next, wait 1 to 10 s. Calls of one second have no known order: all pairs between the two stamps count, together as one. Same type yes or no, minus the chance that two calls of that session, drawn without replacement, have the same type. That is the exact mean over all orders of the session's calls on the same time stamps. Mean per day, days with 20 steps or more, every day weighs the same.
**Pass.** Mean excess at least +.05, low end of the 95% range (10,000 draws of days) above 0, and above 0 without each single year.
**Second question, the fall with the wait.** All pairs of a session, not only neighbours: excess at 1-10 s minus excess at 61-300 s on the same days (20 pairs or more in each). Yes if the low end is above 0. The table by wait (1-2, 3-5, 6-10, 11-20, 21-60, 61-300 s) is description.
**Third, agreement with Dominica.** Same program on the Dominica tags, wearer only and all callers together. Only "all callers" is a fair partner, since Pacific callers are not named. Compared as (same - chance) / (1 - chance). They agree if the 95% range of the difference holds 0 and is narrower than .30; otherwise "differ" or "cannot say". The type lists differ, so this is rough.
**Description only.** Chance from the whole day; each clan; days where every call of ours has a time; 2013-14; days with doubled gaps.

## Five questions (output in `check.txt`, 200 made-up studies each on the real time stamps)
1. Perfect answer (95 in 100 copy the call before): passes 100%.
2. Nothing: dealt anew inside the session 0%, inside the day 0%.
3. Real: 10 in 100 calls copy, uneven between days (sd 15): passes 99.5%, mean excess +.08. 20 in 100: 100%. The second question: 0% with nothing, 100% with 10 in 100 (40 studies each).
4. On pairs more than 60 s apart, which the main score does not use: one constant number loses .177, the day's share .154, the session's share .149. The baseline is better than a constant.
5. Groups are recording days: 58 days, 7,401 steps, 7 years (13, 12, 1, 5, 7, 10, 10 days). The largest, 9 April 2000, holds 20% of the steps but 1 of 58 votes. Days count the same. After the score: without each day, year and clan.

**Strongest rival.** A yes does not need a whale that repeats itself or answers. A slow change of who is near the boat inside a session gives the same. The fall with the wait speaks to it only in part. A type judged by the same person in a row may also be judged alike (types in S02 come from a program on the gaps, which weakens this).
**Cannot show.** Who called; any answer between whales; order inside a second; anything of 1992-93.
**It fails if** the excess is under .05, or hangs on one year.

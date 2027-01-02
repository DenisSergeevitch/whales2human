# Plan: one place, two verdicts about a shared click pace

Owner @solucas1, with Claude Code. Written before the split was computed. **Exploratory: a recount of tables that were scored before.** No new recordings, no listener test.

**The disagreement.** [T-1978](../../discoveries/shared-pace.md) says that at Blake Escarpment a shared click pace was *not confirmed*: +0.24 (-0.17 to 0.60), season 2017-2018. [T-2150](../../discoveries/shared-reach.md) says that whales 3 km apart or more share a pace, *held*: +0.41 (+0.16 to +0.92), nearly all from Blake Escarpment, seasons 2017-2018 and 2019-2020 together. In 2019-2020 T-1978 had already found the likeness (development set). So the second test may rest on the season in which the answer was known.

**Question.** Does T-2150's row for pace, by its own frozen program, clear zero in 2017-2018 alone?

**Method.** `split.py` imports `read`, `pairs`, `distance`, `products` and `interval` from `experiments/moves-together` unchanged and reads `range-fix/test-whales.csv`. Pairs: one recording, heard at the same time, 15 degrees apart or more. Near: under 1.5 km. Far: 3 km or more. Weight of a day root n, 10,000 draws of station-days, 97.5% intervals as in T-2150. Season 2017-2018: dates to October 2018. Season 2019-2020: dates from November 2019. The program must first print T-2150's numbers for both seasons together (+0.35 and +0.41), else stop.

**Rows.** Each season, for near, far and all distances. All three stations as in T-2150, and Blake Escarpment alone.

**A check on the split.** The paces in the table are counted from the mean of both seasons of a station. If one season is slower as a whole, two whales of one season look alike for that reason alone. So every row is also given with each station and season counted from its own mean and spread. Only these recentred rows decide. The others are printed beside them.

**Reading**, for far whales at all three stations, recentred:

- 2017-2018 above zero and 2019-2020 above zero: the two pages do not disagree about the place, and T-1978 missed a likeness that this stricter table shows.
- 2017-2018 reaches zero, 2019-2020 above: T-2150 holds for the seasons together, and only the season already known carries it alone.
- Both reach zero: it holds only together.
- Fewer than 10 station-days with far pairs in a season: counts only, no reading.

**What the split can see.** From T-2150's interval (half width about 0.38 on 22 station-days) a season of 11 days has a half width of about 0.5. So a likeness of 0.4 in one season will often reach zero. "Reaches zero" therefore does not mean "none", and the difference between the seasons is printed with its interval.

**Also printed, no vote:** each row without its heaviest day, and with every day alike.

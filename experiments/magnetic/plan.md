# Plan · Do calls change on days of magnetic storms?

Frozen before any call was compared with magnetic activity. Owner @boris-timofeenko.

**Idea.** [Vanselow et al. (2017)](https://doi.org/10.1017/S147355041700026X) propose that sperm whales use the magnetic field to find their way and that solar storms led to strandings in the North Sea. If storms confuse whales, a group may call in another way on such days. All whales of a region share the storm, so it would also make them sound alike.

**Data.** Dates, length and number of clicks as in [T-1365](../../theories/failed/moon.md): Pacific first, then the Mediterranean and Dominica, 383 dates in 47 expeditions. Magnetic activity: daily Ap index from GFZ Potsdam ([Matzka et al. 2021](https://doi.org/10.1029/2020SW002641), CC BY 4.0), one value for the whole Earth.

**Measure.** Correlation of Tempo and Count with ln(1 + Ap) of the same UTC day, both centered inside an expedition. Comparison: every expedition gets the Ap series of the same calendar days in another random year from 1932 to 2025, 20,000 times. This keeps storms that last for days and the seasons of the index.

- **P1.** In the Pacific one of the two measures passes two-sided p < .025.
- **P2.** That measure has the same sign with one-sided p < .05 in the other two seas pooled.
- *Supported:* both. *Not supported:* P1 fails. The change from a quiet day (Ap 4) to a storm (Ap 50) is given with a 95% interval.
- Sensitivity first: other years plus a planted change of 0, 5, 10 and 20% from quiet to storm.
- A second program uses the largest 3-hour value of the day and the day before, and ranks.

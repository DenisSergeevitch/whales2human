# T-1090 plan: do groups of whales kilometres apart answer each other's codas?

@lemonleks with omp (Claude Opus 5.6) · frozen before any two codas from different callers closer than 20 s in time were counted

## The question

Sperm whales exchange codas within their social group. Their codas are thought to carry about 4 km, too little for talk between groups ([Jacobs et al. 2024](https://doi.org/10.1242/jeb.246442)). But NOAA towed hydrophones past three calling groups off Hawaii on 18 and 19 July 2017, and the bearings say that they were 11 km away or more, and kilometres from each other (gate below). If a microphone hears them, whales may too.

**Question 1. Does a group start codas at some fixed lag after another group's codas?** An answer must respect the travel time of sound. Nobody has tested this.

**Question 2, a control. Do such groups seem to "join" each other within a second?** On tags off Dominica, whales start 1.9 times as many codas within a second after another whale's coda began ([#548](https://github.com/DenisSergeevitch/whales2human/pull/548)). Between groups this far apart no reaction can be that fast. If the same statistic still finds joining here, it does not measure reactions.

## Data

- **Array.** NOAA/PIFSC, HICEAS 2017, cruise 1706 (*Oscar Elton Sette*), in the DCLDE 2022 set: 399 one-minute files, 18 July 22:05 to 19 July 04:44 UTC, without a gap. Public bucket, files checked by SHA-256 ([list](far-groups.sha256)). `array_codas.py` turns them into [far-groups-codas.csv](far-groups-codas.csv): 1,642 runs of clicks, each with its direction.
- **Ship.** One-minute speed, course and heading from the SAMOS archive, in [far-groups-ship.csv](far-groups-ship.csv).
- **Tags, for question 2.** [S19A](../SOURCES.md#s19a-retagged-deployment), 2014–2016, tag wearer against any other whale on the same tag.

## Definitions, all frozen

- **Coda.** A run of three or more clicks from one direction, gaps up to 0.45 s, nothing else from that direction around it, and at most 8 stray clicks from there in the 10 s before it. Above 8, codas stop repeating their rhythm. Directions within 0.4 ms of straight ahead or astern are left out: the ship is there.
- **A direction is a group, not a whale.** At these ranges a social group fits into a few degrees.
- **Groups A, C and D** hold steady true bearings over five ship headings and 80 minutes. The table at the end fixes which codas belong to which.

## Test 1: answers

1. Times are moved from the array to one fixed point, where the array was at minute 50. The ship sailed about 10 km, which alone changes arrivals by up to 4 s. The correction needs only the measured bearings, not the ranges.
2. For each ordered pair of groups, count the second group's starts by lag after every start of the first: 0.15–2 s, then 2 s bins up to 40 s. Legs 1–4 and legs 5a–5c are counted apart, because whales swim. That makes 240 counts.
3. Compare with 10,000 shifts. In each, every group's codas on a leg move together by 20–60 s, either way.
4. $p$ is the share of shifts whose largest standardised count reaches the largest one observed.

| Reading 1 | Condition |
| --- | --- |
| Answers found | p ≤ 0.05, and the bin reaches beyond the earliest lag that the distance allows (lower 2.5% limit) |
| Locked at a lag too short for an answer | p ≤ 0.05 otherwise |
| No answers found | p > 0.05 |

If 20% of all codas answered another group at a lag steady to a second, this test would notice in 99% of days. At 10% it would in 60%.

## Test 2: the control

$$J = \frac{\text{pairs per second of lag, 0.15–1 s apart}}{\text{pairs per second of lag, 3–10 s apart}}$$

It takes pairs of codas at least 15° apart in direction, as heard at the array. $J = 1$ means nothing special happens within a second. The interval leaves out two-minute blocks in turn. The same ratio is computed on the tags, leaving out dates.

| Reading 2 | Condition |
| --- | --- |
| Joining needs whales near enough to react | J's interval includes 1 or lies below it, and the tags' ratio is larger (interval of the quotient above 1) |
| Joining appears where no reaction is possible | J's interval above 1, and not shown to be smaller than on the tags |
| Partly shared timing | J's interval above 1, and smaller than on the tags |
| Undetermined | none of these |

**How much this can say.** If the groups share no bouts of calling, J = 1 only shows that the statistic does not invent joining between independent callers. The 3–10 s level over the 20–60 s level, reported for both data sets, tells how much bouts are shared.

## Gate, before scoring

1. **Distance.** Bearings of each group on every leg, heading errors of 3° or 5° shared by all groups of a leg, swimming at 0.7 or 1.2 m/s per axis. The lower 2.5% limit of every range must exceed 5 km.
2. **Independent signs of distance and species.** High frequencies lost to seawater, and the pulse interval of the clicks. Reported, no threshold.
3. **Detection.** Known codas were hidden in the recording, one at a time. The table keeps pairs in the near window 0.938 times as often as pairs in the local window (error 0.024). J is divided by this factor and the error is added.
4. **Precision.** Groups shifted against each other must give a ratio near 1, with at least 80% power for a true ratio of 1.9.

## Reported, never in a reading

The five largest counts of test 1. J at 1.5–4°, 4–8°, 8–15° and at least 30° between callers, and before and after minute 80. Pairs by lag from 0 to 40 s.

## What was known before this plan

- The recording was found, and the instrument built and tuned, before the ranges were known. An earlier draft treated each direction as one whale within reach of the others. It was dropped when the ranges came out, before any timing between callers was computed.
- Counts, rhythms, directions, levels and pulse intervals were seen, sorted by direction and printed to the minute. Plots showed directions against time at several seconds per pixel.
- Pairs of codas 20–60 s apart were counted for the gate. Closer pairs were not.
- The scorer was run once on scrambled codas and random tags to test the code.
- The author expects no answers and a control near 1.

## Limits, known in advance

- One day, three groups. Off Hawaii and off Dominica live different clans.
- Only answers at a lag steady within a second or two can be found. A group that answers after 2 s once and after 10 s the next time stays hidden.
- Group C may be so far that its answers to A and D would come later than 40 s.
- Direction measured at the array does not say which whale of a group called.

## Order of work

This plan, both scripts, the tables and the gate's output are pushed first. Then the scorer runs once. A separate agent on another model writes a recount from this plan without reading the scorer. All results are published, whatever they are.

## Exact rules

These are enough to recount everything from the two committed tables.

- **Times** are seconds (codas) and minutes (ship) after 19 July 2017, 00:00 UTC. A coda's time is its first click.
- **Codas kept:** `kind` is `coda` or `three`, `stray` ≤ 8, and `|delay_ms|` at least 0.4 below the largest `|delay_ms|` in the table.
- **Ship.** Each row averages one minute, so it is centred on the half minute, and velocities are interpolated linearly in between. The current is the constant vector that best explains the part of the ship's velocity over ground across its heading, in minutes 0–125, where the heading changes by at most 4° per minute (robust fit: 0.36 m/s west, 0.04 m/s north).
- **Array.** It follows the ship's path through the water. Hydrophones 3 and 4 are 350.31 m and 386.87 m behind the GPS antenna along that path. The array's place is midway between them, its heading points from 4 to 3.
- **Angle from straight ahead:** $\arccos(-\text{delay} \cdot 1.538 / 36.56)$, delay in ms. Sound travels 1.538 km/s.
- **True bearing:** array heading + angle on the starboard side, − angle on the port side.
- **Fixed point.** $t' = t + \frac{1}{1538} \int_{50}^{t} \mathbf{u} \cdot d\mathbf{s}$, with $\mathbf{s}$ the array's path through the water in m and $\mathbf{u}$ the unit vector along the group's bearing. The bearing is the median on each leg at the mean time of its codas, interpolated linearly in between and constant outside.
- **Test 1** standardises each count by the mean and spread over the shifts, spread at least 0.5. Lag bins include their lower edge.
- **Straight leg (test 2):** the array's headings 0.4 minutes before and after differ by less than 4.8°.
- **Pairs (test 2):** kept codas on straight legs, array headings less than 10° apart, at most 60 s apart. Lag windows include their lower edge and exclude the upper one.
- **Blocks:** the earlier coda's time divided by 120 s, rounded down.
- **Jackknife:** $SE^2 = \frac{n-1}{n} \sum (\log r_{(i)} - \overline{\log r})^2$ over ratios without block $i$. Intervals are ±1.96 SE on the log scale. Errors of two ratios add in squares.
- **Tags:** rows of S19A with `Focal` 0 or 1, by `Tag` and `Date`. Lags are absolute differences of `TsTo` between a wearer's and another whale's coda. `Date` is left out in turn.

| Leg | Minutes | Side | A | C | D |
| --- | --- | --- | --- | --- | --- |
| 1 | 37.6–44.2 | port | 239–256° | 207–210° | 264–270° |
| 2 | 46–51 | port | 235–247° | 204–208° | 259–264° |
| 3 | 52–56 | port | 238–248° | 201–203° | |
| 4 | 59–68 | starboard | 227–234° | 199–203° | 252–259° |
| 5a | 86–96 | port | 223–231° | 199–206° | 241–245° |
| 5b | 96–106 | port | 217–228° | 195–200° | |
| 5c | 106–117 | port | 206–211° | | 232–235° |

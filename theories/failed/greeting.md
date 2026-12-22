# T-1479 · Do whales greet and say goodbye with calls of their own?

**Not shown for the first calls, open for the last ones.** The first three calls of a day were neither more typical of the clan nor rarer than the calls between. The last three were of rarer types in both seas, and this passes our planned limits if calls without a catalogue type count as one more type. If those calls are left out, it misses the limit. In the Pacific **the last six calls of a day also repeat the same type more often.** That did not repeat in the Mediterranean.

2026-12-22 · exploratory · @boris-timofeenko · [#1479](https://github.com/DenisSergeevitch/whales2human/pull/1479) · [Plan](../../experiments/greeting/plan.md) frozen in [842e3a7](https://github.com/boris-timofeenko/whales2human/commit/842e3a78c63ddf5ee10425cd0e87da0c20b97b06) before any type was compared with its place · [Output](../../experiments/greeting/results/)

## Result

People and dolphins use signals of their own when they meet. We compared the ends of each day with its middle. **Typicality** is how common a call's type is in its clan on other days. **Repeats** is the share of calls that have the type of the call before. The comparison turns the order of each day to a random start, which keeps runs of one type together.

| Question | Pacific, 196 days, limit p < .0125 | Pacific, typed calls only, 194 days | Mediterranean, 65 days, all calls typed |
| --- | --- | --- | --- |
| G1. Typicality of the first 3 calls | −.08 (−.21 to +.06), p = .24 | −.06, p = .41 | −.01, p = .95 |
| G2. Typicality of the last 3 calls | **−.17 (−.30 to −.03), p = .011** | −.14 (−.27 to −.00), p = .045 | −.21, one-sided p = .034 |
| G3. Repeats among the first 6 | +1 point, p = .49 | +2 points, p = .21 | +4 points, p = .30 |
| G4. Repeats among the last 6 | **+6.6 points (+2.8 to +10.2), p = .0004** | +7.3 points, p = .0006 | +2.4 points (−4.4 to +9.2), one-sided p = .25 |

The plan asked for a pass in the Pacific and the same sign with one-sided p < .05 in the Mediterranean. G2 passes both by the letter. We call it **open**, because it hangs on 808 Pacific calls without a type, which the plan did not mention. A second program with ranks and the first and last five calls finds no difference in typicality (Pacific p from .23 to .59, Mediterranean .35 and .07). Untyped calls are not crowded at the end: they are 2.9% of the last three calls and 4.7% of the calls between.

## A correction made after scoring

The first version had 164 Pacific days and p = .036 for G2, and said "not shown". It had lost 3,077 calls on 33 days, because their numbers start with letters, such as `TON0001`, and the program read only plain numbers. Two readers found this ([review](https://github.com/DenisSergeevitch/whales2human/pull/1479)). Each of those days has one prefix and a running number, so the order the plan asked for exists. The plan is unchanged and the [first output](../../experiments/greeting/results/first/) is kept. The planted sets had an error as well: a planted type that is rare on other days gave no score. That is fixed.

## The repeats at the end, looked at afterwards

| Pacific | Extra repeats | p |
| --- | ---: | ---: |
| Six calls at the very end, days with 40 calls | +7.3 points | .0003 |
| The six before them | +1.8 | .39 |
| The six before those | −1.2 | .57 |
| Galápagos, 111 days | +9.6 | .0003 |
| Elsewhere, 86 days | +2.8 | .38 |
| The 33 days first left out | +0.6 | .90 |
| Before 1996, 96 days | +11.6 | .0003 |
| From 1996, 101 days | +2.0 | .46 |

The effect gathers at the end, as a real one would. The plain reasons are also at the end. When a group leaves, fewer whales may be left calling, and one whale repeats its own type. Recordists may stop during a run of one type. In older catalogues late calls may have been typed or numbered in another way. We cannot tell these apart without callers and sound.

## What this excludes

If a quarter of the first three calls were the clan's commonest type in place of an ordinary one, G1 would find it in every Pacific set and in 66% of Mediterranean ones. A replacement by one in ten is found in 50% of Pacific sets. Greetings made of *any* types drawn as usual cannot be seen by typicality at all.

**Next decisive test.** For G2, type the 808 untyped calls blind to their place in the day, then score again. For true greetings: encounters recorded from the arrival of a second group to its departure, with callers known. Then the first call is the first call made and not the first one taped.

## Limits

A day in a catalogue starts when a boat finds whales and ends when it leaves them. That is the main weakness: a true greeting may never have been recorded. A day can hold several meetings. Nine days that look sorted by number of clicks are left out. On days whose numbers run on into the next date the last call of a day may not be the end of a meeting, as one reader noted, and Dominica 2005 to 2010 cannot be used for that reason ([#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459)). Types are those of the catalogues.

# Diving call: does anybody answer? Ideas 3 to 7. Plan, 28 December 2026, before any score was opened
Data: open Dominica tables, 2014 to 2016 (Focal = 1 is the tag wearer), depth and sinking speed at each call (whales2human `retag_context.csv`), dive states (`coda-language/type-states/bouts.csv`). No new sound. All tags were used before, so everything here is **exploratory for science**, new only for these questions. Pitch, roll and heading are not used, so the drifting postures and the three wrong compass axes do not matter; pressure is not affected.
Left out: calls credited to two tags; calls after a tag came off; sw133b (no roles); a call of "another" whale that is a wearer call listed twice (same clicks, gaps within 10 ms, within 2 s): 25 of 2,353.
Diving call = made while sinking faster than .2 m/s (462 known; `dive-labels`). Fast = first five clicks in under .5 s.

## Done before?
- Who answers a diving call: listed as open in whales2human (T-3036) and here (O3, O39). No study found. Closest: `ideas/answer` (others start more often 2 to 4 s after any call), T-486 (rhythm and who answers), T-539 (others' calls are regular while the wearer sinks), `answer-or-together`.
- What the partner DOES after the call (idea 5, depth): T01 family, F05 0 of 9, T-1577, T-1606, T-2642, paired-descent: six windows usable. Calls of others in dives with and without 5R1: `company.py` of T-1947, withdrawn because missing marks are not silence.
- Tempo against depth inside a dive (idea 6): T-1963, no change shown. Not done: sinking speed; first gap.
- Idea 7: shares of types by state done in `type-states` (5R2, 6i, 8R, 9i, 10i, 4R2 "cannot tell"). Not done: calls per minute.
**Seen before writing this:** counts of calls with company within 10 s by state (both sides together; `count.py`), counts of dives, shares of types printed by T-1947. Not seen: before against after by state; form against speed; rates.

## Ideas 3 and 4 (`final.py`)
**First design, dropped at the power check:** 10 s after minus 10 s before, each whale alike. If EVERY diving call were answered it passed in 84% of made-up studies, one in two in 14 to 22% (`power_first_design.txt`). Reason: a diving whale calls every few seconds, so an answer to one call stands just before the next, and the difference cancels. `choose.py` tried 48 scores on made-up answers only, with others' calls turned round first.
**Score now, two gates.** Gate 1: others' call starts in the 4 s after a call, less chance; diving calls minus the same whale's other calls. Gate 2: 10 s after minus 10 s before, same comparison. Whale's weight = root of its usable calls; whales with 5 calls of both kinds: 12.
**Chance (idea 4, the partner's calls from another moment):** others' calls turned round in time inside each stretch of calling (gap over 60 s ends it), 4,000 times. Never into silence.
**Pass of a gate:** one-sided p .05 or less, above 0 without each whale, and above 0 with whales weighed alike.
**Verdict:** both gates: "answer". Only gate 1: "more calls after, not shown to be an answer" (a lively mood on both sides does this). No gate 1: "none seen".
**Swimming away:** made-up studies with others' calls lost more and more on the way down (1-exp(-t/150 s)). Fast against slow calls of the same descent would be the best control: five whales, 4 to 7% found, so it is printed without a verdict.
**Strongest rival:** groups that dive together all call more; turn-taking keeps its own rhythm.

## Idea 5: stopped at the count (`count2.py`, `power5.py`)
Descents of 60 s or more: 29 with a fast call, 7 with other calls only (whales with both: ATWOOD and FORK, 1 dive each), 163 without a marked call, where nobody can tell silence from missing marks. Partner tagged, clock known, at the surface when the caller leaves: 6 dives with the call (FORK 3, TBB 2, PINCHY 1) and 24 without. Even with every dive counted as independent, a partner that leaves three times as often (20% to 60%) is found in 46%, twice as often in 16%. **Not scored.**

## Idea 6 (`form.py`)
183 calls of 5R1, 19 dives with 4 or more, 9 whales, sinking. Length (log, first to fifth click) and first gap (share of the length) against speed; first gap against depth. Slopes inside a dive, whales weigh by the root of their spread (as T-1963). Chance: forms turned round inside each dive, 4,000 times; p from the largest of the three, two-sided, .05. Length against depth only as a check of the program (T-1963: +0.8%).
Size we care about: 20% in length per 1 m/s, or 5 points of the first gap: over a dive's usual range of .5 m/s that is 10% and 2.5 points against a scatter of 4.8% and 2.1 from call to call. Less no listener could read from one call.
Rival: time in the dive, which runs with depth.

## Idea 7 (`rates.py`)
Types 6i, 10i, 5R2, 4R2, 8R, 9i, 10R, and 5R1 as the yardstick; five states. Share of a whale's calls of the type made in a state minus the share of its tag time there (0 = same rate everywhere). Whales with 3 calls of the type, three whales or more, each once. Chance: the whale's whole row of calls turned round in its tag time, 4,000 times; p from the largest of all 40 cells, two-sided, .05; and at most one whale against. **5R1 with descent must pass or the method is void.**
A passing cell counts as *about the type* only if it also has the same sign beyond the whale's other calls; else it only says when whales are talking (or when people marked).

## The five questions, with numbers (made-up studies on the real calls, others turned round first)
| | 3+4, both gates | 3+4, gate 1 alone | 6 | 7 |
|---|---|---|---|---|
| 1 perfect passes | 99 to 100% | 100% | 100% | 92 to 100% (bottom: 0 to 98%, cannot be found there) |
| 2 nothing passes | 1% | 8 to 10%; a mood on both sides 100%, so it is never called an answer | 7% any of three | 7% any of 40 cells |
| 3 real passes | one extra answer to 4 calls 30 to 34%, to 2 calls 70 to 75%: **too low** | 1 in 4: 90 to 96%; 1 in 10: 43 to 49% | length 20% per m/s 97%, 10% 61%; first gap 5 points 79%; 2 points per 100 m 85% | 90% of runs in one state: 78 to 100%, surface 52 to 95%; half of the runs: 5 to 65%, **too low** |
| 4 baseline | chance is the turned timing, not zero; a constant (no difference) is what gate 1 has to beat | same | a constant form is the null | share of time in the state |
| 5 groups | 12 whales, largest weight .20 (ATWOOD, also the largest day); gone through one by one, days too | same | 9 whales, ATWOOD 22% of calls | 3 to 9 whales a type, each alike; largest share of calls .80 (5R2) |

So a miss of gate 1 speaks against one extra answer to every fourth diving call. A miss of gate 2 after a pass of gate 1 says nothing. Idea 7 finds only types that live almost wholly in one state.
Planted answers were extra calls 1 to 8 s after (middle 3 s), whales differing by half; others' ordinary answers 10% on all calls.

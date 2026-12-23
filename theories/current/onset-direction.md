# Which side of a wearer start carries more information?

T-737 · [#740](https://github.com/DenisSergeevitch/whales2human/pull/740)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Shared rhythm](shared-rhythm.md) · [Replay](../../experiments/README.md#earlier-and-later-onsets)

**An earlier onset beat a later one on the planned comparison. Changing
which moments we compared with the same 812 starts reversed the order,
even with the fitted models fixed.** The earlier onset improved on measured
history in both comparisons. Its advantage over the later onset
depended on which other moments entered the score.

[@Takexito in #737](https://github.com/DenisSergeevitch/whales2human/pull/737)
found that a tagged whale often starts a coda just after another voice
starts one. [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)
changed which voice was the target. Here we keep **the very same wearer
starts** and look on each side. A later sound cannot warn the wearer
about a start it has already made. It can mark shared activity, a
response in the other direction or more complete annotation near starts.

## What counts as a comparison?

Suppose the wearer starts again 3.83 seconds after its previous coda
ended. Compare it with other intervals on that tag that were still
being followed 3.83 seconds after a wearer coda ended. This set includes
the observed start itself. Each member has its own clock. There is no
assumption that a missing mark proves silence.

At the instant t on each clock, count an earlier start by another voice
if its age is at least 0.2 s and less than 1 s. Compare with any start
0.2 to under 1 s **later**. A model can use the earlier flag 200 ms before
t, given the labels. The later flag is only an offline check. Both can
be present. The gap removes very close starts without assuming a whale's
reaction time. The lag begins at arrival on the tag, so no extra
travel time should be added.

[Plan before fitting](https://github.com/weals-theater/whales2human/commit/622c99d111efeee222b4ec8e235aa4a28346e394)
· [Selection and score](../../experiments/onset-direction-plan.md).
All dates have previous uses. Under the
[original rules](https://github.com/Takexito/whales2human/blob/b7d2e927819c80f0bbc23f911a116b9ac8dce15e/experiments/wearer-join-plan.md)
we reproduced 457 flagged rows. Of 1,580 candidates, 157 lacked roles,
two lacked ends, 363 hit duplicate screens, six fell in blocked spans
and 50 had no follow-up. Of 1,002 retained intervals, 43 were censored.
The original one-second cue covered 262 of 959 starts against 135.90
expected at equal elapsed time. We recovered the 2.538 hazard ratio
and +0.06543 nats/start held-out gain. We did not rerun the rotations.

## First result

Three starts came less than a second after the previous end. Removing
them leaves 956 on 20 tags over 14 dates. Ten have no alternative
comparison and contribute zero. At t−1 freeze the wearer's previous
period, duration and recent end count, plus other voices' recent
starts, time since last start and end history. Each date is scored
using slopes fitted without that entire date. Compare the conditional
log probability assigned to the observed start within its set, in
nats per start. Positive gains improve on this same history alone.
An improvement does not specify the absolute probability of starting.

| Comparison | Starts | Earlier gain | Later gain | Earlier minus later |
| --- | ---: | ---: | ---: | ---: |
| Planned | 956 | +.03497 | −.00367 | **+.03863** |
| Ignore shared clicks (≤1 ms) for flags only | 956 | +.01658 | −.00197 | +.01855 |
| Same origin excerpt, t±1 s bracketed | 894 | +.03375 | −.00593 | +.03968 |
| Original history at t, all elapsed times | 959 | +.03834 | −.00442 | +.04276 |

The planned comparison passed all its criteria. The fitted earlier-onset
hazard ratio was 2.16. The difference exceeded .01 and was positive
on 11/12 dates with at least ten events. On 24 April 2014 the earlier
flag occurred at 0/23 starts and the later at 5/23. The difference
there was −.03397. Leaving out each date's scores gives a range of
+.02621 to +.04534. Removing 2 March 2015 entirely (376 events)
and refitting the other folds gives +.02264.

Only 39 of 16,384 sign patterns on whole-date sums reached the observed
difference. This describes sign symmetry of the fitted scores. Training
sets overlap, whales can recur, and the two flags have different
opportunities. It is not a test of whether one whale caused a response.

## Why challenge a passing result?

**The raw count favored later starts**, 190 to 182, with four in both.
The corresponding sums of the proportions in the comparison sets were
163.14 and 98.97. These expected counts reflect which moments qualify.

For example, a comparison moment might be 0.8 seconds before its own
wearer's next start. An onset 0.4 seconds after that moment also falls
0.4 seconds before that next start. The later flag can pick up the
very pattern we are testing. Every member already had to get through
a full second since a wearer end. Its following second has no such
restriction.

[Post hoc plan](https://github.com/weals-theater/whales2human/commit/e7b9467fa4a4d7781d1bf575d40784b116247336)
· [Details](../../experiments/onset-isolation-plan.md). Of the 190
later flags at events, just one contains an onset also 0.2 to under
1 s before a later wearer start. Summing the corresponding proportions
across sets gives 25.88. Allowing overlap on either side of another
wearer start gives one vs 70.31 for later flags and zero vs 27.23
for earlier ones. These overlaps can change a comparison. They do
not by themselves establish why the association occurs.

## A reversal on the same 812 starts

Require two seconds after the origin end. Keep moments bracketed by
the origin excerpt for two seconds each way with no neighboring wearer
start closer than two seconds, except the event under study. Check
censoring and require controls to remain under observation for two
more seconds. This removes 22 early events, 95 outside the bracket,
three at a censoring screen, four with a neighbor and 20 without a
remaining alternative. The brackets come from the first and last
known clicks. They cannot certify continuous recording.

We kept the resulting **812 starts on 13 dates** fixed, first restoring
all their original alternatives and then using the isolated ones.
The 165 earlier and 179 later flags on the events do not change.

| Alternatives | Set entries including cases | Expected earlier / later | Earlier gain | Later gain | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Restored | 90,173 | 87.02 / 144.91 | +.03690 | −.00624 | **+.04315** |
| Isolated | 31,297 | 112.26 / 104.53 | +.01211 | +.02438 | **−.01227** |

Keeping random alternatives to the same sizes gives expected counts
92.73 and 145.55 by averaging without replacement. Which alternatives
remain matters. The isolated comparison favored earlier on 5/12 large
dates. Removing 2 March and refitting gave −.03388. With both flags
the gain was +.04818, compared with +.03415 on the original 956.

[After seeing this reversal](https://github.com/weals-theater/whales2human/commit/27a66babdbcd68f48c26c16709feb2abb7051839)
we separated the effects of fitting and scoring. Each row below keeps
the same fitted coefficients across both columns. Entries are the
earlier-minus-later contrast on the 812.

| Training alternatives | Score against all | Score against isolated |
| --- | ---: | ---: |
| All | +.04315 | −.00322 |
| Isolated | +.06334 | −.01227 |

Changing the alternatives at **evaluation alone** reversed the sign
under either fit. For instance, on 7 April 2015 on sw097a the wearer starts at line
2851 after an elapsed 3.8289 s from the end at line 2849. Line 2850
starts 0.6493 s before 2851. With the first fit the earlier model leads
by .56726 among 12 intervals and trails by .04814 among three, even
though the target and both flags are unchanged. Lines count the CSV
header as 1.

**Countercheck.** Requiring the same origin excerpt and also removing
shared-click cues only from the flags leaves 673 starts. Restoring all controls gives
+.02465. Isolation gives +.01169, positive on 4/9 large dates and
−.00542 without 2 March. With all controls for training, switching to
isolated evaluation still gives +.00396. Thus the reversal itself
does not generalize across these screens.

## What remains open

This audit preserves the positive earlier-onset association in #737.
It challenges using the contrast with later onsets to infer a response.
Isolation deliberately selects on future gaps. It changes the question
and can introduce its own bias. Neither comparison is a causal estimate.

We used the Dominica Sperm Whale Project recordings as retagged by
Assayag, Gero, Paradise and Diamant
([S19A](../../SOURCES.md#s19a-retagged-deployment)), with dates from
Sharma and colleagues ([S01](../../SOURCES.md#s01-dominica-dialogues)).
A separate implementation rebuilt the selections and scores from the
two CSVs. It checked calculations on the same annotations. Other callers
are unidentified, and first-click labels may require later clicks.

On new continuously recorded pairs, localize the two callers independently
and mark detection times blind to wearer starts. Sample comparison
moments on a fixed clock before seeing the next wearer start. Test whether
the earlier onset improves the held-out log probability of a wearer
start over the next 200 ms beyond both animals' past activity and motion.
A gain at or below zero on new encounters would fail that forecast.

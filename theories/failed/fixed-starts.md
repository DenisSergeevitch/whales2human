# Does the gap after a coda depend on its particular ending?

[T-294 · #294](https://github.com/DenisSergeevitch/whales2human/pull/294)
· @weals-theater with OpenAI Codex · 2026-12-20 · exploratory

**The prediction failed.** Keep every recorded start fixed. In a
window one coda long after the last click, we counted 9.05 starts
by other roles per 100 codas, against 9.37 with feasible substitute
durations. Each recording date has the same weight. About 23% of
random assignments gave a count this low or lower.

[Plan](../../experiments/fixed-starts-plan.md) ·
[Later checks](../../experiments/fixed-starts-checks.md) ·
[Commands](../../experiments/README.md#fixed-starts)

## Why keep the starts?

Shifting a voice in time changes both the gap between starts and
where a start falls relative to the preceding ending.
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
reported 255 starts against 463.9 expected after rotating within
bouts. [#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
compared the two directions on tags.
[#138](https://github.com/DenisSergeevitch/whales2human/pull/138)
contrasted windows set by the last click or a typical duration.

Here we preserve the local role of every start, its exact time and
all intervals between starts. We ask how unusual the placement of
the **actual durations** is among feasible assignments. The much
smaller expectation of 277.15 below answers this narrower question.
The two raw counts agree. Our selection follows
[T-129](../current/role-free.md) before its copy screen, so we do
not assume the individual pairs match those of #104.

## How much can change?

Use Sharma et al., Project CETI and the Dominica Sperm Whale Project
([S01](../../SOURCES.md#s01-dominica-dialogues), revision 7228c8e).
Take one view per development date, 2,491 marked starts in 103
recordings. Cut at gaps over 30 s, giving 112 bouts and 233
bout-by-role groups. All original durations fit. No bout was dropped.
Five single clicks have zero duration. Keep them in the primary run.
No fitting, later dates, or new field observations.

For an anchor at t, sum positive intervals to duration d. Count
other-role starts in the same recording in [t+d, t+2d). A start can
count for more than one anchor. The descriptive overlap count uses
(t, t+d). We know d from the marked last click. This audit uses
future starts to constrain possible endings. It cannot be run as a
live forecast or establish that a whale heard a signal.

| Date | View | Anchors | Count can change | After | Expected after | Inside | Expected inside |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 107 | 13 | 8 | 8.257 | 19 | 20.254 |
| 2014-04-24 | 114b | 50 | 3 | 8 | 7.788 | 10 | 9.692 |
| 2014-04-29 | 119a | 95 | 1 | 3 | 2.600 | 6 | 6.600 |
| 2015-03-02 | 061b | 1,284 | 385 | 176 | 193.034 | 374 | 365.412 |
| 2015-03-19 | 078a | 185 | 53 | 27 | 27.516 | 56 | 54.075 |
| 2015-03-26 | 085a | 436 | 54 | 21 | 24.856 | 127 | 126.122 |
| 2015-03-31 | 090a | 334 | 22 | 12 | 13.099 | 73 | 70.795 |
| Total | | 2,491 | 531 | 255 | 277.150 | 665 | 652.951 |

Only 531 windows can change their after count. Some allow multiple
durations that all yield the same count. On April 29 just one
window can change. On March 2 there are 385. This limits what seven
nominal dates can tell us about a repeatable effect.

## The comparison

A duration must fit before the next same-role start and within
the bout's last observed click. Within each group, visit the
tightest time limits first. Choose uniformly from unused durations
that fit. If k durations fit the current limit and i slots have been
filled, exactly k−i eligible choices remain. All earlier choices
fit every later slot. The product of choice counts is therefore
the same along every path. This samples all legal permutations
uniformly, keeping equal lengths as distinct donors.

For the exact mean, each eligible donor contributes its probability
of still being available divided by k−i. Subtract this mass from
its availability for the next slot. Sum the count times this mass
over donors. For uncertainty, run 9,999 whole assignments, seed
20261220. The central 95% range under this null was 8.555–10.197
after starts per 100. Of the draws, 2,267 were at or below 9.049,
giving a corrected lower tail of .2268. The range describes the
randomization, with no claim of population coverage.

Five dates had deficits. Omitting one at a time left differences
from −0.440 to −0.148 per 100. The primary difference of −0.316
missed the required one fewer start per 100 and the tail exceeded
the predeclared .10 retirement threshold. For comparison the
inside counts were 22.065 vs 21.868 per 100 with equal date weights.

## Challenges

| Check | Anchors | After | Expected | Equal-date difference per 100 |
| --- | ---: | ---: | ---: | ---: |
| Room for twice the largest group duration | 2,360 | 252 | 273.985 | −0.335 |
| Remove both sides of starts within 100 ms | 2,306 | 235 | 256.409 | −0.333 |
| Exchange only within click count | 2,491 | 255 | 273.282 | −0.206 |
| Drop single clicks, post hoc | 2,486 | 252 | 271.900 | −0.288 |

**Weighting matters.** In a post hoc comparison using the very same
assignments, pooling all anchors gives a lower tail of .0105
(104 draws at or below 255). March 2 supplies 17.03 of the 22.15
missing starts relative to expectation, or 77%. Omit that date
and the pooled comparison becomes 79 vs 84.12, lower tail .1844.
The pooled question weights busy days more heavily. The prespecified
equal-date result stands.

**Two opposite changes.** CSV lines include the header. On line 1185
the duration is 516.8987 ms and the window contains zero starts.
Swapping lengths with line 929 of the same role makes it 849.9500 ms.
Lines 1186 and 1187 now fall inside at +1678.7 and +1693.9 ms.
Conversely, line 384 has length 1710.5834 ms and catches 385 and
386 at +1945.6 and +2127.1 ms. Exchange it with 330 (898.1999 ms)
and both are lost. Each swap also fits at the donor position.

**Precision and attribution.** The start on line 839 is just 20.5 µs
before the calculated end of 838. Line 505 is 35.3 µs after the end
of 504. Treat these as table arithmetic. The onset precision cannot
resolve physical ordering at that scale. Local numbers may depend
on timing, and a second track could be a copy or echo. Missing
annotations cannot establish silence. The endpoint comparison also
moves the length of the counting window. Duration may track activity
or repertoire inside a bout. Fixing all starts conditions away any
influence already expressed in their spacing.

## Verification and next test

A separate implementation counted full assignments with each possible
donor fixed. The observed after counts and expected values agreed
at every anchor. Exhaustive enumeration checked the marginal
probabilities in all 148 groups of size eight or smaller (290,922
legal assignments among 441,936 permutations). These checks reuse
the recordings. To test actual listeners, localize two sources
independently, document continuous coverage and freeze a common
window width for start-based and end-based forecasts on new dates.

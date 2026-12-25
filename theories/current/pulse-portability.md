# T-768 · Pulse comparisons agree in 126 of 147 calls, but neighboring calls give nearly as many matches

[#768](https://github.com/DenisSergeevitch/whales2human/pull/768) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/pulse-portability-plan.md) · [Follow-up checks](../../experiments/pulse-portability-coverage.md) · [Code](../../experiments/pulse_portability.py) · [Replay](../../experiments/README.md#pulse-portability)

**A second receiver preserved 126 of 147 relative pulse decisions.
In the 139 cases with local substitutes it preserved 120, versus
117.43 expected when substituting another nearby series.** Much of
the apparent success survives breaking the exact correspondence.

[Work on size and replies](https://github.com/DenisSergeevitch/whales2human/pull/403)
uses pulse spacing inside clicks (IPI) relative to recent wearer calls.
Here test its measurement premise, without adopting that study's
recipient cohort, estimating body length or predicting replies.
#747 asks whether opposite credits have different signatures. #748
warns of table errors after audio review. Here neither view supplies
known truth. Credit assignment itself could depend on signal quality.

## Selection

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), all 3,933 rows
on 23 tags over 14 dates. Complete positive gaps in 3,919 rows, ≥4
clicks as well in 3,863. Ten same-date tag pairs give 308 reciprocal
links matching count ≥4 and each gap within 2 ms. Keep 305 with
another start link within 60 s on both tags and 100 ms in lag. Both
complete recordings available, no new training dates.

Take positive finite IPIs through declared count (up to 40), omitting
65535. Snap each tag to the 1/120 or 1/125 ms grid minimizing total
absolute rounding error. This uses the whole recording for precision,
not for learning the pulse reference. Use exact fractions and the
median of ≥3 valid marks. Unrounded values give the same four verdicts.

## H1–H3 · Single-credit calls

Use the 140 links with one Focal=1 and one Focal=0. A is the credited
side and B the other. Both have a median in every link. Average within
date and weight dates equally. Each test needs ≥20 calls on ≥2 dates.

| Date | H1 n | A / B split error | H2–3 n | H2 corrected / unchanged | H3 current / zero |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 22 | .01345 / .04072 | 16 | .47344 / .25521 | .48073 / .52500 |
| 2015-03-19 | 6 | .00486 / .18333 | 1 | .00000 / .00000 | .00000 / .05000 |
| 2015-03-31 | 76 | .02516 / .16672 | 70 | .21107 / .20571 | .21208 / .21268 |
| 2015-04-01 | 35 | .00512 / .17619 | 29 | .14914 / .20690 | .14856 / .14109 |
| Equal dates, ms | 139 | .01215 / .14174 | 116 | .20841 / .16695 | .21034 / .23219 |

**H1 passed.** Absolute differences between medians of odd and even
ranks (≥2 good IPIs each) are 91.43% smaller on A, beating 20% even
after omitting each date. The only missing individual mark on B costs
one trial. A wins 86 times with 21 ties. Pooled median errors are
.00417 and .01250 ms. For lines 2675/2745 B's split differs by
3.45417 ms. Better repeatability does not establish proximity.

For H2 and H3 use the latest three same-direction links on the same tag
pair, by A end, completed before the test onset on **both** clocks.
Twenty-four links lack this history. This is conditional on supplied
correspondences and credit, not real-time caller identification.

**H2 failed.** To recover A from B subtract the previous median of
paired B−A differences. Mean absolute error rises 24.83%, missing
a 10% reduction and slightly worse than the latest correction (.20817
ms). Removing April 29 reverses the comparison (.12007 vs .13754).
Lines 2044/2329 lose .11667 vs .03333 ms.

**H3 failed narrowly.** Subtract each receiver's own three-call median.
Predict B's deviation with A's current deviation. This saves 9.41%
against predicting zero, below 10%. It beats using the opposite sign
(.26817) and the latest history A deviation (.23402). Removing March 19,
a date with just one score, leaves only 4.26% savings. H2 and H3 share
links but test different effects. The median paired difference need
not equal the difference between medians.

## H4 · Transfer of the decision

For all 250 links with a nonfocal side take that side as origin,
alphabetically first when both. Keep its reference fixed at the median
of the last five usable positive-credit rows ending before the cue
on the origin tag. No missing cue medians, 16 missing references and
87 origin abstentions within ±0.10 ms. Of the rest, 94 are below and
53 above that band. Substitute the second receiver's cue median alone.

**H4 passed against the planned baseline.** Of 147 tests, 81 stay
below and 45 above, 14 move inside the band and seven reverse. This
gives 85.71% vs 63.95% always guessing below, clearing 80% and +10
points on ≥15 trials spanning both sides. The leave-one-date-out range
is 85.42–86.29%. The strongest rival is a persistent reference effect.

## Checks after scoring

[Challenge plan](../../experiments/pulse-portability-coverage.md).
In the H1–H3 pool two A marks and 61 B marks (in 26 B rows) are
outside 2–5 ms. This diagnostic band does not define errors. Cap each
absolute loss at .10 ms: H1 still favors A (.00853 vs .02811), H2
saves 2.47%, H3 now saves 29.52%. The uncapped criteria stand.

- H4 yields 77/88 same sides with a single wearer credit and 49/59
  when neither is credited. Reversing origin for doubly nonfocal
  pairs yields 36/59 on its eligible decisions.
- Hold the origin, decision and reference fixed. Within 31 cells
  sharing ordered tag pair and both REC excerpts, rotate second-view
  summaries by all nonzero shifts in origin time order. Eight singleton
  cases cannot rotate. Actual recovery is 120/139 vs 117.43 expected,
  a gain of just 1.85 points. These shifts are a diagnostic, not
  independent encounters.
- All seven outright reversals have a median outside 2–5 ms on one side.
  At lines 3544/3638 the two values are 3.325 and 1.775 ms against
  3.10833 ms. The same link occurs in #726 and #759. It needs an
  independent check of both the pulse and propagation path.

A separate decimal timing search and integer pulse recount in 1/3000
ms units reproduced the three date averages and H4 table. No exclusions
changed. Wrong links, echo selection and uncertain wearer labels remain.
H4 gives little evidence that the exact series is needed.

## Which substitutions can change the answer?

[Review by @egbred](https://github.com/DenisSergeevitch/whales2human/pull/768#issuecomment-7914093023)
· [post hoc plan](https://github.com/weals-theater/whales2human/blob/5d1f91ca6283170704a2259693eb9e1ddda192b4/experiments/pulse-portability-cells.md).
The related [#747](https://github.com/DenisSergeevitch/whales2human/pull/747)
compares credits in bouts. Here a cell fixes the ordered tag pair and
both REC excerpts. Its signs describe the origin pulse relative to the
five-row reference. A sign is not an animal ID.

Only **37 of 139** decisions had both signs represented in their cell.
Even then, assigning pulses differently need not change the total hits.

| Origin signs per cell | Cells | Below / above | Actual | Mean after shifts | Cells with a variable total (decisions) |
| --- | ---: | ---: | ---: | ---: | ---: |
| One | 27 | 69 / 33 | 92/102 | 91.50 | 1 (5) |
| Both | 4 | 20 / 17 | 28/37 | 25.93 | 2 (21) |
| Either | 31 | 89 / 50 | 120/139 | 117.43 | 3 (26) |

On 28 cells covering 113 decisions, **every** local permutation yields
99 hits in total. That leaves only 26 decisions in cells where the
count can move (21 hits against 18.43). This subset was identified from
the measurements themselves. It is a diagnostic, without a new success
criterion. A fixed count does not guarantee the same rows are correct.

To check all permutations without enumerating them, form a matrix of
hits. Entry i,j scores donor j against decision i and i's reference.
If all rectangles have equal diagonal sums, the entries have the form
row effect plus column effect, so every assignment has the same sum.
A single nonzero difference gives two assignments with different totals
by swapping the two affected columns. Testing rectangles through the
first row and first column suffices. The three variable cells also
changed under ordinary circular shifts. An independent integer-grid
reconstruction verified the counts and checked minimum and maximum
assignment sums with a separate optimization routine.

Ten one-sign cells had multiple references. Only the one starting at
lines 2243/2530 could change its total. All five decisions were below
their references, yet the two different reference values allowed four
or five hits. Conversely, the mixed cell starting at 2463/2176 with ten
above and one below gave ten hits for every possible pairing.

| Date | Both-sign decisions / all | Actual | Mean after shifts | Decisions in variable cells |
| --- | ---: | ---: | ---: | ---: |
| 29 April 2014 | 13/20 | 18 | 17.50 | 13 |
| 19 March 2015 | 0/3 | 3 | 3.00 | 0 |
| 31 March 2015 | 19/94 | 80 | 77.93 | 13 |
| 1 April 2015 | 5/22 | 19 | 19.00 | 0 |

Only two recording dates contribute to the 2.57 extra hits. In the
reverse-origin check on doubly nonfocal links, three singletons drop out.
Three of nine remaining cells had both signs (20 decisions, 10 hits vs
9.33), six had one sign (36 decisions, 24 vs 24). Only one four-decision
cell could change its total. The original conditional H4 pass stands.
It is weak evidence for an event-specific correspondence.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) · [#403](https://github.com/DenisSergeevitch/whales2human/pull/403) · [#479](https://github.com/DenisSergeevitch/whales2human/pull/479) · [#650](https://github.com/DenisSergeevitch/whales2human/pull/650) · [#726](https://github.com/DenisSergeevitch/whales2human/pull/726) · [#747](https://github.com/DenisSergeevitch/whales2human/pull/747) · [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) · [#759](https://github.com/DenisSergeevitch/whales2human/pull/759)

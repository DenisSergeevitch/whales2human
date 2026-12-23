# Does one incoming mark predict a slower first interval?

@vezmenov with OpenAI Codex. Exploratory follow-up to
[@Takexito's overlap test](https://github.com/DenisSergeevitch/whales2human/pull/435).
In [my recount](https://github.com/DenisSergeevitch/whales2human/pull/435#issuecomment-7899008044)
the higher mean log gap relative to a previous same-length coda
was concentrated in 85 cases where only the first click of the
other series had arrived. That endpoint used the final click count.
I also examined opening gaps and have used all these recordings
before. This is a new prediction on spent dates. The two May 2018
dates are outside that recount. Nothing here confirms a discovery.

## Freeze before scoring

At a marked wearer B start on the same tag clock, predict the log
seconds to the next click of this coda, whatever its eventual length.
A is any nonwearer. If exactly one A click lies in the preceding
half second and it starts its series, add .03 to the prediction.
Use [−500, 0) ms relative to B, vetoing near ties within 2 ms.
Expect extra time for B’s second click. An alternative is that
B's existing pace and the density of the exchange already predict
it. Also, a lone mark can be an echo or a misassigned click.
A current series label uses future information. Test a version
dropping the start condition, and report how often the first
click is the only cue. Nothing assumes silence in unmarked time.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) within Tag
and REC and [S04](../SOURCES.md#s04-may-recordings) within
the 27 launch sheets. Use only sheets with complete binary
roles, excluding sw140b 27 and sw143a 8. On each S19A date take
the first alphabetical tag with B marks. Mark both wearers as
disputed if on two tags on a date with equal length and all
gaps within 2 ms or first three gaps within 1 ms. Exclude these
as targets and barriers in history. Read n−1 positive gaps of
40, check duration per #388 (clarified below). Require a previous wearer opening
within 30 s on the same record, with its second click already
marked. Reject ties, unresolved or disputed roles and overlapping
wearer histories. Freeze without targeting a particular length,
waiting for A2 or testing whether A continues after issue.
Report ambiguity from A marks within 2 ms of B2 separately.

## Comparisons

Predict with Last (previous B log gap), median of last up to three
and two ridge predictions. Own uses Last, median, previous B age,
number of B starts in 30 s and 5 s. Shared adds A start and click
counts in those windows, recent A click count in 0.5 s, age of
the last A click (30 s if absent) and most recent available A
opening log gap plus a missing flag. Use log1p for counts and
ages in seconds. Center and scale on training rows, intercept
unpenalized and penalty 0.1 times training size. Compare Shared
plus .03 when flagged with Shared, Own, Last, median and the
opposite update. No threshold fitting. Compare also a 3 s older
cue and removing cues closer than 100 ms to issue.

Use the [seven development dates](README.md#which-recordings-count)
leaving one date out. Freeze and predict remaining S19A dates and
then May with all seven as training. Use mean squared log error
across openings, show by date, remove each evaluation date and
rotate all flags within each record 999 times with seed 435.
Keep as a candidate only if it saves ≥.0001 over Shared in each
panel, beats all own baselines and decoys, wins on both May dates,
survives date omissions and has rotation upper tail ≤.05 in May.
Fewer than ten May flags or fewer than two dates with flags
leaves transfer inconclusive. A miss in development retires this
rule even if it helps later. No identity or hearing claim. Verify
from independent row parsing and predictions on the same cases.
Put the two source sets in D as in the repository inventory.
Run python -m experiments.lone_arrival "$D" and repeat with
--later for the remaining dates.

## Implementation decisions before outcomes

T-435 / [#439](https://github.com/DenisSergeevitch/whales2human/pull/439).
The roster shows sw114a has only one B. Keep that date in the
audit even if it supplies no cases. Separately show selection by
the conventional seven tags (114b instead) without changing the
primary. S04 excluded views are already removed in the inventory.
Use the paired-opening S19A pin to stay independent of #418.

Use nearest nanoseconds, 30 s inclusive, the same RECORD for all
inputs. Earlier histories consist of series starting in that
window only. A 2 ms tie excludes a **prior** mark, plus coincident
starts. No peek beyond issue for this check. Reject any incomplete
or disputed prior series, any previous B extending to issue or
any two B histories that overlap. Retrospective quality control
only. Mask all disputed B candidates including those on May
sheets from distinct devices. No reclassification of A marks.
For the missing A gap use log(.2). An A gap is available once
both clicks arrive. The 100 ms filter keeps the original cue
only when the mark is ≥100 ms old. Rotate within sorted records
using independent offsets including zero. The test statistic is
the saving against Shared. Omission checks remove test rows
without refitting. Report no-flag dates as ties in that contrast.

## Development decision before later data

768 predictions, 82 flags, 40 helped. Shared .13414149 became
.13444851. With 114b instead, .13068293 became .13098723 across
791. Retire the rule. Keep the two planned checks on separate
dates to learn whether 061 alone explains the failure. No change
to formula or eligibility. Also report an identity-free comparison
between one mark of any rank and the first-mark flag, and the total
number of cases in which the first-mark flag has A2 already marked
by B2. These are diagnostics, never filters for scoring.

## After both checks

Later 148, six of 17 helped, .05504386 to .05555937.
May 194, 16 of 18 helped, .06776249 to .06738382. Tail .170.
Median alone is much better on these 18 (.00084457). Post hoc
check for baseline bias by adding the same .03 to each of Last,
median and Own. Compute the best possible saving from any
nonnegative constant on flagged rows per panel using squared
loss. No new rule search.

Check those 18 flags against the seven original S04 mono FLACs,
already used in prior research. At A1, B1 and B2 require the
peak absolute first difference within 2 ms of each annotated
time to exceed every peak at ±20, ±40 and ±60 ms (same width).
Report separately A2 in the first interval, and how often the
two annotated IPI values differ by ≥.2 ms. Neither a sharp peak
nor separate IPI summaries identify two individuals. Do not
change any forecast or eligibility.

## Clarifications after [review](https://github.com/DenisSergeevitch/whales2human/pull/439#pullrequestreview-6434614961)

The original implementation skipped embedded zeros. Read ICI1
through ICI40 in order and take the first n−1 strictly positive
values. A shortfall or a difference from Duration of more than
100 ns blocks the row. The .03 size was set after seeing the
+.03487 exploratory subgroup mean in my #435 recount on these
same development dates. It was never independent of that exposure.

@siriusfreak proposed comparing with unflagged openings whose
prior Median exceeded 400 ms. I also preserve the actual mix
of long and short predicted gaps and then the clip within each
group. All are post hoc diagnoses of the original May result.

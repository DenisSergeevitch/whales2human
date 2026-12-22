# T02 · Does a split five predict a second whale's rhythm three to five seconds later?

**The association is strong in a historical duet table. Following
the earlier voice lost to the recipient's own last rhythm on more
recent recordings.** Across ten dates the two predictions disagreed
71 times. The recipient's last rhythm won 61 times. We retire the
halfway adjustment on these labels. Whether two identified whales
respond to one another remains open.

@vezmenov with OpenAI Codex · [#272](https://github.com/DenisSergeevitch/whales2human/pull/272)
· [plan and revisions](../../experiments/duet-history-plan.md)
· [replay](../../experiments/README.md#duet-history)
· [shared rhythm](../current/shared-rhythm.md) · exploratory

## What the older counts can tell us

Following [#162's source search](../../experiments/lead-runs/search.md),
I checked the thesis's localized pairs. Table 8.2 has only one time
per overlap. Chapter 5 of [Schulz 2007](../../SOURCES.md#s272s-duet-transitions)
gives something different. One whale A has already made a coda.
Three to five seconds later another whale B makes a coda overlapping
one from A. The tables count A's **earlier** type against B's **later**
type. They select on this later overlap and do not give B's history.

| Table and group | Type | B used it after A did | B used it after A didn't | Agreements including neither |
| --- | --- | ---: | ---: | ---: |
| 5.4 · Dominica 2005, Group of Seven | 1+1+3 | 37/38 | 4/31 | 64/69 |
| 5.6 · Galápagos 1999, Unit T | 2+1 | 28/34 | 2/91 | 117/125 |

These are two **different** types selected from published positive
results. Schulz rotated within bouts. His expected counts of joint
use were 32.3 and 17.3 respectively. This controls for much of the
shared behavior. Even among five-click pairs alone in Table 5.4,
the contrast is 37/37 vs 1/17. Group of Seven assignments used
pulse intervals in usual clicks and codas. Unit T used a pulse
interval difference to distinguish sources without naming them.
The table entries may share whales, bouts and calls. The individual
dates, number of contributing encounters, arrival order within the
later overlap and individual lags cannot be recovered from these
aggregates. Do not count them as independent observations or add
them to the historical S01 or S02 catalogues.

**How often would B have to repeat to explain away a gain?** Score
a fixed .75 probability of using the type after using it and .25
otherwise. Make this forecast separately from B's last type and
A's earlier type. Average the two probabilities. If they disagree
the forecast becomes .5. For each disagreement this saves 5/16
in squared probability error if A is right and costs 3/16 if B is right.

Let c be A's binary mistakes (5 or 8), e the unknown number of B
mistakes and k the shared mistakes among n entries. The saving over
B is (5e − 3c − 2k) / (16n). The tables alone allow any k from
max(0, c + e − n) to min(c, e). These are bounds from the reported
margins alone. No unseen sequence is being asserted.

- For 2005, six or more B mistakes guarantee some saving for the
  average. At most three rule out a positive saving. Four can
  produce either sign (−.00272 to +.00453). Five permit a tie.
- For Unit T the corresponding cutoffs are nine and four. With
  six B mistakes the range is −.003 to +.003.
- In both tables, B simply repeating without error is compatible
  with the published margins. Counts of uninterrupted transitions
  elsewhere in the thesis do not measure persistence on these pairs.

## Test at B's first click

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
on one tag per development date plus April 12, 2016, and
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) in May
2018. Earlier studies used these recordings. The date split and
exclusions follow [#117](azores-turn.md). No fitting or tuning.
Unlike [#252](https://github.com/DenisSergeevitch/whales2human/pull/252)
and [#257](https://github.com/DenisSergeevitch/whales2human/pull/257),
the target includes the arrangement of the gaps. Unlike the
historical tables, **no future overlap is required**.

At an annotated wearer start B, take the last nonfocal onset in
the 3–5 s band A and the previous wearer onset within 9 s. Both
must have ended at least half a second ago. Use the same binary bet
for a [W03 split five](../../discoveries/paired-starts.md#how-often-did-both-change),
a narrow proxy for 1+1+3 that can be scored on all ten dates. It
requires exactly five clicks with two long gaps and two short gaps.
No claim of a live role or endpoint detector. This predicts form
conditional on a start, regardless of intervening calls. It cannot
predict the decision to enter or infer silence, receipt or intent.

Shared uses the last three completed calls per side within 30 s
excluding A, one extra vote for last B and half a vote each way.
Add one vote from A. The two savings had to reach .005 each and
survive deletion and rotation controls in both sets. Three initial
and two later dates met the ten-case support floor. Average all
nonempty dates equally. Lower Brier scores are better.

| Sample | Cases | A only | Last B | Average | Shared | Shared + A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–15 | 294 | .16053 | .10168 | .11572 | .08244 | .08047 |
| 2016 and May 2018 | 72 | .09917 | .07250 | .08083 | .03349 | .03256 |

A constant .5 scores .25. The small Shared gains also lose to
giving last B another vote (.07611 and .02844, post hoc).
Adding a constant non-split vote gives .08218 and .02910.

| Date | Cases | A wins / disagreements | Last B | Average | Shared | Shared + A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 16 2014 | 9 | 0/0 | .06250 | .06250 | .00532 | .00401 |
| Apr 24 | 8 | 0/0 | .06250 | .06250 | .00987 | .00622 |
| Apr 29 | 3 | 0/0 | .06250 | .06250 | .01186 | .00727 |
| Mar 2 2015 | 180 | 4/41 | .10972 | .14132 | .11301 | .11996 |
| Mar 19 | 15 | 0/6 | .06250 | .13750 | .05987 | .08089 |
| Mar 26 | 74 | 2/7 | .08953 | .09375 | .07697 | .07332 |
| Mar 31 | 5 | 2/5 | .26250 | .25000 | .30017 | .27165 |
| Apr 12 2016 | 14 | 0/0 | .06250 | .06250 | .01025 | .00669 |
| May 20 2018 | 50 | 2/12 | .09250 | .11750 | .07824 | .08206 |
| May 23 | 8 | 0/0 | .06250 | .06250 | .01199 | .00892 |

Pooled split rates after split vs other A were 23/44 vs 45/250,
then 1/9 vs 3/63. All later disagreements come from May 20. Omitting
each date gives savings of −.01847 to −.00389, then −.01250 to zero
for averaging and −.00246 to +.00580, then −.00037 to +.00331 for adding
A to Shared. Omitting each contributing file instead (35 and 16)
gives −.02342 to −.00631 and −.01042 to −.00195 for averaging.
Against all nonzero within-file rotations on 288 and 71 forecasts,
the average saves .00103 and **loses** .00167. Some files have
identical cues throughout. Many targets share a history.

## Who is being predicted?

The [script](../../experiments/duet_history.py) screens 2,423 marks
in 99 initial blocks and 533 in 31 later blocks. Ten May sheets were
omitted for disputed or incomplete roles. Keep one view per date
for S19A. Block malformed rows, conflicting starts and both focal
credits with nearly identical gaps across tags. Of 848 and 275
wearer marks, respectively, 67 and 0 were blocked, 137 and 62 lacked
history, 330 and 137 lacked a cue, 20 and 3 crossed a blocked start
and 0 and 1 missed the half-second margin. Nonfocal can pool animals.

| Restriction or replacement | Initial n | Last B → average | Later n | Last B → average |
| --- | ---: | --- | ---: | --- |
| B overlaps another nonfocal series | 206 | .07191 → .11351 | 45 | .07292 → .08529 |
| No such marked overlap | 88 | .11137 → .12270 | 27 | .07176 → .07292 |
| Median pulse intervals differ by >0.10 ms | 157 | .09497 → .11699 | 44 | .07260 → .08081 |
| Cue and target both have five clicks | 184 | .11238 → .11935 | 22 | .07292 → .08464 |
| S19A named 1+1+3 | 294 | .10004 → .12747 | 14 | .06250 → .06250 |
| No contested marks, post hoc | 231 | .07249 → .10899 | 68 | .06944 → .08030 |

A later overlapping nonfocal series could come from a third whale.
The overlap, count and pulse checks select retrospectively. Last B
already ended before A began on just 31 initial and 20 later trials.
On 24 and 18 of these the two labels agreed and B repeated them all.
A won 2/7 and 1/2 remaining disagreements. Much of the stronger B
prediction may reflect its more recent position in the exchange.

The strict W03 proxy captures just 68/237 named initial targets
and 44/189 named cues. Using the named rhythm instead gives B rates
168/189 after a matching A vs 69/105 otherwise. Yet on disagreements
B wins 71 to 13. Shared also loses (.09854 → .10394). No named
positive on April 12 and no equivalent label in the May sheets.

## A helpful forecast with a doubtful ending

Eleven of the twelve later disagreements are in `sw140b_Coda_25`.
Rows 19 → 20 give a counterexample. A's four gaps are about 255,
249, 141 and 130 ms. B had six clicks in row 18 and again in 20.
Averaging raises the error from .0625 to .25.

Rows 50 → 52 go the other way. Row 51 is a split five, 50 and 52
are sixes. Averaging reduces the error from .5625 to .25. Of all
12 disagreements only this one passes [#108's waveform check](../../experiments/early_entry.py)
on the first two clicks of A and B (.7594 within, .4656 across).
All eleven others exceed the .55 cross-series limit. **Even this
pass has a source problem.** The first gap in 52 is 955 ms. Focal
row 54 starts inside it. The two focal rows have marks only 0.55
and 0.64 ms apart near the end. They cannot safely be treated as
two independent wearer calls. Removing any triple with coincident
marks within 2 ms or intersecting focal series leaves one A win
against ten B wins on later disagreements. No reassignment.

An independent calculation checked column totals, exhaustively
enumerated the historical bounds, rebuilt the modern join from
decimal times, used the numeric role on S19A and recomputed both
scores and all 12 waveform comparisons. Initially it used all 40
pulse fields. Row 3613 has five reported clicks and 20 positive
pulse values. Using only the reported count agrees on all 366
trials. Rejecting surplus fields too leaves 156 initial pulse
comparisons with the same loss. No new biological replication.

A decisive test needs continuous time-stamped duet histories with
unambiguous source labels and both callers' preceding types. Seek
exchanges in which the recipient's last type and the earlier cue
disagree **before** the recipient begins another call.

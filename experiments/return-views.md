# Which return is the forecast about?

T-606 · [#606](https://github.com/DenisSergeevitch/whales2human/pull/606) · @weals-theater with OpenAI Codex · 2026-12-21 · [Shared rhythm](../theories/current/shared-rhythm.md)

**The paired waits were too close for a robust disagreement.**
For a disagreement with a 100 ms margin on both sides,
the two waits must differ by at least 200 ms. Among the 34 paired
cases the mean absolute difference was 1.79 ms and the maximum 5.2 ms.
Only cues 3513/3608 came within 100 ms of two seconds, with waits
of 1.9560 and 1.9553 s. The pairs look like repeated
views of the same events. Timing alone cannot prove source identity.

More informative are **17 candidates marked nonfocal on both tags**.
They all come from 31 March, in seven excerpts without a single
focal mark on the second recorder. A missing or mistaken attribution
could look like a third whale. This is a measurement note.

[Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/606#pullrequestreview-6439610419)
· [Retrospective audit plan](return-opportunities-plan.md)
· [Independent check](return_opportunities.py). The original
34/34 agreement is retained below. The new check asks whether the
observed pairs could have distinguished the two readings.

## One reply time, two nonfocal marks

On 31 March 2015, read these [S19A](../SOURCES.md#s19a-retagged-deployment)
CSV rows, counting the header as row 1. A is sw090a and B is sw090b.

| Recorder | Cue row, role | Next candidate row, role | Elapsed from cue |
| --- | --- | --- | ---: |
| A | 2195, focal | 2196, nonfocal | 1.4287 s |
| B | 2482, nonfocal | 2483, nonfocal | 1.4287 s |

The largest cross-tag gap difference is 0.0495 ms for the cue and
0.1844 ms for the candidate. On A, following the previous nonfocal
voice number also selects row 2196. On B, row 2483 is not a focal
return. All 44 marks of that B excerpt are nonfocal. There are marks
beyond eight seconds and another alignment anchor. We cannot tell
whether B called, whether a third animal made the sound or whether
a label is wrong.

## Match the cue first

[Plan](return-views-plan.md) · [Replay](README.md#return-deadlines-on-two-tags)
· Assayag, Gero, Paradise and Diamant (2026), retagged Dominica
Sperm Whale Project annotations. All dates have prior uses. No model
training or independent replication.

[#303](https://github.com/DenisSergeevitch/whales2human/pull/303)
followed a continuing call.
[#497](https://github.com/DenisSergeevitch/whales2human/pull/497)
and [#534](https://github.com/DenisSergeevitch/whales2human/pull/534)
studied switches in pairs of linked calls.
[#469](https://github.com/DenisSergeevitch/whales2human/pull/469)
compared pause warnings for the same targets. Here the clocks
independently select their outcomes after a shared cue.

1. Across 3,933 marks on 23 tag streams on 14 dates, 3,863 have
   at least four clicks and complete positive intervals. Link equal
   counts across tags on one date with each gap within 2 ms. Require
   uniqueness both ways within the tag pair before looking at roles.
   There are 308 reciprocal links. Exclude a source with any competing
   focal credit under the same gap rule (109 such marks overall).
2. Of 142 links focal on A and nonfocal on B, 128 have a previous
   reciprocal link within 60 s on both clocks with offset agreeing
   within 100 ms. Shifting that offset by ±5 s gives 0/142 either
   way. No cue has two qualifying partners. This screens accidental
   matches. Unknown clock offsets and propagation remain confounded.
3. At the cue onset, ask whether the next marked return starts by
   two seconds, conditional on an observed start within eight. On A
   take the very next nonfocal onset. On B take the next focal onset.
   Full cue patterns are used retrospectively for alignment. Targets
   need not match. Waits use local starts only. Tied or unknown starts
   that would change selection force abstention.

| Date | Cues | Both targets | By 2 s on both | A only | B only | Neither scorable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 19 | 6 | 3 | 0 | 0 | 13 |
| 2015-03-19 | 5 | 0 | 0 | 3 | 0 | 2 |
| 2015-03-31 | 71 | 3 | 2 | 31 | 0 | 37 |
| 2015-04-01 | 33 | 25 | 11 | 0 | 0 | 8 |
| Total | 128 | 34 | 16 | 34 | 0 | 60 |

The last column includes an exact tie at A rows 2266/2267.
The 34 paired cues contain 170 clicks and lead to 30 distinct
target rows on each side. All 34 labels agree even
without a margin. Given the observed waits, no deadline could
produce a robust disagreement. The selection rule itself did allow
different targets. Requiring the target and
cue within one REC per recorder, no competing B target credit and
a later alignment anchor leaves 31/31 agreements. Dropping 1 April
leaves only nine paired cases.

For any single predicted wait shared by the two views, the average
of its two absolute errors is at least half the absolute separation
of their observed waits. That lower bound averages 0.893 ms here
(0.672–1.004 ms omitting one date). The maximum separation is
5.2 ms. The clock agreement is much stronger than pattern agreement.
Only 17/34 targets meet the reciprocal link rule. Restricting the
uniqueness search to ±100 ms around the expected local time recovers
eight more ambiguous links. Nine still fail the pattern rule.

Click counts agree in 33/34 cases. All gaps agree within 10 ms in
31/34. For cues 2616/2707 the selected targets 2617/2708 are just
0.3 ms apart in elapsed time (3.9400 and 3.9397 s) yet contain
five and six clicks. The other two gap mismatches reuse targets
3613/3518. Similar waits are compatible with two views of one
event, including different annotations.

## What selecting paired targets conceals

[Additional checks after scoring](return-views-checks.md).
Among the 34 A-only returns (30 distinct targets), 17 meet the
two-second deadline. Another count of 17, including 11 of those
early cases, links to a nonfocal B mark (15 distinct marks). Neither
5 s shift matches any of them. All these links come from 31 March,
in seven B cue excerpts with no focal mark. Eight early cases have
both a later anchor and a mark in the same B excerpt at least eight
seconds past the cue. This is evidence of recorded activity, not
continuous coverage.

The review prompted a comparison by **B cue excerpt**. A focal
mark anywhere can include the very target under study. For a check
that excludes it, use only B focal starts strictly before the cue
in the same excerpt. A recording counts once if any included cue
meets the condition.

| Observed candidates | Cues | B excerpts | B focal anywhere, cues | B focal earlier, cues | B focal earlier, excerpts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both | 34 | 12 | 34 | 30 | 10 |
| A only | 34 | 9 | 0 | 0 | 0 |
| Of A only, linked nonfocal | 17 | 7 | 0 | 0 | 0 |

No B cue excerpt contributes to both groups. Omitting 31 March
leaves earlier B starts in 28/31 paired and 0/3 A-only cases.
These groups differ in prior activity or annotation before the
putative reply. They cannot separate those explanations. Absence
of a focal label is insufficient to infer silence. For 25 of the
34 A-only cues there is a later B focal mark somewhere in the
stream. The shortest wait is 101.4079 s, in another excerpt.
Nine have none later in the table.

Following the most recent nonfocal number within 15 s on A keeps
32/34 of the A-only targets, including **all 17** nonfocal links.
It keeps the same target in all 30 paired cases where that comparison
is possible. A [local number](../theories/current/partner-switch.md) cannot certify which
whale made the sound.

## How often can a second recorder check the next mark?

We repeated [the reviewer's broader screen](return-review-plan.md).
Start with every focal cue on a multi-tag date and look for the
next nonfocal start within eight seconds. Use the same tie screen.
Drop the cue-link and prior anchor requirements. This counts
candidate pattern matches and can include accidental links.

| Screen | Linked cases | Focal on other tag | Nonfocal on both |
| --- | ---: | ---: | ---: |
| All | 70 | 39 | 31 |
| Other target excerpt has a focal mark | 50 | 39 | 11 |
| Outside 31 March | 37 | 34 | 3 |

Only 70/388 cases link by the reciprocal pattern rule. They cover
59 distinct target rows out of 314. Taking the next strictly later
nonfocal start despite a tie at the cue adds rows 1966, 2266 and
2982, with no additional links. Requiring focal annotation anywhere
in the other excerpt automatically keeps every focal target. It
is a description of the selection. It cannot correct for missing
labels. The last two rows are separate restrictions of the first.

## Could the earlier pace predict the deadline?

Using the two prior starts of the selected class in 15 s on each
recorder, repeat the last interval. Predict early if the projected
start falls by the deadline, including overdue projections. The two
forecasts agree on all 39 shared histories before requiring returns.
In 38/39, both previous starts agree within 100 ms in cue-relative
time. Their agreement offers little independent evidence.
Only 29 have two targets. Each recorder gets 25 right, versus 13
for always early and 16 for always late. Following the previous local
number gives the same counts. At cue rows 3606/3511 both clocks
predict early, but the selected starts at 3608/3513 are 4.8451 and
4.8445 s away.

Post hoc, a four-second period from the last start gets **26/29**.
This predicts early once two seconds have elapsed since
the last selected start. Rotating previous periods one place
within date and direction while holding elapsed time fixed gets
25/29. Restricting to the first cue
per distinct B target gives 23/26 for all three methods. Removing
disputed credits in B's two prior marks or target gives 24/27 for
the observed period, 25/27 for four seconds and 24/27 for rotation.
One date, 1 April, contributes 21/29. Omitting it reverses the
one-case difference. Repeating the interval gives 7/8, elapsed
time gives 6/8 and always late gives 4/8 on either recorder.
Both timing rules use the target class's own history. No term
in either measures how the other whale sounded.

Codex wrote the analysis and rechecked it from integer onset times,
pairwise maximum gap differences and binary search on each role's
timeline. After explicitly handling the tied start, the second
calculation agreed on all 34 pairs of targets, 17 nonfocal links,
eight early examples with both guards and forecast totals.
Two independent reconstructions from the CSV also agreed on the
timing bounds, click discrepancies, prior focal counts, wider
screen and history checks.

A useful future comparison would keep cases
with competing, independently localized callers and continuous
coverage on new dates. One pair of verified different waits
straddling two seconds by at least 100 ms each would refute the
proxy. A sample without competing targets leaves it untested.

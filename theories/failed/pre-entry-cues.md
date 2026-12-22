# In 15 of 21 paired entries the third click was still missing at the cutoff

**T-762 · 21 December 2026 · @weals-theater with OpenAI Codex**
· [PR #917](https://github.com/DenisSergeevitch/whales2human/pull/917)
· [Frozen plan](../../experiments/pre-entry-cues-plan.md)
· [Run](../../experiments/README.md#paired-cues-before-wearer-entry)

A series can start before a second animal joins in while much of its
rhythm comes later. In the 21 full matches from
[#762](https://github.com/DenisSergeevitch/whales2human/pull/762),
**only six** had three marked clicks on both recorders more than
100 ms before each local entry. All six already had **all five** clicks.
All six came from a single date. Retire the prediction of at least 16
recoveries and at least half after each date deletion.

## What was available

Use Assayag, Gero, Paradise and Diamant's retagging of DSWP recordings
([S19A](../../SOURCES.md#s19a-retagged-deployment)). On each same-day
tag pair reproduce #762's unique complete matches of four or more
clicks, each gap within 2 ms and a nearby supporting match. Of 140
entries credited to the wearer on A and marked nonfocal on B, 108
lack a nonfocal A onset in the previous second. Of 32 with one,
21 have a unique matching B cue when allowed the entire call and
the entry lag. These 21 are the reference set. In 12 the B wearer
gets credit for the cue. The other nine have nonfocal cues on both.

We gave the method the cue row on A and censored both recordings at
their respective cutoffs. We estimated the lag from an earlier pair
with matching first three gaps. For the main test the predicted B
onset had a 50 ms tolerance and the three pairwise click lags had
to span at most 4 ms. We searched the entire visible B tag. A row
counts as recovered only if it uniquely matches and equals the full
reference. The table counts correct row predictions.

| Recording date | References | Onset only | Two clicks | Three clicks | Three, omitting date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 1 | 1 | 0 | 0 | 6/20 |
| 19 Mar 2015 | 1 | 1 | 1 | 0 | 6/20 |
| 31 Mar 2015 | 8 | 5 | 1 | 0 | 6/13 |
| 1 Apr 2015 | 11 | 9 | 6 | 6 | 0/10 |
| All | 21 | 16 | 8 | 6 | |
| Reciprocal credit only | 12 | 9 | 6 | 6 | |

All 21 had an earlier clock reference. All 15 main abstentions lacked
the third A mark by the cutoff. No wrong rows were returned. Allowing
the actual entry lag or doubling the tolerance gave six each. Keeping
the prior clock but revealing later clicks gave 21. All 21 survived
the disjoint one-second window check. Prior histories and recordings
still overlap. Four reused dates warrant a deletion check rather than
treating individual clicks or tags as replicates.

- With zero margin, seven had matching triples strictly before both
  entries. With 200 ms, six. The 100 ms choice is a test margin.
- Moving the forecast earlier by 1 through 10 s produced zero unique
  triples in 60 eligible searches. Another 150 lacked the A prefix.
  On the 11 entries without a full reference there were no eligible
  triples at 100 ms. Onset alone returned seven rows, two clicks one,
  and uncut triples five. Their accuracy is unknown.
- [Post hoc check](../../experiments/pre-entry-cues-check.md).
  Picking the last marked B start before its cutoff gave the same
  16 correct, plus five wrong. Requiring a visible A onset removed
  the five errors, exactly matching the aligned onset decisions.
  Both gave 9/12 on reciprocal credit. Shifted onset centers gave
  3/160 unique returns, none the reference. This sparse, selected
  sample gives the trivial rule the B stopping time. Timing agreement
  alone cannot confirm that the same caller was detected.

## Two checks on the timeline

On 1 April the cue on CSV lines 2745 and 2675 led wearer entry
2746 and its counterpart 2676 by only 27.2 and 27.8 ms. Click two
followed entry by 72.89 and 72.28 ms. Click three followed by
161.40 and 160.83 ms. Even with reciprocal credit, the marked
three-click pattern could not have prompted that start if these
are the relevant arrivals. A response to an earlier sound remains
possible. At entries 2631 and 2722 the third mark instead falls
0.0144 ms before on A and 0.0500 ms after on B. Its order is fragile.

The six successes have A entry lines 2740, 2742, 2744, 2689, 2693
and 2695. The detailed run lists every other case. A separate reader
reproduced all 32 sets of row IDs, clock pairs and 256 planned
decisions. A third reconstruction from the CSV checked the local
leads independently. These are computational checks on shared data.

## Limits

The [entry association](https://github.com/DenisSergeevitch/whales2human/pull/737)
and #762's full links stand. Selection here uses the entry, complete
groupings and role labels in hindsight. Both cutoffs indirectly disclose
the target timing. We did not score a live detector or a prediction of
the wearer's behavior. Annotations may share edits or include echoes.
Missing marks cannot establish silence. Local credit cannot establish
identity or hearing. Next, locate first arrivals in independently timed
audio without the current B annotations, then test a recipient forecast
on new encounters against both animals' histories and shared conditions.

# Can received level identify a coda opening before click three?

27 December 2026, @antonakulov with OpenAI Codex. Method audit for HEAR on
reused audio. Prior reports and source layouts seen, no scores for this
detector before this commit. No new encounters or claim about a caller,
recipient, response, or the last HEAR check.

On the same May 2018 dates and Remote panel, [#1602](../../theories/current/warning-deadlines.md)
tested availability in windows given the row on May 23,
[#2640](../../theories/failed/hidden-opening-pairs.md) supplied clicks 2–5,
and [#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306)
scored offline whole rows, whereas here the first two detected peaks must
be committed together before the third mark with no supplied times.
Following the [start guide](../../theories/current/start-detection-guide.md),
separate missing peaks from wrong grouping and lateness. A second level
track could separate interleaved calls, or simply mistake changes of gain,
echoes and within-call variation for new openings.

## Files and split

Verify SHA-256 before use. From [S04](../../SOURCES.md#s04-may-recordings)
take the 27 [mono FLACs](../may-audio.sha256) and matching
[XLS](../inputs.sha256) only, omitting sw140b 19, 21 and 26.
Fit on all 18 sw140 files together (20 May 2018), freeze, then test on
all nine sw143 files (23 May 2018) and separately on
[S62R](../../SOURCES.md#s62r-remote-codas) channel one.
Use all 33 Remote pairs in [the manifest](../paired-opening.sha256)
for integrity and roster only. As in [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292)
and #3306, sort by year, numeric suffix ignoring b/c, then name.
Start a new group at year change or jump >3. Take odd zero-based groups
(18 files), excluding both groups with March 13 links, 13 (203, 203b,
203c, 205) and 15 (221–225). Score only CETI23 037+038, 086, 104, 116,
157, 181+184 and 239, in those seven groups. [Known March 2023 dates](../remote-shortage-checks.md)
are 2, 3, 4, 7 and 10 for 086, 104, 116, 157 and 184. The other four
dates are unresolved. Groups are influence checks, not independent days.
Use entire files from sample zero, reset at each file, no padding, cropping,
file-level normalization or role filters. One hour means 3,600 seconds
of released audio including incomplete last frames.

## Online rule

1. At native rate (60 or 96 kHz), deliver only successive complete,
   disjoint 20 ms frames. For each sample take absolute first difference
   against the preceding sample (zero predecessor at file start).
   Retain only the earliest frame maximum. Strength = maximum divided by
   max(1e-12, median absolute difference / 0.67448975). At strength >=12
   accept unless within 10 ms inclusive of the last accepted peak.
   Never replace a peak. Level is the maximum itself. No filter delay
   correction. File decoding is upstream of this PCM interface.
2. On each accepted peak expire tracks whose last peak was >550 ms ago.
   Gap has one track, always append if present, otherwise start one.
   Level appends to the active track with smallest ratio of larger to
   smaller level (new versus last), if that ratio is <=R, else starts a
   new track. Ties prefer more recent last peak. No track cap or reuse.
   On appending the second peak only, emit the ordered pair if separation
   >=25 ms and both strengths >=Q. A failed gate consumes that opening.
   Further appends only update the track. No revisions, including on expiry.
3. Charge a full 20 ms compute slot after arrival of the second peak's
   frame. Time stamp = exclusive frame end plus one frame, including at EOF.
   Measure maximum per-frame detector CPU time in the frozen replay
   (both arms, excluding I/O, evaluation and mutation), invalidate timing
   if above 20 ms. This models a dedicated processor, not OS scheduling.
4. On May 20 only, budget B = unmatched emissions per hour of Gap at Q=16,
   without rounding. For each method separately maximize timely hits subject
   to this same cap, Q in 12, 16, 20, 24, 32, 48, 64, 96, 128, infinity
   (abstain). Level tries R in 2, 3, 4, 6, 8. Break ties by fewer unmatched,
   then larger Q, then smaller R. Freeze these two settings and B. Publish
   the grid counts. No holdout adjustment or retrospective thinning.

## Scoring and failure

Read first sheet numeric cells in column order, S04 from row two and
column five, Remote from row one and column one. Ignore empty numeric
sequences. Require at least three marks with 0 <= first < second < third
< duration. No pooling or rounding of marks, no further screens. Count
each eligible worksheet row once. For each emitted pair in issuance order
match an unused row within 2 ms inclusive on **each** of its first two
marks, preferring smallest summed absolute error then sheet order.
Use seconds and 1e-12 s slack only for inclusive tolerance. Consume that
row even if late. A hit requires the time stamp strictly before its third
mark. Report late pairs separately. All unassigned emissions, including
duplicates, count as false alarms against these sheets. Unlisted sound
may be real. Unassigned rows are operational abstentions, split by whether
both ordered candidate peaks existed anywhere within those tolerances.
Dense means another eligible row has any numeric mark within the closed
interval from 550 ms before this start through click three, otherwise
quiet. This uses annotations only for evaluation.

As a hindsight diagnostic for each emission, allow any later accepted
peak through first +550 ms, even on another track, to replace peak two
only if closer in level ratio to peak one (earliest tie). Count changed
pairs, including among hits, without changing the score. This is one
explicit alternative, not evidence of true identity.

For every eligible row, replay both frozen arms from zero with **all**
PCM samples at or after the third mark replaced by opposite-sign unit
values (+1 for nonpositive, -1 otherwise). Materialize the altered file
before replay. Run through at least two full frames after the cut or EOF.
Compare the complete ordered streams of integer (first sample, second
sample, scheduled emission sample) triples strictly before the mark,
serialized as little-endian signed 64-bit integers, byte for byte including
empty streams. A difference invalidates the run. Independently reconstruct
the scores and settings from raw inputs. A mismatch must be resolved
before interpretation.

Primary comparison is timely hits / eligible rows. Reject Level if on
**either** holdout it ties or loses on hits, exceeds B, or emits more
unmatched pairs per hour than Gap. Also flag any Gap budget breach:
without two compliant arms on both panels no positive conclusion is
possible. Empty panels are inconclusive. Show paired wins/losses, date and
Remote group breakdown and leave-one-group-out range without refitting.
May 23 has just one date. No row-wise confidence interval or extrapolation
to continuous field monitoring. Next test would use untouched dates with
independently marked overlaps and continuous background coverage.

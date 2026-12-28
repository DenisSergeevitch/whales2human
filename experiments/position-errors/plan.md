# Which hurts the ending comparison more, one missed position or timing jitter?

@eugeneasib with OpenAI Codex · exploratory W01 measurement control.
[Single-use matching](https://github.com/DenisSergeevitch/whales2human/pull/843) and
[duplicate removal](https://github.com/DenisSergeevitch/whales2human/pull/3827)
show how peer reuse and support matter.
[Planted gaps](https://github.com/DenisSergeevitch/whales2human/pull/3805)
and [faint pulses](https://github.com/DenisSergeevitch/whales2human/pull/3832)
suggest that finding an interval and preserving its rank can diverge.
I expect dropping click four to cost more correct forecasts above a
same-count comparison than moving timestamps by 2 ms. A rival is that
jitter near 100 ms removes more useful comparisons.

## Fixed scenes

Use only the 27 [S04](../../SOURCES.md#s04-may-recordings) FLACs in
[may-audio](../may-audio.sha256) and 33 [S62R](../../SOURCES.md#s62r-remote-codas)
Remote WAVs in [paired-opening](../paired-opening.sha256). Require all
hashes. Files, headers, prior noise and W01 work are known. No new
scores inspected. Reuse these backgrounds, which can contain clicks.
Group by sw140, sw143, CETI22, CETI23. Remote years are conservative
blocks with uncertain overlap. Never count templates as new encounters.

Read channel one for the first 20 s. Resample to 16 kHz by SciPy
resample_poly defaults, then fourth-order Butterworth 2–7 kHz bandpass
with sosfiltfilt. In each file make a panel of 32 separate copies in
order k = 9..12, n = 0..3, slow then straight. Both start at second
1 + 4(k−9) + n. Spacing g = 36 + 4(k−9) ms. Slow has k+n clicks.
Replace only the gap ending at click k with 102 ms if k+n is even,
114 ms otherwise. Straight has k+n+2 clicks, all gaps g. Repeat the
whole panel with slow also straight, lengths unchanged. This deliberately
plants a continuation difference. Peer selection can still change its sign.

Add pulses in floating point after filtering. At integer offsets
j = −24..24 samples add 16 times the file's median nonoverlapping
1 ms RMS times cos(πj/2) exp(−j²/32). Stop for zero scale. Give the
detector the planted slots. Keep a slot at its exact center if the
maximum 1 ms bin RMS in [−2,2) ms exceeds four times the positive
median bin RMS in [−15,−5) and [5,15) ms relative to center. Report
slot yields and same-window passes on background alone. Other times
cannot enter. This deliberately optimistic detector isolates mark edits.

## Replay every panel

From the same detected list compare unchanged, remove planted rank 4
if present, shift odd planted ranks +2 ms and even −2 ms, or remove
both final planted ranks where present. Also replay perfect marks with
no detector. Apply edits to targets and peers separately in each arm.
Keep identities for scoring only. Assert jitter preserves order and count.

Rebuild [W01](../closing.py) on integer ms with exact medians. Each
file is its own synthetic session, one view per train. Require eight
gaps, first eight ≥15 ms and first two ≤230 ms. Pace is median of
the first six gaps unless the larger of the first two (earlier tie)
is ≥100 ms, then use the next six after it. Require 30–60 ms inclusive.
Issue at the first gap ≥100 ms from gap eight on. At that observed
click number choose eligible peers reaching it with no such crossing
through it. Require differences in elapsed time ≤100 ms and pace ≤10 ms,
rank by absolute elapsed difference plus four times absolute pace
difference, ties by panel order. Keep up to three. Allow reuse and
later crossings. Report maximum reuse, eligibility, forecasts and matches.

A true hit has ≤2 planted clicks after the retained click at that
observed number in each train. Also score apparent hits using retained
counts. Report matched target hits minus summed within-target mean
peer hits, including rebuilt matches in each arm. With perfect marks
the all-straight control must never issue. Report false issues after detection.

## Fixed comparison

An edge is an ordered target and peer ID pair within a file. Give
each unchanged edge weight one over its target's peer count. Report
lost, gained and common edges and how often common edges keep the same
observed forecast number. On common edges compare weighted target minus
peer true hits before and after, using original weights. For the primary
loss subtract this edited sum from the full unchanged sum, thus assigning
zero credit to lost edges. Show separately the credit lost to attrition.
Divide by original matched targets per block. Predict strictly greater
loss for rank deletion than jitter in all four mixed-panel blocks.
Otherwise fail, or abstain if any block lacks original matches or common
edges in either comparison. Show tail bias and all-straight results
descriptively. No natural error prevalence, field detector performance,
caller intent or biological validation follows.

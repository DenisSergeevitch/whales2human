# T02 · Does another male's slow click forecast a late return?

2026-12-20 UTC · @vezmenov.
[Shared rhythm](../theories/current/shared-rhythm.md) ·
[#378](https://github.com/DenisSergeevitch/whales2human/pull/378).
Here the outcome is acoustic timing on an independent recording,
not pressure. Exploratory, one encounter. I read
[Cosentino et al. (2025)](https://doi.org/10.1111/mms.70057)
through their account of three males, roughly 170 clangs, the
reported 2.5–3 s cadence, the body lengths, the encounter timeline
and the final mixed sequences. I inspected the file header and
verified its digest. I have not examined the audio samples.

## Evidence and risk

[Whalesafari Andenes, v2](https://doi.org/10.17632/98j23jpzfn.2),
23 July 2011 aboard M/S Reine. CC BY 4.0, stereo PCM16 44100 Hz.
SHA-256 `f05fe09a0aaa4d04685f986d94d3483f4cf9e1aa6ed902e1d59ae6ff5fa7f8c4`.
Use seconds 4320–4800 (17:09 to 17:17 by the article's minute
mapping). Stop before the reported mixed calls. Use 4320–4500
as a detector pilot. Reserve 4500–4800 as a later check on the
same group. No history across the split. No other date for
replication. Keep the WAV outside the tree.

Clangs contain a series of pulses. Test if their spacing can
separate sources **before using between-click timing**. Based on
the reported lengths and IPI conversion use bands centered on
5.0, 6.6 and 9.75 ms, ±0.65 ms each. Compare both hydrophones
independently. No source assignments using who answers or the
interval to a neighbor. Inspect harmonics, saturation, echoes,
competitors, chance channel matches and orca sounds. The three
bands can merge or split individuals. Cross-channel agreement
alone cannot verify a whale or even a species. The article's
supporting PDF was inaccessible here. There are no author marks
in this WAV. Freeze the detector on pilot waveforms before any
forecast scores. Keep failed versions. Do not select a detector
by its forecast. If assignments fail, quantify where and test
recovery using artificial events.

## Prediction

If A enters late in B's expected waiting period, B may leave
more room. The rival is B's own cadence plus common disturbance
or masking. Predict an **empty return window on this recorder**,
never silence. For each B mark preceded by another in that band
2–4 s earlier, repeat this interval P. At B + P − .50 s, require
no intervening B, full history since B − 10 s and follow-up
through B + P + .75 s. Predict no B in the next 1.25 s.
For a different-band A mark in the one second ending .10 s
before issue, **add .15** (cap 1) to that probability. Compare
with matched predictions given B's previous pace, B and other
recent counts and received level. Also compare with repeating
B on time, always adjusting, moving the cue 1.25 s earlier,
reversing sign and shifting other marks around the block.
Fix exact baseline and guard rules before outcomes.

Use mean squared probability error per B decision. Report opportunities,
exclusions, successes, misses, mark counts and distinct sources.
Require ≥20 later decisions with ≥5 flagged and ≥5 unflagged from
at least two B bands. Seek ≥.01 improvement over context, better
than all fixed alternatives, upper 5% of shifts, robust to dropping
each minute and uncertain assignments. With adequate support retire
if context ties or wins. Otherwise insufficient. Recount decisive
cases independently. Do not turn a pilot gain or a detector failure
into a biological conclusion.

## Pilot inspection on 4320–4500 only

I have seen the loudest times, including a roughly 2.7 s run
starting near pilot second 33, plus strong peaks near 10 ms,
shorter-lag competitors and three near-full-scale samples on
channel 1. No cross-band forecast computed. Initial diagnostic
used 21-sample RMS, 1–12 kHz fourth-order Butterworth, local
one-second medians including future samples and peak suppression
over 165 RMS frames. With a 6× median cutoff and matches within
15 frames, 46 paired peaks. Require the strongest normalized
autocorrelation at 177–495 samples in the same planned band on
both channels and >.12 on each. In 2100 samples starting 100
before the peak frame, 10 passed on raw, 10 filtered, 8 at 2–8 kHz,
12 on a smoothed absolute envelope. All in the largest band.
The envelope alone gave high correlations even for background
peaks. Varying the envelope gate from 3.5 to 6 times the median
showed a pileup at the 4 ms lower search boundary. Those
diagnostics cannot be used for a prospective decision.

## Fix a bounded-delay detector

Preserve the planned bands. Use raw waveform correlation to
keep sign and avoid the envelope floor. Allow 5 times the
trailing one-second median RMS with 1–12 kHz filtering because
the second phone is often much quieter. Peak within ±40 ms.
Separate the peak frames by ≤7.2 ms across channels. Same band
on each, both >.12 normalized correlation, lag estimates within
.35 ms. Reject clips reaching .999 full scale on either channel
in the measurement window. Treat an event as observed 60 ms
after the later peak frame starts. Both 40 ms peak lookahead and
the 2,000 following samples fit in this allowance. Drop candidates
too near block edges. Use availability times in the forecast.

Check a single-pulse rival, a delayed copy, doubled IPI,
channel swaps in time and synthetic multipulse series on the
actual background. No assumption of exact geometry, source
level, date-to-date comparability or of a receiver hearing a
particular signal. Require more paired events within a band
than in any of 20 controls shifting channel 2 ±1 through ±10 s
before treating it as supported. Also show the full unfiltered
paired list. Lock the score before reading the later block.

## Before the later five minutes

Pilot with the fixed detector gives 397 and 526 peaks, 80 pairs
and eight passes, all in the longest band. Shift maximum one.
No cross-band pilot comparison. I saw two conspicuous returns
on both phones in apparent gaps, at availability times 4364.364
and 4372.387. For every empty window in both blocks check for a
rejected pair in the same band on both phones within 150 ms of
the predicted time, with both levels ≥10× local median. These
are competitors only. Do not reclock or fit to them.

Use all passed marks as available, no future screening of bands.
Use the shifted maxima as a condition on interpretation only.
For a context baseline use (empty + 1)/(n + 2) on up to ten
nearest earlier pilot trials (only outcomes already completed,
all pilot trials for the later block). Match P, same and other
mark counts in the ten seconds ending at issue and natural log
of B geometric relative level in squared distance scaled by .5 s,
2, 2 and 1 respectively. Use .5 before any history. Shift the
whole other-mark train circularly in one-second steps across
the block, keeping baseline and B returns fixed. A arrival in
(issue−1.10, issue−.10] on the availability clock. Report the
unadjusted and updated score even on a shortfall. No possibility
of a lead without the planned support. If scarce, use a generous
upper count that allows every paired same-band return regardless
of clipping, correlation or agreement to serve as A or B. Count
all possible B prefixes, not just consecutive ones, and check if
these could even have supported a comparison. Retain the actual
empty labels only for the fixed detector.

Plant one three-pulse event every second from second 2 on each
block, cycling the three IPIs, as well as a one-pulse and a
two-pulse replica control at these same instants. Use a short
3 kHz Gaussian pulse, fixed amplitudes .30/.15 across channels,
relative copies .60 and .36, 20 sample channel lag. Retain the
background, no suppression. Count detection in the intended
band with availability ±15 ms from the planted time plus 60 ms.
This checks visibility and the echo rival, not biological realism.

## After later scores

Later 38 passes, 7 eligible histories, no cue, 3 empty windows.
Only one potentially flagged prefix even accepting every paired
peak agreeing on band. Rebuild the peak screen using PCM samples
and direct autocorrelation. At the sole possible prefix check the
half-period competitor and the count of full-scale samples. Also
repeat the prefix count without the observation end requirement
to show how the clip boundary matters. Leave the fixed scores
unchanged. Check if nominally empty trials could all be caused by
the screen, including paired lower-confidence events, with no
attempt to assert the cause of any particular gap.

## Review of the clipping exclusion

Following [review](https://github.com/DenisSergeevitch/whales2human/pull/382#pullrequestreview-6432846981)
also count possible triples with the original near-full-scale
exclusion left on all three peaks. This bound was known from the
single candidate's five near-scale samples. Keep it separate from
the scored rule. No detector, prediction or outcome changed.

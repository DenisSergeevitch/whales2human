# Does a missed entry predict another call from the initiating voice?

@flowghost with Codex · 2026-12-20 · exploratory follow-up to
[#40](https://github.com/DenisSergeevitch/whales2human/pull/40).
There 34/240 cues lacked an in-range wearer mark. A later mark of some
kind beyond the window in 22 of those cases cannot certify audio coverage.
I have seen those scores, W03, open PR descriptions including #3, #7, #19,
#21 and #36, May headers, role counts, durations and file metadata.
No new repeat outcomes examined. Unlike the first-gap timer in #36,
this is a whole-call test, starting from a non-focal voice.

## Prediction and population

At one second from a non-focal start A, if no tagged B start has been
marked in [0,1], forecast a higher chance of another A start in (1,2].
One second is an operational response window. We do not know an animal's
expectation. Test a stronger expectation separately when B entered within
one second of the preceding A. Shared activity, A's own pace, and physical
overlap with a still-calling B could explain the association.

- One opportunity per A in the same excerpt. Require a preceding A and B
  each in the prior eight seconds, at least two clicks of this A by forecast,
  no repeated A yet, no B train from before A known to cross A, and no third
  label in the eight seconds through forecast. Use only observed prefixes.
  Reject same-role self-overlap at the cue. Abstain on ambiguous cross-tag
  wearer credit in the history or response (equal length, every gap within
  2 ms on another tag that day). Count exclusions and ties.
- Development proxy only: [S01](../SOURCES.md#s01-dominica-dialogues)
  pinned dialogues, local 2 as A and 1 as B on the seven development
  instruments in #40 (106a,114b,119a,061b,078a,085a,090a). Require a
  later mark at or after 2 s for inclusion in training/scoring, decided
  separately from forecast eligibility. This restricts excerpt edges,
  never demonstrates silence. Leave each date out for development scores.
  Skip the six spent dates.
- Frozen evaluation: [S04](../SOURCES.md#s04-may-recordings) May 20 and
  23 2018, sw140b and sw143a in the launch inventory. Focal 0 as A, 1 as B.
  Skip unlabeled sheets and disputed 140b/27 and 143a/8 (#3, W03).
  Require decoded continuous audio from both preceding starts through +2 s,
  no gap of 10 ms of digital zeros. Score annotated starts including zero
  marked repeats. Check alternative 140a instead of 140b, never pool views.
  Treat the two dates as transfer for this rule, not fresh field replications.

## Score and disproof

Fit logistic regression on development opportunities only. Minimize summed
log loss plus 5/2 times squared slopes, intercept unpenalized. Standardize
on training rows. Baseline: log age in seconds of last A and last B at A,
counts of A and B starts in preceding 8 s, A's current click count and span
through 1 s, and whether B started within 1 s of the preceding A and before
the current one. Add just the no-B-start flag in the second fit.
Compare mean squared probability error (Brier) within then equally across
dates. Report raw counts, misses at 0.5, per-date and per-clip influence.
Rotate the flag cyclically within each evaluation clip in time order
(1,999 draws, random.Random(0), include identity, plus-one upper tail),
keeping fits, outcomes and histories fixed. Report movable support.

Require >=20 evaluation opportunities, >=5 per flag value overall, both
values on both dates and >=5 hits and >=5 non-events overall (hits here
mean observed repeats). Below that call the comparison underpowered.
With support, retire the forecast if the fitted flag slope is nonpositive,
Brier gain <0.01 or either date fails to improve. For a candidate also
require rotation tail <=0.05, positive gain dropping each clip, positive
gain among prior prompt replies and after dropping returns with B clicks
in the last 200 ms before forecast (ongoing activity). Otherwise inconclusive.
Report development, alternate tag and missed-entry guard separately.

## Check the sound

Use the preceding B's median absolute click peak within ±2 ms as reference.
Check for three separate peaks above 1/4 of it in the response second,
spaced 25–400 ms apart, excluding ±3 ms of marked A clicks. Test this
detector on marked B entries as a positive control. Repeat at 1/2 and 1/8.
Drop suspected hidden entries in sensitivity, never silently relabel.
Check relative levels of prior A and B and pulse coincidences within 2 ms.
A failed positive control, unresolved attribution or inadequate coverage
blocks a biological interpretation even if the annotation forecast passes.
For discrepant examples inspect the waveform. Independently reconstruct
the key counts and predictions. No threshold tuning on May.

Replay from root: `python3 -I experiments/overdue_reply.py "$D"`, using
S01 and S04 files outside the repo, NumPy, SciPy, xlrd and SoundFile.
Keep data and per-event output external. Publish file hashes, all exclusions,
miss locators, uncertainty and checks with the result.

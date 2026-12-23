# Does a first sample of calls improve the estimate of the day's initial spectral mix?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

We selected this question after screening 50 locally recorded ideas.
It was defined before those scores. In S03, randomly splitting each
eligible date's calls into disjoint tens, moving halfway toward the
first sample's fraction of first-click a labels reduced the squared
error for the second sample by 35.50% on 11 later dates. Averaging
exactly over all splits gave 35.38%. This plan follows that observation
and precedes the transfer to Dominica. Unlike
[#676](https://github.com/DenisSergeevitch/whales2human/pull/676)
the target is a single proportion. Unlike
[#745](https://github.com/DenisSergeevitch/whales2human/pull/745)
there is no hidden letter inside the same call.

## Collections and duplicate safeguards

Use the pinned [Beguš S03 Galápagos](../SOURCES.md#s03-galapagos-codas)
release (2023 dates), and [Beguš et al. S58B](../SOURCES.md#s58b-spectral-labels)
in Dominica. Read autovpkcodastr in codasp.csv. Join unique codanum
to codamd.csv and to codaNUM2018 in [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas and [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
by number. Require matching declared counts in S01 and S19A, as many
a/i letters as marks, three durations within 1 ms, and a tag whose
day of year agrees with S01's day-first date. Check hashes below.

| File | SHA-256 |
| --- | --- |
| S03 | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` |
| S58B codasp | `770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b` |
| S58B codamd | `e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899` |
| S01 DominicaCodas | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| S19A retag | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |

On each qualifying Dominica date keep just the recorder with the
most eligible rows, breaking ties by tag in ascending order. Repeat
with the last eligible tag in lexical order. Never treat two tags
as independent encounters. Compare earlier and later Dominica dates
at 1 April 2015. Count and date checks inspected metadata before
this test. The 2014–16 recordings have been extensively reused for
other questions and do not overlap S03 dates. Both tables supply
automatic codes. Their acquisition, selection and classification
protocols may differ. No real-time cue, caller, echo path or
recipient is identified.

## Sample coverage, not time order

Use the first valid position (letter one must be a or i). Require
≥20 calls per retained day. Reproduce the S03 comparison with the
mean of eligible daily proportions on the first 12 dates as baseline.
Test on the last 11 dates. Then **freeze that baseline** and apply it
to all eligible Dominica dates. The prediction is the average of the
baseline and the first sample's a fraction. The target is the a
fraction in a second disjoint sample of ten. No row order as clock.

Average squared error over all disjoint splits exactly using the
finite-population variance of a sample mean and the negative covariance
of the two means. Give dates equal weight and independently check by
a hypergeometric calculation. Compare to the fixed rate alone and
substitution of a sample of ten from another test date averaged over
all eligible other dates. A population difference might drive a naive
gain. Repeat both forecasts using the mean of other Dominica days as
a locally calibrated baseline. This diagnostic uses dates on both
sides of the target and excludes the target day from calibration.
Give example losses, 10,000 paired date bootstrap draws conditional
on baselines, leave-one-date-out gains and tag sensitivity.

Require ≥7 Dominica dates. With support retire transfer if it raises
error over the fixed rate. Advance only for ≥5% less squared error
than the fixed rate, a positive 95% lower limit and improvement on
every date omission, over other-date samples, after local calibration,
on both time periods and using the alternate tag. Otherwise inconclusive.
Recording and annotation effects can create a daily difference.

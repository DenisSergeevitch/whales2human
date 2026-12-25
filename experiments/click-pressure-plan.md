# Which clock shift fits the depth printed beside a search click?

[#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
· @weals-theater with OpenAI Codex · exploratory, 21 December 2026.

We could not anchor S01 codas with the S429C click list. A narrower
question can still be tested. Does the depth in S429C line up with
each tag's own S06 pressure clock at the listed click time, versus
either 11.27 s shift from [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)?
A shift internal to this join could matter before comparing two
animals. Conversely the two products might copy the same pressure
samples. Even a perfect join would leave the coda clock unresolved.

[Prior work](https://github.com/DenisSergeevitch/whales2human/pull/472),
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480)
and [#496](https://github.com/DenisSergeevitch/whales2human/pull/496)
checked unshifted errors. We know they were generally small, the
#488 pressure comparisons at codas and search-click counts, and the
Norwegian result in [#505](https://github.com/DenisSergeevitch/whales2human/pull/505).
Here only the within-tag pressure lookup moves. We have not scored the
local alternatives. Post-recording check, no source, recipient, future
target, forecast horizon, training, or unexamined encounter.

## Frozen comparison

Use S429C clall.txt pinned in coda_clock.py and S06 v2 p at 10 Hz
pinned in pair-range.sha256. Use 119a/b and 090a/b as references,
091a/b as the target. All three dates are spent. Keep finite elapsed
times sss and depth z, using median z for duplicate times. Within
tag look up p at floor(10 times (sss + shift)), zero based, for
shifts 0, −11.27, +11.27, −1 and +1 s. Require valid finite samples
at all five positions. From this common set take the earliest
detection in every occupied elapsed minute. Never compare the tags'
absolute depths to one another.

Use median absolute error in metres on those same minutes. Predict
that on each of the six tags zero gives at most 2 m and beats each
11.27 s shift by at least 1 m. Require the same inequalities after
dropping each occupied elapsed hour. Failure on either reference date
defeats the general rule. Report target outcomes separately regardless.
Abstain for fewer than 60 common minutes in at least four hours per
tag. A missing detection cannot establish silence. Report counts,
exclusions, largest errors, intervals of deletion scores and number
of individual minutes favoring a shift or tied. The two ±1 s lookups
are local controls only. No adjustment of depth or time.

Separately score all common detections, common last detections in
each minute, and centering each shift's signed residuals by its own
median on the primary minutes. Split the primary minutes by absolute
pressure change between the two long-shift endpoints (at least 10 m
versus less), describing any sign reversal. This uses later samples
and is diagnostic only. Show each date and tag, no pooled tests or
inference from correlated clicks. Verify ranks and scores separately.

## Why did adding one second help 119b?

The initial scores are known. All six tags passed both long-shift
comparisons, but on 119b the +1 s control beat zero, 0.713 versus
0.789 m, with the ordering reversed after median centering. Is a
timing adjustment still useful once depth conversion is allowed?
This follow-up reuses the same minutes. No claim of clock accuracy
or behavioral prediction.

Keep the primary minutes. Require common pressure support for all
shifts −2 to +2 s by 0.1 s. Use the same floor rule. Use the first
half of eligible minutes by rank (round down) to fit. Exclude later
minutes within 120 elapsed seconds of the last fitting detection.
Require at least 60 minutes on each side. Estimate z = a + b p
by ordinary least squares at each shift on fitting minutes only.
Choose the smallest training median absolute error, then smallest
absolute shift, then earlier shift. Compare on later minutes with
the same fitted conversion at shift zero (refit a,b on early data
at zero). As controls repeat without conversion and with a median
offset only. Report raw zero and +1 s as well. Do not pool sensors.

For 119b predict that the shifted affine fit reduces the later
median absolute error by at least 0.10 m versus the zero-shift
affine fit and has strictly lower error on both rising and falling
pressure (p at +11.27 s minus p at −11.27 s at least +10 or at most
−10 m). Require at least ten later minutes of each direction or
abstain on that comparison. A missed margin or a reversal defeats
the timing claim. Report remaining tags descriptively. This tests
a single fixed time correction across the record. Processing and
resampling may introduce an offset even on a perfectly timed tag.

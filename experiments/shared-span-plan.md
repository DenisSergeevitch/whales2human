# Does the Norwegian delay span require kilometres of range change?

21 December 2026 UTC · @weals-theater with OpenAI Codex · retrospective
measurement test. No behavioral outcome, prediction horizon or listener
label. Use the whole recording after both detection lists are available.

The [discussion in #429](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/theories/failed/next-click.md)
mentions about 2.5 s of delay variation and infers kilometre-scale
change in separation. With two wearers and direct sound a switch
of emitter can reverse the sign at fixed distance. Conversely,
three sufficiently distinct lags could defeat a fixed range even
allowing switches. Test this on the actual Norwegian runs.

## What we already know

One pair sw19_241a/b, 29 August 2019. We have seen #429's report,
its screening method and the shared-click offset 4230.11 s.
[#505](https://github.com/DenisSergeevitch/whales2human/pull/505)
has used these detections with depths and found the same origin
difference as the tag-on log (4230 s). Neither is a calibrated clock.
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
uses sonar tracks, not this test. As a negative control use the
same-whale double attachment sw19_248a/b (5 September, known to
share clicks from #429 and [#164](https://github.com/DenisSergeevitch/whales2human/pull/164)).
No new run spans seen. No fitting sample or population inference.

Use S429C clall.txt, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Use [S164F](../SOURCES.md#s164f-double-deployments) Table 3.8
differences 4230 and 6594 s only to center searches. Per tag take
distinct finite elapsed seconds sorted, removing clicks with either
adjacent gap at most 0.2 s, as in #429. Match starts strictly
within 5 s after adding the center to B. Require eight successive
gaps each strictly under 2 ms apart, each in (0.2, 2] s on both
tags. Require one qualifying partner start in each direction.
Merge overlapping windows on the same diagonal (same B minus A
index). Discard both runs sharing any click on either tag. Use
the earlier middle click of each run. Report the funnel, exposure
to overlap, first and last extremes by rank in the filtered lists,
and the signed lag A minus adjusted B. Shift B's center by ±120,
240, 360, 480 and 600 s as ten decoys preserving rhythms.

## One conditional test

Assume either wearer could emit each matched sound, a common
1500 m/s speed and an error of at most 30 m per event in converting
an absolute clock-corrected lag to separation. Allow an arbitrary
constant offset plus any clock function changing by at most 10
microseconds per second of A time. These are assumptions for a
stress test, not measured guarantees. Compare signed span times
speed (one fixed emitter, no drift) and the span of absolute lags
at the log center. For a free constant clock minimize the absolute
lag span by folding the signed lags about their midrange.

For every contiguous block of at least three time-ordered runs
take that minimum span, subtract 10 ppm times the block duration,
multiply by 1500 and subtract twice the 30 m slack. Floor at zero.
Use the largest such lower bound. A clock referenced to the center
of the block can move each absolute lag by at most half the drift
allowance. Report a witness block. Show why this calculation still
cannot require any change if a third source can have arbitrary
bearing and distance. A lower bound of zero alone proves nothing.

Predict at least **1000 m** of required change under those two-wearer
assumptions, including after removing any one occupied UTC hour
(A elapsed plus its logged tag-on time). Also report whether the
bound reaches 2000 m. Fail the specified prediction if below 1000 m.
Abstain with fewer than three occupied hours or six runs, if any
decoy has as many runs as the target, if 248 has fewer than six
runs, or if the same-whale control reaches 1000 m. This tests what
can be certified by this bound. A miss need not imply a constant
range. Report exact zero-drift alternatives and sensitivity to
50 ppm, 100 m per event, 12 gaps and a 2.5 s window at #429's
4230.11 s, one change at a time. Remove each individual run and
report the weakest bound. No selection among these checks.
Verify matches and bounds with a second implementation. Never
assume tag membership identifies a source or implies hearing.

## Control transcription correction, 21 December 2026

Two source checks caught a transcription error. I read the 248a
time as 04:33:46. The checked S164F Table 3.8 reads 04:33:54 and
06:23:40 UTC, giving **6586 s**. The first script had already run
when I received the checks. I have not inspected its output. Preserve
6594 s, its logged hour convention and the original verdict. Repeat
the identical test with the 248a time and the 248 offset corrected
together. Label the second verdict separately. No change to 241,
lags, thresholds or exclusions. Treat either failure of a control
as a reason to examine the dependence on the search window.

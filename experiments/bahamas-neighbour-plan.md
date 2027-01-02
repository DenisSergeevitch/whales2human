# Does the same neighbour survive an independent reconstruction?

[T-2414](https://github.com/DenisSergeevitch/whales2human/pull/2414) ·
[Original plan](https://github.com/DenisSergeevitch/whales2human/pull/2414/commits/0f23a52be8324c931d810b805b3053883a643c1f) ·
[Result](../theories/current/bahamas-neighbour.md)

24 December 2026, @Shalimov04 with OpenAI Codex. Written before reading the
tracks or waveforms for this comparison. The published summaries, recorder
coordinates and archive inventory were visible. No new date is reserved.

The closest result is [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254).
We share **all** its Bahamas observations with [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256)
and [#185](https://github.com/DenisSergeevitch/whales2human/pull/185).
If the three long paths in [Shared course](../discoveries/shared-course.md)
really preserve source identity across gaps, the same independent Toulon
label should follow each path on both sides of each gap. A change of
label would also let one animal's apparent next step belong to another.
This tests an assumption behind a neighbour forecast.

## One recording, two methods

Use only AUTEC data set 1, 25 March 2002, start 22:40:49 UTC,
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings) and
[S185B](../SOURCES.md#s185b-bahamas-tracks). Keep the whole encounter
together. [#185](../theories/current/bahamas-echo.md) could not assign
sources from H1 echoes. Use the five-channel method here. Toulon's
five one-second position series are often interpolated. Their assignments
come from another algorithm on the same sounds. Neither is ground truth.
Verify the [24 WAV hashes](adeon/bahamas.sha256) and the six text hashes
in [#185](bahamas_echo.py) before use. The four shared hydrophones agree
in metres. Take both recording clocks at face value, with no fitted
translation, rotation or time alignment. Do not use the H1 movie.

## Reconstruct the published paths

Replay [#1254](adeon/bahamas.py) as committed at 09d9147. For each of
3M channels 4–6 and 3S channels 5–6 concatenate 35–40 through 50–55
at 48 kHz. Forward and reverse Butterworth, order 4 at 3–15 kHz,
then order 2 at 400 Hz on squared output. Divide energy by each
second's median (floor both at 1e-9, extend the last median over any
remainder). Peaks at least 10 dB, 20 ms apart. Subtract 1.4987 s
on 3M. Use the five receiver coordinates in that program.

For 30 s starting every 20 s from 0 through 1160 take all ten pairs.
Use the second receiver from 6 s before to 6 s after each window.
Bin second minus first times strictly within ±6 s every .01 s, smooth
with [.5,1,1,.5], subtract the mean and divide by SD plus 1e-9,
clip to [−1,12]. Sum at straight-path delay bins (−1 outside)
at 1505 m/s on x 8000–21000 and y −1000–12500 by 100 m,
z −400, −800 and −1200 m. Keep the 25 successive maxima suppressing
horizontal distances below 250 m each time.

Take eight successive best chains. Each point adds its score minus 16.
Allow gaps g of 1–6 steps within 60g + 110 m and deduct
3(g−1) + distance/(100g). Start anew if no extension improves the
score. After each path set its points and neighbours within 300 m
at those times to −50. Keep chains scoring at least twice the largest
of the best three scores per slide in four independent recorder slides
(NumPy default RNG seed 0, uniform 30–1100 s per recorder modulo 1200).

For each peak refine with a 7 s margin for the second receiver and
lags within .12 s of the grid delay. At 1495 m/s maximize the sum
over pairs of sqrt(1 + sum of Gaussian lag weights) − 1, with one
unit penalty per 20 m beyond depths 20–1600 m. Use Nelder–Mead,
starting depths 300, 700, 1100 m, successively narrowing Gaussian
SD .020, .008, .004 s, simplex offsets 60, 60, 150 m on x, y, z,
400 iterations per stage. Keep the best. Refit from there with even
and odd first-receiver detections separately per window. Require
horizontal disagreement below 60 m. Join parts one to one across
positive gaps by minimizing total horizontal speed, with dummy and
ineligible costs 3 m/s and maximum eligible speed 2.5 m/s.
Long means at least six fixes spanning at least 600 s.

## Test identity before interpreting motion

At each window centre match horizontally to the Toulon samples at
the same second. A match requires exactly one candidate within 150 m
and exactly one reconstructed fix within 150 m of that candidate,
counting **all** retained parts. This is half the chain exclusion
distance. Count absent and ambiguous matches as misses. Require
at least three matches covering at least two thirds of **all** fixes
in each constituent part to one common label per long track and
distinct labels across all three long tracks. Report each part,
including short ones, and every failed join. As controls apply the
same comparison to all 19 joint circular shifts of the Toulon time
by 60 through 1140 s modulo 1200. Also show the count at 75 and
300 m with no shift. A corroborated trio requires all three and more
matched long-track fixes than at **every** nonzero shift.
The shifts measure local ambiguity on moving paths, without assuming
exchangeability. A miss could reflect clock or localization error.

## Can the nearer source predict a step?

Keep this diagnostic independent of the completed chains and Toulon
labels when issuing forecasts. Cut non-overlapping recorder minutes
0–19 first. Apply the same filters and peaks within each minute only,
then use only its central 30 s for the grid and refinement above,
retaining all 25 maxima scoring at least 16 before refinement, with
the same split check. A minute ends well after the 7 s search margin
and recorder correction. Give a source a previous step only if it
has a unique match within 300 m in the previous minute and the
reverse is unique too. That radius allows 180 m of travel at 3 m/s
and 60 m of uncertainty at each end.

At the end of minutes 1 through 18, index from zero, take each such
target B with at least two other moving sources. Choose nearest A
and farthest C among sources with previous steps, excluding B.
Require all three pairwise distances at least 600 m in both minutes.
Break distance ties by earlier grid peak rank. Forecast B's **next**
horizontal 60 s displacement from the last one (persistence), from
the mean of B and A's last steps, and from the mean of B and C's.
The latter controls for shared course and the noise reduction from
averaging two measurements. A and C refer to click locations.
We do not assume B heard either one.

Count all opportunities and missing follow-up. Score where B has
a reciprocal unique next match within 300 m. Report mean horizontal
error in metres, paired wins (strictly smaller than both), and repeat
on the subset with unique, distinct, consistent Toulon labels at
both earlier times for all three and the next time for B, using
the same 150 m rule on the minute fixes. The nearer-source forecast
must beat both baselines on average in both sets, and in each half
of the corroborated set split by issue time at 600 s (first includes
600). Require at least three corroborated cases per half, else
abstain. No tuning, no significance test, no confirmatory budget
spent. A single reused date cannot establish generalization. Recount
the main matches and any forecast comparisons by a separate calculation.

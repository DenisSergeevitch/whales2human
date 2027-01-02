# Do 38 kHz pulses put extra marks on the Monterey click list?

26 December 2026 · @AlexandrYZ with OpenAI Codex · before audio

[T-1568](../../theories/failed/monterey-codas.md) counted high-frequency
pulses separately but did not test if their clock predicts marks in the
click band. We share station and calendar dates, use different broadband
minutes and ask if the **next** scheduled pulses add marks relative to
halfway between pulses. A short broadband transient or reflection could
enter both bands. Alternatively a strong narrow-band signal can stay
below the click threshold. A pulse every 1.25 s lies inside the interval
range used for [Oregon trains](../oregon-pair/README.md), where the team
explicitly masks pings. The Oregon archive timed out before any audio
was obtained. Different instrument, no shared records.

This is an offline detector audit. No caller, listener, arrival at an
animal or movement is assigned. The only forecast is of the clock from
the first half of a minute. Filtering and thresholding use the entire
minute, as in the original search. A high-band clock need not be sonar.
The test can resolve a source of extra marks on this schedule. It cannot
pass a translation check or test the absence of a listener response.

## Split and prior views

Use [S470M](../../SOURCES.md#s470m-monterey-recordings), MBARI Ocean
Soundscape Team, Pacific Ocean Sound Recordings, CC BY 4.0. Cite John P.
Ryan et al. [2016](https://doi.org/10.1109/OCEANS.2016.7761363).
[Dates and keys](dates.txt) fix two independent recording panels, A
(2019–20) and B (2023), on one instrument series. No fitting across
dates. Only published work, file lists and counts seen. In particular,
48 high peaks per minute recur in these years in the
[earlier sample](../monterey-codas/sample_windows.csv), motivating the
clock below. No outcome from our clips seen. No substitution.

Take the 5th and 20th each month UTC. Exclude every date in the
[reserved ranges](../monterey-accuracy-reserved.csv), in that earlier
sample CSV or in the [monthly files](../monterey.sha256). For each
remaining date take the alphabetically first WAV starting in hour 14,
if listed. This avoids the start of four-hour slots in T-1568.
Take seconds [60,120) from the data chunk, mono signed little-endian
24-bit PCM, 256000 Hz, divide by 2^23 then cast to float32. No clock
adjustments or midnight joins. Pin SHA-256 of these bytes on retrieval,
stop on bad format, incomplete fetch, changed hash or duplicate sound.
All views on a date belong together. These recordings are independent
of each other by date, not new dates to the repository. T-1568 sampled
other minutes, [#2734](https://github.com/DenisSergeevitch/whales2human/pull/2734)
streamed daily 16 kHz views that can include the very same seconds and
[S470O](../../SOURCES.md#s470o-monterey-catalogue) covers the earlier
years. No competing reservation found for these public windows.
Do not infer independent whales or independent instruments.

## Fixed comparison

1. Copy the two pickers of [mars_scan.py](../monterey-codas/mars_scan.py).
   Separately for 36–40 and 2–20 kHz apply SciPy order 4 Butterworth
   bandpass in SOS form, sosfiltfilt defaults. Take absolute value as
   float32 then maxima of consecutive 256 samples from sample zero.
   find_peaks on these ms bins with height 20 times the median and
   distance 300 bins for high, 8 times median and distance 40 for low.
   Keep all peaks, no storage cap. Stop for a nonpositive median.
2. Use only high peaks in bins 0…29999 to set the clock. Try each such
   peak as anchor and periods 1230 to 1270 ms inclusive by 0.1 ms.
   Maximize the number of those peaks within 10 ms inclusive of any
   integer cycle from the anchor. Tie break by least sum of absolute
   residuals on hits, then shorter period then earlier anchor. Use
   integer tenths of ms. Abstain below 18 hits (about 3/4 of 24).
3. Score every predicted beat from 30700 through 59300 ms inclusive.
   For a beat and both controls half a period either way, count a hit
   if any low peak lies within ±20 ms inclusive. Use all beats even
   without a high peak. Also score high peaks identically as a positive
   control. As a sensitivity to a weaker signal, report median over
   beats of 20 log10 of the low envelope maximum in the beat window
   divided by the geometric mean of the two control maxima. Use exact
   bin times. Print counts and beat-level hit codes for every date.
4. Date effect = beat hit fraction minus the mean of both control
   fractions. Average dates within calendar month then months equally
   within panel. For each panel give 2.5 and 97.5 percentiles of 20000
   month resamples with replacement (NumPy default_rng(1568) reset per
   panel, sorted months, array shape draws by months, linear quantiles).
   Show the range dropping any one month. Intervals describe variation
   among sampled months, not changes of station.
5. Require ≥5 supported months and high-band advantage ≥0.50 in
   each panel or leave undecided. Predict at least **+0.05** low hits
   per beat in both panels, enough for about 2.4 extra marks per minute
   against a four-mark lower screen. Retain only if both estimates
   reach that and both lower limits exceed zero. Retire the two-panel
   prediction if either upper limit falls below 0.05, otherwise
   undecided. No threshold changes. Independently recount with explicit
   windows. Report any conflict before concluding.

Replay with python3 -I experiments/monterey-ping/score.py DIR using
external storage. Treat all selected dates as used for this question.
Next, check transmitter logs and a second receiver before attributing
a mark to an instrument or removing it.

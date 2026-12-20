# Can short reflection delays separate two recent sonar histories?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 2026-12-20

Try [Project CETI’s Click separator example](https://github.com/Project-CETI/Click-separator/tree/8aee41a51bc997fde1e4ffef2fc5c815eab2639a).
Before scoring I found that Clicks_example.wav and Codas.wav in the
[Zenodo release](https://doi.org/10.5281/zenodo.14965260) are the same
85 s mono file at 96 kHz (SHA-256
8b097aaf1a3b674213e5e3e44f4ec9351305e60e0fc79ba5f0de5f2df63f6043).
I inspected documentation, code, format, filenames, hashes and the
available comparison archives. No new waveforms or forecasts examined.
One undated example. It might be a composite, duplicate or test clip.
Do not assign it to a particular paper figure or named whale.

## Check for reuse before treating this as a new recording

Look for exact sample matches on either channel in all 33
[S62R](../SOURCES.md#s62r-remote-codas) WAVs using one second
every ten seconds starting at second 2. Require two matches
at a common offset. Check also for overlap with
[S120](../SOURCES.md#s120-dominica-pulse-intervals) using all
CETI22/23 arrival times grouped by recording. In seconds 1–40
find the recording and integer ms offset giving the most
distinct marked ms within 1 ms of detected strong peaks. Search
all shifts, ties by name then earliest offset. On seconds 41–84
keep that same offset. Require at least 20 matches in each,
a majority of the covered table times in each and a second-half
upper tail ≤.01 against the 200 shifts ±10, 20, …, 1000 ms.
Check matched peaks at finer sample resolution. A failed search
cannot prove independence. Timing alone need not link every mark.

## Separate paths without choosing them for matching pace

[Guadeloupe #188](https://github.com/DenisSergeevitch/whales2human/pull/188)
found reused pulses. Here seek **disjoint** paths using a shorter
echo range. The [CETI program](https://github.com/Project-CETI/Click-separator/blob/8aee41a51bc997fde1e4ffef2fc5c815eab2639a/Click_separator.m)
has defaults of 15 m and 1520 m/s, giving a rough upper limit of
20 ms for a flat surface. Neither is confirmed for this WAV. Write
an independent detector. No MATLAB, model loading or execution of
external analysis code.

- Causal 2–24 kHz fourth-order Butterworth bandpass. Peak in a
  0.25 ms energy bin above 16 times the previous second’s median
  and maximal within ±1 ms. Search lags 3–20 ms for the strongest
  absolute normalized match to the 1 ms around the peak. Keep
  inverted matches ≥.65 with energy ratio .005–1 and margin ≥.05
  against lags more than .25 ms away. Suppress later candidates
  within 1 ms of a used direct or delayed pulse or with the same
  delayed peak. Compare positive matches in the same search and
  inverted matches at 23–40 ms. Changing path, internal pulses
  and other clicks can all mimic surface echoes.
- Use the latest three accepted arrivals within ±.25 ms lag of the
  latest pulse. Require both gaps .3–1.5 s, each within 20% of
  their mean. At B + 50 ms require the latest A ending 100–1000 ms
  before B with no newer mark on that path. Require separate
  direct and delayed pulses across all six, lags ≥1 ms apart
  throughout, and reject constant-offset copies within 5 ms
  across three aligned pairs. No fit. Abort on a B return at or
  before cutoff or no return on that path by B + 2 s. Require
  complete audio coverage. Count each B target once.
- Hypothesis from [#74](../theories/current/hawaii-pace.md).
  Adding a quarter of the difference from B’s last gap toward
  A’s last gap reduces absolute error for B's next interval.
  Compare B last, B mean, reverse and all nonzero rotations of A
  last gaps across cases. Require 1 ms improvement against both
  B baselines, beating reverse, rotation upper tail ≤.05 and
  positive saving separately before and after the midpoint.
  Require more eligible pairs in the inverted range than either
  control and ten distinct B targets per half. Otherwise report
  inadequate separation or a failed rule. A single clip cannot
  establish cross-animal prediction.
- Positive control, inject two trains into the same background
  at 2 and 2.2 s, periods .65 and .72 s, inverted copies at 7
  and 16 ms, amplitude half, seed 188. Check exact lag recovery
  and how many eligible histories recover planted sources.
  Recount decisive cases independently. Replay with a small
  Python program, external pinned files and no hand labeling.

## Before the first overlap score

The duration display rounded to 85.000 s, but the file has an
additional sample exactly at 85 s. The size assertion failed before
detection. Check 8,160,001 samples, then use the 85 complete seconds.

## Implementation detail before path scoring

The peak screen found 1,985 candidates. For suppression within
each detector mode compare direct and inferred reflected samples
to both samples of every earlier accepted pair. Keep the first
candidate chronologically. At the issue time check that A had
no newer mark through B, then take the most recent qualifying A.
On the frozen histories require every cross-pair delay difference
at least 1 ms. Report a counter even if there is no eligible pair.
Keep sample precision for assignment. For the planted test use
1 ms windowed noise pulses
with 20 times the filtered background RMS of the first second.
Make regular scores and planted diagnostics separate. A planted
pulse matches within 0.5 ms at exactly the added echo delay.

## Precision check after matching

No exact S62R windows. Among 276 S120 names the first part picked
CETI23-016 on sheet A (25 February 2023). At −155001 ms 23/23
early and 52/53 later ms matched, versus at most 19 on local shifts.
Only one later match within half a millisecond. The grid method takes
the earliest tied offset. Keep this score. Also check the natural
round value of −155 s against both peaks and maxima of raw absolute
samples within ±2 ms. Count nearby maxima within 0.25 ms. Compare
against all other names at their own best training offsets and
report any ties of the best alignment. This diagnostic can refine
the likely clock. It cannot provide new confirmation using the same
later segment. One release may have supplied the other's marks.

## After path scoring

16 primary histories, 4 positive and 0 long, no qualifying pairs
in any. Inspect why the primary histories lack A. Print B’s three
times, lag estimates and number of regular endings 100–1000 ms
earlier, including stale paths. Check the first unscored second of
the linked WAV and the archive row locators with raw maxima as a
diagnostic only. Do not shift the training or test periods.

# Can a partial reflection account for an apparent short return?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit
for [Joining](../../theories/current/joining-summary.md#next-test).
No new listener or progress check. I saw the earlier papers' counts and
checked names and hashes, not the new outcomes.

[May joining](../../theories/current/may-join.md) (#493, @Takexito)
screened copies on the same 20 and 23 May 2018 encounters, but if a
long row produces a short apparent return through one delayed path, even
two surviving clicks should preserve both lag and changes of spectral
shape more often than unrelated pulses placed on that same schedule.
[Blind tracks](../../theories/failed/blind-gap-tracks.md) (#2895,
@weals-theater) allowed only two leftover marks and required three
matches for its pooled check on earlier tags. Here keep the proposed
assignments and allow **any** skips in A. Test the cost of a wrong
assignment, not the pause or joining rate. Compare [#988](../../theories/current/may-arrival-order.md)
on the reverse direction, [#2524](../../theories/current/second-voice.md)
on shared marks and [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726)
on distortion (April array, different date). [#3554](https://github.com/DenisSergeevitch/whales2human/pull/3554)
warns about common spectral drift. A similar spectrum alone is weak.

## Data and clock

Use Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings),
[May launch exclusions](../../SOURCES.md#s04-may-recordings) as for #33.
Check each XLS against inputs.sha256 and mono 60 kHz FLAC against
may-audio.sha256 in experiments. No training, reservations or new dates.
One group per date, all clips together, including possible repeat animals.

| Day in May 2018 | Tag and Coda numbers, whole clips | Prior use |
| --- | --- | --- |
| 20 | sw140a 2 3 15 16 and sw140b 11 12 13 14 25 | #493, #737 |
| 23 | sw143a 1–7 and 9 | #493, #737 |

Omit b19/21/26 duplicate views, eight b sheets without roles and disputed
b27 and 143a8. Within each clip take first sheet after header, column B
numeric Focal 0 or 1 only, all nonblank marks E onward in seconds, ascending,
nearest sample ties even. Report row and mark census and actual lengths
2 and 3. No IPI, voice, cross-tag clock or attachment inference.
[Faults](../../tools/known-faults.md) include missing faint rows, clipping
and possible level-based roles. No negative from missing sound.

## Forecast conditional on a marked start

For each B start t choose the most recent opposite-role row A starting
in [t−2 s,t) with at least two marks strictly before t. Use either direction,
ties lower worksheet line. At t predict B's **second** mark, conditional
on one listed within 1 s (later or missing is unscored). No audio or row
length available at issue. Compare the last visible A interval to the first
gap of the latest earlier same-B-role row with two marks strictly before t
in the same clip starting within 30 s, ties as above. No history means
abstain. Report also the midpoint of the two guesses (adding A to local
history), absolute errors in ms, hit within 5 ms, and an older-cue placebo
(second latest qualifying A in 30 s, on common support). Delete marks at
and after t and insert at t to check the original features. Flag if any
earlier B row extends to t or later. These are annotated prefixes with
oracle grouping and roles, not a real-time detector. Environment matched
only locally. No evidence B heard A or was stationary.

Main audit set **after** issue: selected A has ≥4 marks, B has 2 or 3,
including overlaps. Also report all selected long A with the first 2
and where possible 3 B marks as truncated probes, never count these
as new short calls. Retain history-free pairs for acoustic checks.
Recompute errors on removing spectral flags, then all timing fits,
then also unresolved shared/poor cases. Give unfiltered and retained
counts, date means and leave-one-date-out, and individual misses.
Hypothesis: masking copies removes a ≥5 ms mean improvement from
adding A on each date (5 ms is the hit radius). Require ≥5 scored
short returns per date before and after, improvement below 5 ms
after removal on both, plus a calibrated flag on each date.
Contrary signs with support fail. Missing support is inconclusive.

## Can one path produce the observations?

For B's k=2,3 compare every increasing k-subsequence of A. Each B−A
delay must be 5–800 ms (7.5–1200 m extra at nominal 1500 m/s, broad
multipath sensitivity, not a local surface claim). Require one straight
line with slope ±0.0125 s/s or less and each residual ≤2 ms. Intersect
all pairwise bounds on slope (lag difference ±4 ms divided by A span).
Repeat with 1 and 4 ms and maximum lag 150 ms separately. Adapted from
#2895, allowing a path-length rate difference up to 18.75 m/s and
pick ambiguity, no channel shift or filter delay. Flag any A/B marks
within 1 ms as shared. A missing earlier direct path, reassignment or
fast changing multipath can defeat this test.

Use raw normalized audio [mark−120,mark+120) samples. Unusable if
out of bounds, absolute peak ≥0.999, zero norm, or another marked
click anywhere on that sheet within 4 ms inclusive. For each usable
pulse, Hann taper, 240-point real FFT, log magnitude in bins 8–80
(2–20 kHz), floor at 1% of its band maximum (zero band unusable).
Subtract each pulse's band mean. For matched pulses take B minus A
spectra and subtract the across-pulse mean at each bin, to cancel
a common path filter. Flag if RMS residual ≤0.35 natural log units
(about 3 dB) on **any** usable timing fit. Report timing even for
unusable audio, competing fits and best RMS. For strict deletion
also drop any shared pair or any unusable mark in A or tested B prefix.

## Attempt to fool the screen

For each ≥4 row with usable first four pulses, plant indices 1,3
and 1,3,4 (one-based) 60 ms later plus 0.006 times elapsed from
first, rounded to samples. Compare to all subsequences as above.
These are known-cut synthetic windows, no peak detection. Use both
plain and polarity-reversed with a second component 0.7 times the
original delayed 18 samples (zero fill, same sign as reversed primary).
Add each at RMS 3 times local background, from the 240 samples
centered 10 ms before the source mark. Skip if background window
incomplete, silent, clipped or within 4 ms of any mark by center.
Scale each mixture to peak 0.5. Hard negatives substitute the same
indices of the nearest other qualifying row of the same role ≥5 s
away in the same clip (absolute onset difference, ties lower line),
also nearest same-tag different clip by number distance then lower
clip then lower line. Require nonoverlapping source spans in one clip.
Keep target schedule, background and processing identical. Report
each paired panel separately, retain repeats, count distinct donors.
These disjoint episodes are controls, not independent animals.
Require ≥10 paired trials per date, ≥80% recovery and ≤10% false flags
in each panel and distortion per k for use as a discriminator.
Otherwise retire that screen for inference even if removals look helpful.
Two reused days permit only descriptive stress tests (best one-sided
sign probability 1/4, one day 1/2). No absent response claim.

Replay with python -I experiments/short-path/audit.py PATH_TO_S04.
Independently recount from sheets and check feasible lags without
the slope intersection. Report uncertainty from losing either date.

### Coding note, 27 December, before scoring

A midpoint is the arithmetic mean without rounding. The older placebo
also uses the midpoint with B history. Require a second mark strictly
after t. Check shared marks over the entire A and B rows. The narrow
lag sensitivity leaves error at 2 ms. Use the same rule for all
synthetic trials, without screening planted arrivals for collisions
or clipping after normalization. A donor must also have the three
usable background windows (indices 1,3,4) as must every target, so
both k panels share the same targets. Use −x−0.7 delayed x, take RMS
after distortion and use the target's own background for both labels.
Conditional forecast errors are descriptive also for all eligible
starts regardless of A length. Each date stands alone. No pooling
to pass a gate.

### After the first score, 27 December

The two eligible threes have no full fit, one passes at two marks.
All four flagged prefixes lose the fit on click three. Preserve those
scores. Could selection of the latest A have hidden a fit? For every
three-mark B (including the unscored row) search every ≥4 opposite
row on the same sheet with an earlier onset, dropping both the 2 s
and the two-visible condition, keeping the 5–800 ms and drift rule.
Also check the forecast if only marks strictly before t−2 ms are
available (same 2 and 30 s lookbacks from t), and exclude active
cases separately. These are exploratory checks, no new decision.

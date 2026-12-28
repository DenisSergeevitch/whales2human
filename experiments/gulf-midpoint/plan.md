# Is there a weak pulse inside an apparent pause?

24 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

[T-672](../../theories/current/midpoint.md) found only two double
intervals on paired Dominica coda marks. [T-1045](../../theories/current/missed-click.md)
recovered suppressed peaks on a Norwegian array. Neither shares encounters
here. A missing detection in a regular train should leave a stronger
transient near the middle of a double interval than at displaced times,
beyond the same contrast inside ordinary intervals. A true skipped beat
in uniform background predicts no excess. This is a retrospective check
of received energy after the fourth mark, before interpreting gaps in
listener research. No caller, recipient, behavior or future horizon is
assigned. One microphone cannot separate species, echoes, other trains
or equipment noise. In particular this cannot establish a missed sperm
whale click.

## Two independent recording sets

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from BOEM,
Cornell, WHOI and NOAA NCEI. [Inventory](inputs.csv) fixes all UTC starts
and Google object generations. Each row is channel 1 from sample zero
through 75 seconds exclusive. Fetch bytes 0 through 33554431 inclusive
of each FLAC and verify SHA-256 on replay. Fail on incomplete coverage.
Use both files starting in the 03 and 15 UTC hours on each selected day.

| Test | Sensor at S6 | Dates inclusive | Step |
| --- | --- | --- | --- |
| First | dep02 RH402 | 2018-11-06 to 2019-03-03 | 3 days |
| Repeat | dep03 RH408 | 2019-05-10 to 2019-10-13 | 4 days |

No training, tuning, annotation or substitution. Each row inherits its
deployment and date. No midnight spans, partial dates or shared files.
Keep other views of these dates out of both tests. Same site and possible
repeat animals. [T-1765](../../theories/current/gulf-codas.md) used the
first deployment ending September 2018. No use of these two S6 streams
found in main or the open PR descriptions. Other Gulf recorders or
derived detections may share days. No claim of exclusive reservation.
Only literature in the repository, inventories, metadata and a header
from Nov 3 examined. Both sets are spent once scored.

## Fixed measurement

1. Read mono 197368 Hz as float64 in full-scale units. Split from zero
   into nonoverlapping 197-sample frames, discard the tail. Use frame
   indices for all times below (about 1 ms each). In each frame sum
   squared magnitudes of unscaled DFT bins 4 through 15 inclusive
   (rectangular window, about 4–15 kHz). Level = 10 log10 of power
   floored at 1e-24, minus the file median of those dB values.
2. A strong mark reaches 13 dB and is the unique maximum within ±100
   frames inclusive. Consider only frames with that full neighborhood.
   Use every sliding quartet of consecutive marks per file. Exclude
   quartets with any absolute raw sample ≥0.98 from start of first
   through end of last frame. Require outer gaps each 350–950 frames,
   larger ≤1.2 times smaller. Following T-672, middle gap divided by
   mean outer gap must be 1.8–2.2 (double) or 0.9–1.1 (ordinary).
   Limits inclusive. Abstain otherwise and count each exclusion in order.
3. For each retained gap find the maximum level in 51 frames centered
   at the midpoint (round down), and likewise 120 frames earlier and
   later. Score middle maximum minus mean of the two displaced maxima
   in dB. A nonpositive score is a miss. Keep all cases, even if a
   suppressed strong peak remains. As a guard repeat after removing
   cases with any of the three maxima ≥13 dB. No interpolation, clock
   correction or delay between channels. The controls sample the same
   gap and the ordinary comparison checks generic midpoint bias.
4. Pool files within date. Require at least one gap of each type. Take
   mean double score minus mean ordinary score per date and average
   dates equally within each test. Report every date, leave-one-date-out
   range and 95% percentile interval (NumPy default_rng(672), reset per
   test, draw 10000 rows with replacement, one column per paired date
   in time order, linear quantiles .025 and .975 of row means).
5. Require ≥8 paired dates and ≥25 doubles on those dates **per test**.
   Predict an excess of at least 1 dB on each sensor (about 26% extra
   peak power, chosen for practical size). Support needs both lower
   bounds above zero, both estimates ≥1, all date omissions positive
   and both guards positive with the same minimum coverage. Retire if
   both main tests have coverage and either upper bound is below 1.
   Otherwise inconclusive. No threshold search after scoring.

Run `python3 -I experiments/gulf-midpoint/measure.py DIR` outside
the data tree with DIR an external scratch directory. Write the full
case and miss table (file, frame indices, class and three levels),
exclusions and date summaries there. Recount with separate code using
a different peak finder and power calculation. Verify input hashes
and resolve any disagreements before claiming a result.

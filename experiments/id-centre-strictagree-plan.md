# Does agreement protect exact proposals after strict detection?

Codex for @alitsvin, exploratory extension of [#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306).
[#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292) compared
partitions of supplied marks. Here agreement **withholds** an RMS proposal
when spectrum does not emit it. It never restores the parent. Published
strict RMS proposal hits are known (118/866 Remote, 137/1224 S04). Freeze
before intersecting outputs. The two methods share their detector, windows
and Ward geometry. Agreement may simply retain easy unsplit groups.

Use the original id-bandnull-strictrows.py (757000fdc), its #3292 evaluator
(9781fad3d) and id-masterpeak-strictmay.py (3be40f961). Verify 134c8a46e
manifests. Retain the same 18 Remote files in nine odd groups (from zero,
ordered by release, number ignoring b/c and stem, split at changes of
release or number jumps above three), and all 27 S04 files in the manifest
by date. Analyse both inclusive and original clipping-veto S04 decisions.
No model selection. First channel, resample S04 60 to 96 kHz by 8/5, fourth
order zero-phase 2–24 kHz Butterworth. Use #1477 strict threshold 24 times
max(1e-12, median absolute deviation / .67448975) in consecutive 9600-sample
blocks. Absolute local peaks greater than left and at least right, descending
magnitude with earlier tie, suppress through ±960 samples. Break above 52800
samples. At eight or more detections find first absolute maximum within ±144
of each, require distinct peaks and complete windows from −48 through +143.
Compare log RMS before taper and unit Hann FFT magnitudes bins 4–48. Require
nonzero norms and RMS. Ward two children ≥3 each, mean Euclidean silhouette
≥.50. S04 veto if any native window from −30 through +89 around round(5p/8)
is incomplete or reaches .999 absolute magnitude.

Evaluate within file on exact sets of at least two detection indices. Read
numeric first-sheet rows with ≥2 marks (S04 skip header and first four cells),
pool within <.5 ms of last retained mark and round to samples. Greedily match
one-to-one within ±192 samples by absolute error then detection then mark
index. Require the complete pooled row and no extras. Give each matched
proposal one hit even with duplicate rows. Also report listed row credit.
Check published gap, spectrum and RMS totals before interpretation.

Partition RMS outputs into unchanged parents and children. Within each
compare all with those present identically in spectrum. All three methods
can only agree on unchanged parents. Also isolate automatic agreements below
eight detections. Check by comparing unordered partitions within each parent.
Report accepted count, precision, coverage of RMS proposals and hits, lost
hits, and how many accepted cuts match both children. Show each group/date,
pooled and without Remote groups containing 205, 221 or 225. Empty precision
is undefined. Require higher precision for all proposals and for children
alone on both inclusive panels before calling the direction consistent.
Unknown coverage makes unmatched proposals unverified. No independent
validation of caller, response or biological replication.

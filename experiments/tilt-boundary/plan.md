# Within a series or just nearer in time?

Exploratory, @bojlahg with Codex. No test dates reserved. The closest result
is [T-3208](../../theories/current/stereo-tilt-locality.md), a 0.636 dB
advantage with an older rival on the same S07 sw061b recordings. Test a
different explanation by **forcing the other coda to be nearer**. Reuse
the same 2015-03-02 S07/S19A material, 20/23 May 2018 S04 and Remote S62R
(CETI22/23). The latter two were already measured for a local follow-up
to #187/#409. There the between-coda control could be 15 s older. The
timing-only inventory here saw at most 10 May and 16 Remote disjoint
same-role boundaries with a bracketing lag within 25%, before quality cuts.
No new data sought via #1062. This retrospective audit can separate lag
ordering from coda membership in a recording. It cannot pass a listener
stage, establish source identity or show deliberate modulation.

## Two comparisons

1. **Interleaved.** In a file take consecutive marks p,q of one coda,
   50–1000 ms apart inclusive. Compare absolute error predicting q's
   tilt from p with error using a different coda's click r strictly between
   them and at least 25 ms from each. Select the latest qualifying r,
   tie by smaller sheet line then click number. The alternative is always
   more recent. Use only usable p,r,q. Try again requiring p and r levels
   within 3 dB, then within the same file with the temporal direction
   reversed (predict p, select earliest r, match q's level). Repeat
   with a single interloper in the interval, excluding any additional
   marked click strictly between p,q including unusable marks.
   No search across files or recording chunks. For S07 require all three
   marks to lie in the same exact-overlap component of T-3208 with
   distinct coordinates. Use component frame time. Two channels observe
   one event. Check each channel alone and the signed interchannel
   difference as defined below. These are retrospective errors after
   seeing q. Nothing is predicted about a whale or an unseen annotation.
2. **Separate series.** Order codas by onset then line in a file. Take
   consecutive nonoverlapping A,B with gap >=25 ms, no earlier series
   ending at or after A's start or third starting at or before B's end.
   Take a target in either series between a donor from its own series
   and another from the other. Require 25–1500 ms to the other donor
   and 1 to 1.25 times as long to its own. Use the smallest ratio per
   boundary, ties by shorter other lag then target, own, other time
   then row and ordinal. Require the same S07 component as above.
   Compare groups with the same versus different role labels separately
   and keep ambiguous labels separate. Repeat requiring the two donors
   within 3 dB. Do not treat two time directions as replication.

For each target, gain = other absolute tilt error minus own absolute
error. For interleaving, average within target coda, then within file,
then equally across files. For boundaries average within file then
across files. Report counts, ties, exclusions, file range by resampling
files 10,000 times with replacement (NumPy default_rng 3208, 2.5 and
97.5 percentiles), date summaries and removing the largest file. Count
files as sensitivity units only. Remote dates are incomplete. Treat all
of them as one shared historical archive. No training or fitting.

Retain an exploratory interleaved mono advantage only if both S04 and
S62R have >=20 targets in >=3 files, gain >=0.5 dB and gain stays positive
with level matching and without the largest file. For S07 report the
stereo difference separately against 0.5 dB with the same gates, never
pooling the channels. A failure on the new subset cannot overturn the
original score. For separate series require >=20 same-label boundaries
and >=3 files in each archive before interpreting a same-role gain.
Label smaller groups insufficient. Same-label continuity, changing
angle, source changes and how annotators grouped clicks remain rivals.

## Measurement and split

Use [S04](../../SOURCES.md#s04-may-recordings) launch 27 pairs, hashes
in inputs.sha256 and may-audio.sha256. Use sw140b and sw143a. Hold sw140a
out for a sensitivity replacing sw140b. Flag both views on 20 May with
equal counts and all corresponding gaps differing by strictly less than
2 ms. Exclude flagged codas as targets and donors. For
[S62R](../../SOURCES.md#s62r-remote-codas) use all 33 original Remote
pairs in paired-opening.sha256. First sheet, times in seconds from file
start, first row included except S04 header. S04 columns five onward,
Remote all nonempty cells. Remove identical time vectors after the first.
Keep all other marks as collision guards, even with unknown role.

For S04/S62R channel one take the largest absolute sample from −2 to
+4 ms inclusive around each marked center (round times to nearest sample,
ties even). Reject marks closer than 40 ms to start or 20 ms to end.
Reject any other listed center within 15 ms of that mark or of the
background center 32 ms earlier. Subtract window mean and use a symmetric
8 ms Hann from −1 to +7 ms relative to peak (right open) and the same
window 32 ms earlier. Reject either raw window at or above 0.9999 of
full scale in magnitude. Zero-pad to 10 ms, sum squared FFT magnitudes
over 1–17.5 and 18–26.5 kHz inclusive. Require positive background power
and signal at least 4 times background in each band. Tilt is 10 log10 of
high/low, level 10 log10 of summed signal band powers. No path calibration.

May roles use known Focal bits only. Remote roles use spacing from
[T-1056](../remote-shortage-plan.md) with local filtering. For each
mark with ±20 ms available, average channels, fourth-order 2–24 kHz
Butterworth SOS forward-backward, absolute maximum −2 to +4 ms. Use
absolute Hilbert envelope −0.5 through +8 ms inclusive around it,
subtract median, normalize autocorrelation by lag zero, omit zero power.
Mean curves for >=4 clicks. Select highest local maximum at 1.8–5 ms
inclusive (ceil to floor samples), first on ties, parabolic refinement
using neighbors, none if absent. Require >=60% of individual discrete
maxima within 0.05 ms of estimate. Same if both reliable within 0.05 ms,
different at >=0.10 ms, otherwise unknown. These labels cannot verify a
caller. Test label dependence, never infer who responded.

For [S07](../../SOURCES.md#s07-wham-clips) use the pinned
[T-3208 plan](../recheck-s07-interchannel-spectral-tilt-locality/plan.md)
and its reader, overlap, canonical and measurement rules unchanged.
[S19A](../../SOURCES.md#s19a-retagged-deployment) lines 2–219 in first
REC order then numeric Whale and line correspond to S07 clips 1204–1422
excluding 1390. Verify all 219 hashes plus the CSV. Origin TsTo−0.5 s.
Use complete marks at cumulative intervals, rounded at 120 kHz. Require
consistent unique exact PCM matches >=1200 frames within ±600 frames of
nominal shifts for shared components. Mask unresolved overlaps touching
the −1320 to +360 frame guard. Collapse transitive duplicate centers
within 240 frames to smallest line and ordinal. Reject other marks in
the same REC within 3 ms of the mark or its control 10 ms earlier,
including remaining deployment rows. Center 240-frame mean-removed
Hann windows on mark and control, exclude edges and |PCM| >=32735.
Use 4–12 and 16–30 kHz inclusive FFT power, 4 times positive background
in all four cells. Tilt is channel 2 minus channel 1 log ratio in dB.
Level sums power in all four cells before 10 log10. Role is Focal.
For mono channel scores retain these exact same marks and levels.

Independently reconstruct selected comparisons and power differences.
Keep private case tables with reasons and source locators. Run the
measurement and check under experiments/tilt-boundary from the project
root. Preserve failed conditions and later revisions.

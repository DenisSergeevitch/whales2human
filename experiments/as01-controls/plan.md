# Does the flagged band stand out on other AS01 dates?

2 January 2027 · T-5718 · @ignatnikitenko with OpenAI Codex

[The pilot](../samoa-onms-intake/results.md) saw a negative contrast in
23/24 first minutes. A curved reef spectrum could give negative contrasts
elsewhere too. I predict a deeper dip at the flagged frequency than at
**every** translated control in most new minutes of each deployment.
This tests frequency specificity for screening this recorder. Even a pass
cannot distinguish directivity from a persistent feature of the reef.
No animal, caller, recipient, behavioral horizon or progress check applies.

I saw the pilot results and checked two pilot headers only. Use both
[S5718A](../../SOURCES.md#s5718a-noaa-onms-american-samoa-as01)
deployments of unit 6600. For each row of the [pilot manifest](../samoa-onms-intake/manifest.csv)
(SHA-256 037c5929ef9878ad4e824b4fdb05828dad751abf7f1a2d77dde9c284bf263411),
take the **next UTC date**, choosing the FLAC in that same audio directory
starting closest to the original time of day (absolute seconds, earlier
then lexicographic first on ties). Parse ONMS_AS01_6600_YYYYMMDD_HHMMSS
or 6600.YYMMDDHHMMSS in UTC with zero offset. No dates shared with the
pilot. Group all same-day views including possible SPIPAN200 offshore
overlap. No fitting, no independence or encounter claim. Exclude ambiguous
dates, missing files, failed ranges, wrong formats and short decodes
without substitution. Any missing minute makes the verdict inconclusive.

Fetch bytes 0–8388607 of each pinned generation. Decode the first 60 s
of mono 48 kHz 16-bit FLAC, scale signed samples by 1/32768.
Repeat [pilot rule 7](../samoa-onms-intake/plan.md) on 120 frames of
4096 samples starting at 24000 m for m=0 through 119. Subtract each
frame mean, multiply by 0.5 minus 0.5 cos(2πi/4096) at zero-based i.
Average squared unnormalized DFT magnitudes across frames and multiply
by 2/(1536 × 48000) for interior bins. Convert each band's mean power
to 10 log10 after flooring at 1e-24. From bins 210–319 subtract the
average of the two dB levels at 154–209 and 320–375 (inclusive).
Translate all three bands together by −128 and +128 bins (nearby
nonoverlapping centers) and +222, +444 and +666 (disjoint full
templates relative to target, extending into the click band).

For each date report the target minus the smallest control in dB.
A win needs both target and difference strictly negative before rounding.
Require at least 7/12 wins **in each year**, otherwise fail. Report
year medians and ranges of win fractions deleting any one date. Also
compare the disjoint templates alone to expose shared-flank effects.
Verify winners independently from band powers. Replay with
`python3 -I experiments/as01-controls/check.py` on the derived table
or add `--live` to rebuild it from the archive.

# Can the order of the clips locate the missing March recordings?

T-789 · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

We have seen the [local run of 24 crop lengths](../theories/current/quietjoin.md#which-clips-share-a-recording),
the two positive controls on 2 March 2015 and all earlier timing,
power and relative-offset failures. An isolated file can have the
right length for many different calls. If consecutive S07 files were
cut in S01 catalogue order, runs of lengths should instead identify
which dates the numbering could represent, even in isolated clips.
A programme that used the wrong clock or sound can preserve those
lengths. This tests how clips were selected, without assigning a
signal or inferring a listener.

Before scanning all file numbers, use every pinned S07 WAV and every
positive duration with two or more marks in S01 DominicaCodas.csv.
Allow two native frames from the listed duration plus one second.
Find maximal runs of five or more consecutive WAV numbers matching
consecutive codaNUM2018 values on one date at one sample rate. Contrast
decreasing catalogue numbers under otherwise identical rules. For
each clip count all qualifying catalogue numbers across both directions.
Distinguish unique, ambiguous and unplaced files, with a separate
count at 48 kHz. Count March 31 matches before and after the run rule,
including either tag's S19A coda numbers in the nine disputed overlaps.
Report the proposed dates for the four files from the two near matches
on starts in the last test and for 493 and 494. Check long runs by
leaving out the middle file of each five-file window and predicting
its length from matching flanks. Recount the runs independently.

A March lead needs a unique placement, forward or reversed. No such
placement fails this route if both control clips 1258 and 1260 have
the correct unique assignments to 4985 and 4987. Otherwise the
comparison is inconclusive. A contiguous run is a single piece of
catalogue evidence. Unknown margins, omissions, edits or reordering
can hide a source. No effect on the original timing results.

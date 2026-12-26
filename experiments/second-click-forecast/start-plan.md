# Is the apparent start gain stable?

25 December 2026 · post-score challenge. [The decomposition](leverage.txt)
after removing sub-ms gaps in complete S19A rows gave +0.01173 bits for R
while the joint forecast still failed. The raw R gain was negative. We also
saw two forecasts and no listed starts on 134a, a large group contribution.
This diagnostic can only **challenge** the start gain. It cannot rescue
the original prediction.

1. Compare the original and the all-collapsed input. For R give each group
   equal weight, then each row equal weight. Show the result without each
   group, refitting. Also use the IDN split. Count unlisted outcomes where
   a later start of either role in the same REC and Bout at or beyond d+10
   is present. As a selection diagnostic score the fixed R forecasts on all
   issues with this follow-up. Blanks do not count as a known role.
   Keep the full denominators for the actual test.
2. Freeze two pairs of acoustic R models, baseline and plus z, trained once
   on all 287 original or all 287 collapsed issues with motion columns
   removed. No new fitting in May. Show the training-panel grouped gains
   without motion for reference.
3. Apply each pair to [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky
   et al., DSWP, 20 and 23 May 2018. Both dates used previously, including
   [#2895](https://github.com/DenisSergeevitch/whales2human/pull/2895).
   Check the 27 launch sheets in [inputs.sha256](../inputs.sha256).
   First sheet only. After header require every column B value numeric
   0 (A) or 1 (B). Omit disputed sw140b_Coda_27 and sw143a_Coda_8.
   For those 17 clips check corresponding [FLAC hashes](../may-audio.sha256)
   and take length in seconds from frames/sample rate. No hearing inference.
   Keep one independent clock per sheet and one block per clip.
   Use nonblank times in columns E onward in seconds, in order. As in the
   [primary plan](plan.md) stop before the first gap outside (0,1], use
   decimal differences of stringified times for c and the logged pace,
   keep the listed timestamps for deadlines. Order starts by time then
   sheet row, header 1. Require s≥11.5 and d+12≤clip length. Omit sensor,
   fault and attachment screens. Bound all past windows at clip start.
   Apply the same opening, collision, prior, lock, input and R rules as
   in the main analysis (including all outcomes with no listed start).
   No gap collapse on May sheets. Give scores by date and their equal mean,
   and after dropping each scored sheet in turn. With fewer than two dates
   report coverage only. The recordings are selected clips and role labels
   with different coverage. Require positive R on both dates under both
   training versions, sign stability on deletions and both weightings at
   home before considering a follow-up. No biological confirmation here.

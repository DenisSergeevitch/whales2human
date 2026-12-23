# T-NEW · An open table of codas off Hawaii: format and quality checks

@yesetsissenov with Claude Code (Claude Opus 5.6) · 22 December 2026 · written before any picture was judged · for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)

**What this is.** A data contribution. It tests no claim about whales, and nothing here counts how one whale's codas relate to another whale's clicks.

## What exists

- [T-1090](../theories/failed/distant-groups.md) published [runs of clicks with directions](far-groups-codas.csv) for one encounter (19 July 2017), and [T-1171](../theories/current/side-by-side.md) the click times of four more. #1437 (open) has 1,052 starts of calls from the same encounters.
- NOAA's workbook lists when sperm whales were heard, not their codas. We found no published table of codas from this survey.
- New here: one format for all encounters, flags, minutes of coverage with noise and turns, and a measured error rate. Later, the 2017 detections nobody has tabulated.

## Format

[hawaii_codas.py](hawaii_codas.py) runs T-1090's detector, unchanged, and writes two tables. The first eight measured columns of the coda table are those of T-1090, with the same meaning and the same zero of time (midnight UTC of the encounter's date).

Flags: `loose` (more than 8 other clicks from there in the 10 s before, so perhaps part of a click train), `endfire` (within 0.4 ms of straight ahead or astern, where ship noise arrives and angles are poor), `echo` (every second click follows at one steady lag), `edge` (within 10 s of a gap in the recording), `turning` (the array turns by 6° or more per minute: the angle is doubtful, the coda is not).

## Checks, on the five development encounters only

16, 18–19 and 31 July, 1 August, 18 September and 28 October 2017.

1. **What is missed.** Codas hidden in every second minute, two ways. *Made*: T-1090's method, one perfect click copied to all hydrophones, 9–22 dB. *Real*: loud codas of the same encounter (20 dB or more), cut out separately on each hydrophone and added elsewhere at 6–24 dB. The second keeps the distortions of the real path, but only of codas the finder once found. Reported by loudness and by the number of directions with five or more clicks in that minute. That number stands for clicking whales. It is not a count of whales.
2. **What is wrongly listed.** 280 pictures in random order: 140 rows of kind coda, 35 from each of four groups (many or few clicking whales, with or without a flag other than `turning`), 100 near misses (35 near clicks, 25 three, 15 long, 15 slow, 10 bursts; at most 4 s), 20 codas hidden by us and 20 random empty places. Two fresh agents judge each picture alone, by the [written rule](hawaii-codas-judge-rule.md). They see no verdict, no class list and no counts per class. "Many" is detections 53, 121, 291, 264 and 266. "Few" is 58 to 63, 123 and 287.
3. **What is missed in nature.** The same judges list the codas in 40 windows of ten seconds without marks, within five minutes of a listed coda.
4. **Direction.** Difference between the true and the measured delay for hidden codas, and, for real ones, the spread of clicks within a coda. The finder only joins clicks within 0.12 ms, so the second is a lower limit.
5. **Echo doubles.** Pairs of rows with the same gaps (each click within 1.5 ms) 25 ms to 1.5 s apart, against pairs 5 to 60 s apart.

## Reading

- Correct = both judges say C or B. Doubtful = one does. Shares by group with 95% Wilson limits, and Cohen's kappa for C or B against the rest.
- **A group is called reliable** if at least 80% of its rows are correct and the lower limit is above 65%. Otherwise the card gives its share and warns against using it unseen. If the unflagged rows of "many" fail, the table gets a column that names this group.
- **The judges are trusted** if both accept at least 80% of the hidden codas louder than 12 dB and reject at least 90% of the empty places. Otherwise the precision is reported as unknown.
- Nothing in the finder is tuned on these answers. A better finder would be a new version of the table.
- If fewer than half of the hidden real codas of 12 dB or more come back in minutes with many directions, the card says that a missing row there means nothing.

## Weak points

- One detector made the candidates. Only checks 1 and 3 see what it misses.
- The judges are two agents of one model. They can share an error. No biologist has looked.
- Development encounters are the five richest. The quality elsewhere is assumed, not measured, until checked.
- S08 has no licence tag. We follow the archive's citation request and publish no audio.

## Second round, written after the first sample was scored and before the second was drawn

**The first sample failed the plan's bar.** The judges agree (kappa 0.88), accept 20 of 20 hidden codas and reject 20 of 20 empty places. They accept only 22 of 35 unflagged rows with few whales and 12 of 35 with many. Most wrong rows are noise pulses of the ship, tens of ms long, and pieces of click trains.

So the table gets four measured columns and a grade, chosen by looking at the first sample. That makes it exploratory until the second round.

- `sharp_db`: how far the clicks stand out from the sound a few ms before and after them. `near`: other clicks from within 1 ms of the direction in the 3 s before and after. `delay_sd_ms`: spread of the delay in the coda.
- `likely`: a logistic score of these three, fitted to the first 140 rows. Leaving out one encounter at a time, rows at 0.5 or more were right in 31 of 40 cases.
- The flag `double`: a row with the rhythm of a run that began up to 1.5 s earlier, so probably its echo. There are 10 on the development dates.

**The second sample is the test.** 130 rows nobody has judged: 45 likely ones with many whales, 45 with few, 20 unlikely ones of each, with 10 hidden codas and 10 empty places. Two new agents, the same rule. The weights and the limit of 0.5 stay as they are. `likely` is called reliable for a group if at least 80% of its rows with 0.5 or more are correct and the lower limit is above 65%, as before. Otherwise the card gives the share and says so.

**Hidden real codas are run again.** In the first run the loud codas cut out for hiding included rows that are not codas. Now only rows with `likely` of 0.5 or more are used. The first run gave, at 18–24 dB, 0.76, 0.50 and 0.32 found whole with 0–2, 3–5 and 6 or more directions.

## The full table, to be made after #1415 is scored

1. Add the 45 usable detections of the other dates to `hawaii-codas-encounters.csv`, with a column that says how the hydrophones were matched (measured on their own loud clicks, or taken from other detections of the same array), and their NOAA names and checksums in `hawaii-codas.md5`. The 7 left out are listed with the reason. A minute shared by two detections is kept once.
2. Run the same code. The detector, the flags, the weights of `likely` and the limit of 0.5 do not change.
3. **Judge the new dates too.** Up to 60 rows with `likely` of 0.5 or more and 30 below, at most 10 of one date, in the same way. The same bar applies. If fewer than 30 likely rows exist, the card says that their quality is unknown.
4. Only the quality of single rows is measured. How codas of different whales relate is not computed.

## An error in version 0.1, found and repaired before the third sample was judged

On 28 October a file of 55 s is followed 59 s later by the next. The program took it for a full minute, so its clock ran one second ahead of the file names for the last 50 minutes. The codas were right, but `sharp_db` and `likely` were measured one second off, and the pictures of 31 marked groups and 4 windows showed the wrong second.

- **Repair.** A file that stops early now ends its stretch, and times come from the file names. Clicks of a coda that runs over the end of a file are now measured in both files. Outside those 50 minutes 25 of 2,163 rows change in `sharp_db`, 22 of them also in `likely`. Among the 182 rows of those minutes 65 are now likely.
- **Not changed.** The detector, the flags, the weights of `likely` and its limit. 13 of the 140 rows that the weights were fitted to had wrong values.
- **Scores.** Those pictures are left out of the first two samples. The third sample shows the 16 coda rows among them again, and ten likely rows of those minutes that nobody has judged.

## A count that should not have been run

The score script of version 0.1 counted, for the flag `double`, how often two codas close in time had the same rhythm, also when they came from different directions. For phase 2 we had ruled out any such count on any date. The script was run once on the full table on 22 December 2026 before this was noticed, so the counts were printed for the new dates and seen by the agent that builds the table, after the third sample was drawn and committed. They were used for nothing: no rule, flag, weight or sample changed after it. The count is removed from the script and the card. A later test of answers between whales on these dates should know this.

## Corrections after review, 22 December 2026

The text above is unchanged. All of this was done after the third sample was judged.

- **The third sample is not all new encounters.** Step 3 chose rows by date, and `third_sample()` left out only the five development rows of the encounter table. Detections 41, 42, 43, 51, 285, 292, 293 and 294 continue development encounters by the rule of [#1415](hawaii-coda-effect-detections.csv). Four of them gave 14 of the 60 likely rows (13 real) and one of them 5 of the 30 others (4 real). The planned result by date stays 33 of 60. **The new-encounter test is 20 of 46**, and 5 of 25 below 0.5. The bar is missed either way.
- **The check.** `field_encounter` in the encounter table names the encounter. `check_new()` stops the score if a row called new belongs to a development encounter by that list, or was heard by the same ship less than six hours from one. The sample by date must fail it, and does.
- **The column for "many whales"** that the plan promised if unflagged rows of that group failed (12 of 28 were real) is now in the table: `whales`. It holds the groups of check 2 and is empty for the 45 other detections. No other value changed.

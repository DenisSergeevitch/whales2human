# A quick look before the plan: are there sperm whales at the four recorders?

Written on 29 December 2026, before any sound of these four recorders was opened by us.

**Why.** We want to test versions 3 and 4 of our echo tools and the mended version 4 ([T-4607](../mended-finder/plan.md)) at a place where none of them has been. The place is the diamond of four recorders in the San Nicolas Basin off Southern California, November and December 2007 (`FLIP07` in [SMBARC](../../SOURCES.md#smbarc-mbarc-flip-raw-audio)). [T-1207](../../theories/failed/mbarc-flip-array.md) found no certain sperm whale in 197 seconds of it, and clocks that do not agree. A test needs whales. So we first look where they are, by a rule written down here.

**What is read.** All 4,408 recordings of the four recorders ([files.csv](files.csv)). Of each, four pieces of 2.5 MB, about 11 seconds each, at one, three, five and seven eighths of the file: 2 of 100 seconds.

**The rule.** In a piece we count the clicks that

1. stand 18 dB or more over the noise,
2. have 6 dB more energy from 3 to 16 kHz than from 25 to 60 kHz (a dolphin's or beaked whale's click has not),
3. do not lie in the recorder's own disk noise, .00 to .06 s and 3.10 to 3.56 s after each start of 75 s,
4. come more than 30 ms after the one before.

A piece has a sperm whale if it has 4 such clicks or more, in 4 different seconds or more. A recording has one if one of its pieces has.

**How the rule was made.** On 102 recordings of other Southern California recorders that [T-3412](../../discoveries/dual-viewpoint-ipi.md) had opened: the 42 in which its own look had counted 3 whale clicks or more, and 60 drawn by lot from the rest. Of its 17 recordings with whales (10 clicks or more in the first 30 s) our rule keeps 8. Of the 9 others, 3 have no such click at all in our four pieces and 6 have too few. So the look misses whales that pass in some minutes, and its count is a least count. Of the 25 with 3 to 9 clicks it keeps 3, of the 60 drawn by lot 1. The tables are [known.csv](known.csv) and [known_looked.csv](known_looked.csv). The numbers 4 and 4 were chosen on this sound.

**What the look is not.** It measures no echo, no line and no distance, and no version of our tools is run. Its count is a count of recordings, not of whales.

**What follows.** If the four recorders have at least 20 recording times with a whale at two recorders or more, the plan for the test is written for them, and locked before a whole recording is opened. If they have fewer, we say so and ask which other place takes their turn.

## Outcome, 29 December 2026

All 4,408 recordings could be read. 64 have a sperm whale by the rule: 23, 16, 17 and 8 at the four recorders ([looked.csv](looked.csv), [looked.txt](looked.txt), where the last line was added to the program after the look, to count the overlaps with the fourth recorder, whose recordings start at other times). The last line of looked.txt gives the recording times with a whale at two recorders or more. They are fewer than the 20 asked for above, and seven of them are one evening, 10 November. So the four recorders alone are thin for a test.

# The same look at the single recorders nearby

Written on 29 December 2026 after the outcome above and before the sound of this second list was opened. @Tenischev chose to keep the four recorders and to add the single ones of the same waters: the four can check an echo, the single ones bring more whales.

**What is read.** All deployments of the same collection ([S-MBARC-SOCAL](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california)) and of FLIP07 at 800 m or deeper: 26 deployments at the sites A2, C, D, E, G2, H, M and N, 2005 to 2009. Of each, every fourth recording in the order of time, beginning with the first ([single.csv.gz](single.csv.gz)). Files of another recorder in the folder of `socal29-e` are left out. The pieces and the rule are those from above, nothing is changed.

**What it is for.** It gives a list of recordings with a whale. From it the plan draws the recordings of the test. Recordings that others here have opened as a whole, and those of [known.csv](known.csv), will not be drawn.

# Correction and outcome, 29 December 2026

**The four recorders have no sperm whale that we can be sure of. "64 have a sperm whale by the rule" above is a count of clicks, and the rule was too easy.** It asked for low, loud clicks and not for their rhythm. This is what the clicks are:

- 10 November (21 of the 64 recordings, seven of the 19 recording times): the clicks repeat every 5.00 s, and in the 75 minutes of the practice recordings the differences of arrival at 1N, 2E and 3S stay the same to a few ms (1.29, 1.52 and .23 s). A source that does not move and keeps a clock is no whale. The recorders had just been put out. Whether somebody measured their places that evening we do not know.
- Most other days: clicks at exact quarter, half or whole seconds.
- 27 November, a practice recording, too: rows .158 s apart that swell and fade within half an hour. That looks like a ship.
- [rhythm.py](rhythm.py) looks for a whale's steady but not exact row. It was made after this was seen. It still lets 13 of the 64 pass ([rhythm.txt](rhythm.txt)), among them recordings of the 5 s machine, whose two rows mix. So it is a help and no proof.

**So the four recorders cannot check echoes for us, and [plan-judge.md](plan-judge.md) stops here.** Beside the 13 practice recordings none of their recordings was opened as a whole.

**The single recorders.** Of 11,104 recordings 231 pass the look ([single_looked.csv.gz](single_looked.csv.gz), [single_looked.txt](single_looked.txt)). 121 of them, on 91 days of a recorder, have a row with a whale's rhythm, 62 a row of ten clicks or more ([single_rhythm.csv](single_rhythm.csv), [single_rhythm.txt](single_rhythm.txt)). Most are at the sites E, N, A2 and H. Some of these can be machines, too, and three quarters of the recordings were not looked at.

**A fault of version 4, seen in the rehearsal.** The reading program was tried on two recordings that T-3412 had opened before. In one of them, SOCAL 19-E, 2 November 2007, the recorder ticks 50 times a second, 6 to 8 dB over the noise, and version 4 and the mended version made 944 lines of 21. [no_ticks.py](no_ticks.py) finds such a clock in the faint sounds and takes the ticks off the list. It is a draft, tried on known sound only.

**How it went on (29 December).** The four recorders are left out, their plan ([plan-judge.md](plan-judge.md)) stops there. The test runs at the single recorders, [plan.md](plan.md).

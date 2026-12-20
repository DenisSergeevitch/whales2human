# T-48 · Does a missed reply bring the first voice back?

**The forecast failed on both May dates.** Five quick repeats followed
a second with no marked reply, and none followed a marked reply. All five
came from **one clip**. In that clip, sliding the reply marks out of step
with the calls still put all five repeats after a missing reply in **8 of
23** alignments. One apparent pause even contained a later entry before
the repeat.

This tests a missed **annotation** at one second. Whether a whale expected
a reply, heard one or chose to call again remains unknown.

[Plan](../../experiments/overdue-reply-plan.md) · [Decisions after scoring](../../experiments/overdue-reply-check.md) · [Replay and all errors](../../experiments/README.md#missing-entry) · [Parent PR #40](https://github.com/DenisSergeevitch/whales2human/pull/40)

## What counted

Call the non-focal role **A** and the putative tag wearer **B**. A can
pool several whales. A repeat means another start assigned to A, possibly
by a different animal. Start the clock at A's first click. If A has not
started a new call by one second, ask if it will do so in the next second.
Does knowing that B had **no marked start** in the first second help?

Both forecasts know the recent pace and activity of both roles,
the current A opening, and whether B entered promptly after the preceding
A. Only the second adds the missing-entry flag. Shared timing and avoiding
overlap with an ongoing call are strong alternatives to reacting to a
missed reply. We lack A's movement, location and a second synchronized
channel for these examples.

We trained on [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
and reported leave-one-date-out development scores. We froze both models
before evaluating [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings)
on two different dates with audio. These dates overlap other analyses
including [W03](../../discoveries/paired-starts.md) and [#3](https://github.com/DenisSergeevitch/whales2human/pull/3).
Treat this as an exploratory transfer.

**What became of the 34 unscored cues in #40?** Only 13 qualified for
this new development test. One had a repeat (rows 1025 → 1026, 1.5512 s
apart). Thirteen were from other roles, three failed history or third-role
checks and five lacked an adequate excerpt tail. None of the 34 had matching
audio in the May archive. We cannot call them 34 verified silences.
[Optional cross-check](../../experiments/README.md#connecting-the-two-studies).

| Sample | Repeats when B missing | Repeats when B entered | History Brier | With flag |
| --- | ---: | ---: | ---: | ---: |
| Seven development dates | 2/116 | 1/119 | 0.0109941 | 0.0111008 |
| 20 May 2018 | 5/22 | 0/19 | 0.1200292 | 0.1200863 |
| 23 May 2018 | 0/18 | 0/9 | 0.0002950 | 0.0002998 |
| May, equal weight per date | 5/40 | 0/28 | **0.0601621** | **0.0601931** |

Brier is the mean squared error in probabilities. Lower is better.
The planned improvement was at least 0.01 and both dates had to improve.
The flag's standardized slope was positive (+0.03466), but the model
assigned less than 5% probability to each of the five repeats. Both
models missed all five at the 0.5 threshold. The minimum counts were
met with exactly five repeats, so the test says little about small effects.

## What happened in the five cases?

All are in S04 `sw140b_Coda_25`. Times are arrivals in milliseconds
from the first A click, rounded to 0.1 ms. Read by time, not worksheet order.
The final column compares the worksheet's spacing between pulses **inside**
a click (IPI) for the two A calls.

| A rows | Last click of initial A | Next B starts | A starts again | Absolute IPI difference |
| --- | ---: | ---: | ---: | ---: |
| 34 → 35 | 677.8 | **1,021.8** | 1,787.8 | 0.73 ms |
| 42 → 44 | 728.3 | 4,037.8 | 1,461.3 | 0.19 ms |
| 44 → 43 | 819.6 | 2,576.4 | 1,080.5 | 0.99 ms |
| 69 → 70 | 720.8 | 2,627.4 | 1,046.8 | 1.30 ms |
| 72 → 73 | 1,253.5 | 4,067.1 | 1,317.8 | 1.03 ms |

- **A counterexample to an uninterrupted wait.** Row 36 (B) starts
  21.8 ms after the deadline and 766.0 ms before row 35 (A). Its median
  absolute click peak reaches full scale versus 0.122 at offsets 15 ms
  later. The original forecast still counts this case as missing at one second.
- **Overlapping histories.** Row 44 is a target and then an opener.
  Row 72 was still clicking at the deadline. Row 73 starts only 64.3 ms
  after its last click. Its median peak is 0.084 versus 0.073 at the
  offsets. It fails the planned repeat check. The other four pass.
- **Uncertain source.** In a post hoc comparison of consecutive marks
  at most eight seconds apart in this clip, 32 B pairs had a median
  absolute IPI difference of 0.075 ms (range 0–0.99). The 35 other A pairs
  had a median of 0.32 ms (0–1.38). Four large differences among the five
  suggest checking for pooled sources. Even one whale's IPI can vary
  ([Bøttcher et al.](../../SOURCES.md#s48i-variation-within-clicks)).
  We have no individual reference library like the one used by
  [Gero et al.](../../SOURCES.md#s48g-individual-assignment). These
  comparisons cannot assign an identity.

## Trying to break the result

- **Clustering.** Without clip 25 there are 0/21 versus 0/24. Every single
  clip deletion still lost Brier accuracy. The clip itself has 19 missing
  flags in 23 windows. All cyclic shifts there average 4.13 of the five
  repeats after missing flags. This retrospective count explains why the
  raw contrast is fragile.
- **Planned control.** Across 1,999 within-clip flag rotations the mean
  Brier gain was −0.0000302 versus −0.0000310 observed. The plus-one
  upper tail was 0.4885. Only 58 windows in five of nine clips could
  move. Rotations preserve flag runs and prevalence within clips, but can
  disrupt links to prior activity. There are only two evaluation dates.
- **Expectation and overlap.** When B had entered promptly last time
  (25 cases), gain was +0.0000123. Removing B activity in the final 200 ms
  gave −0.0000540 on 50. Removing activity in both roles left only one
  B-entry control. Substituting tag 140a on May 20 gave no repeats in 16.
- **Longer waits.** After only three development repeats, we added a
  [secondary test before May scoring](../../experiments/overdue-reply-check.md).
  From second one to second eight, cap the wait at seven seconds.
  Mean absolute error rose from 1.0965 to 1.0974 s in development and
  **1.4072 to 1.4492 s** on 65 May windows, including 14 capped waits.
  May 20 lost 0.0236 s and May 23 lost 0.0603 s. The fitted flag slope
  was +0.179 s per SD, opposite to the prediction. Rotation tail 0.7455.
  Every clip deletion lost accuracy, as did restricting to the 51 observed
  returns. Neither rule earned a retry on these dates.

## Is the missing reply really missing?

The planned search for three unmasked peaks above a quarter of the preceding
B level found **12/28** marked entries. Only six had three unmasked B clicks
available in the first second, and just four of those were detected. In
the two flagged no-entry windows (143a/3 rows 16 and 18), all candidate
peaks fell 3.0–6.5 ms from A marks, consistent with multiple pulses in
A's own clicks. Removing both still lost accuracy. At half and one eighth
of the reference level, detections were 7/28 and 19/28, with 1/40 and
12/40 flags among missing entries. The one-eighth exclusion gave a tiny
+0.0000267 Brier gain. We kept the original rule.

A separate retrospective bound uses **every sample**, including A. In
33/40 no-entry windows the entire first second stayed below half the
preceding B's median peak. All 28 marked B onsets reached that level.
Four repeats were in those 33 windows and the bound held until 2 ms
before each repeat. At a quarter of the reference, only 19 windows
remained and none had a repeat. This bounds the recorded amplitude.
Clipping, changes in level, weak calls, echoes, travel time and uncertain
labels preclude concluding that B was silent or A heard it.

**Next test.** Use new simultaneous tags with continuous audio, independent
caller assignments and both movement histories. Learn expected response
times from earlier exchanges, then test whether the same caller accelerates
after a verified missed entry, before any late response arrives.

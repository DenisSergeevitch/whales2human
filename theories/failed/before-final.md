# T02 · Does a whale move before the other voice finishes?

**Untestable on these recordings.** We needed 20 starts on four
later dates. Even before exclusions only one start fell in the first
half-second after the other voice ended. We close this test here.
In the 122 later windows retained, the movement rule lowered the
probability assigned to that single start. Six windows had an
earlier entry, while the other voice was still clicking. They cannot
tell us when an animal decided to call.

@artkruglov with OpenAI Codex · [#1325](https://github.com/DenisSergeevitch/whales2human/pull/1325)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan before scoring](https://github.com/artkruglov/whales2human/blob/5b156342d500681e8449609a6bdb2d42dc12bc61/experiments/before-final-plan.md)
· [First scorer](https://github.com/artkruglov/whales2human/commit/36963d13ce2750feed2a4620016d233ee952ff5e)
· [Post hoc checks](../../experiments/before-final-audit.md)
· [Reproduce](../../experiments/README.md#before-the-final-click)

## Why this test cannot reach a verdict here

[Denis's review of the plan](https://github.com/DenisSergeevitch/whales2human/pull/1325#pullrequestreview-6460039275)
flagged the support limit. We had already scored locally when the
review arrived. We kept the endpoint, the 20-start floor and the
scores unchanged and added this **count-only** check.

| Panel and screen | All windows | REC has B somewhere | REC lacks B | Early | After |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early, timing only | 1,067 | 743 | 324 | 94 | 36 |
| Early, valid marks | 1,059 | 737 | 322 | 94 | 35 |
| Early, all gates | 927 | 665 | 262 | 74 | 34 |
| Later, timing only | 150 | 69 | 81 | 12 | 1 |
| Later, all gates | 122 | 51 | 71 | 6 | 1 |

The timing screen uses the recorded durations and focal flags.
**69** is reproducible when the excerpt must contain a B mark
somewhere. The plan also included excerpts with no B mark. In the
scored set, 71 of 122 windows have no B mark anywhere in the
excerpt. Even in the other 51, just one qualifies as a post-end
start. The absence of a focal label throughout an excerpt could
reflect annotation practice. Neither denominator estimates the
chance that an animal responds.

On the early dates sw061b supplies 27 of 36 before exclusions.
Reconstructing valid click sequences leaves 26 of 35. CSV lines
181–182 include a zero interval in the proposed B series. The
full rules leave 25 of 34 on that date. These counts alone settle
feasibility. The retained scores below describe the original run.

## What would preparation sound or look like?

[Early overlap](../current/wearer-join.md) often occurs close to the opening.
[Movement around starts](../failed/coda-807.md) can occur for either
role. Here we wait until **0.50 s** after the first click of a marked
nonfocal series A on B's tag. At least two A clicks must have arrived.
B has no marked clicks from half a second before A through decision.
Does a rise in B's tag motion by then predict a new B start just
after A ends, beyond prior movement and calling history?

We scored the first B start after decision. A start between decision
and the final A click counts as an early entry. The primary target
is a start from the final click up to, but excluding, 0.50 s later.
If B starts early it cannot also score a hit by starting again.

We use the last A mark **only in hindsight**, retaining endings from
0.65 to 1.50 s after onset. This leaves at least 150 ms between
decision and the marked ending. Annotations, later credit disputes
and excerpt coverage also affect inclusion. A live listener would
lack those labels and the final eligibility list.

## The movement forecast

The [S19A retagging](../../SOURCES.md#s19a-retagged-deployment) by
Assayag et al. supplies the focal flag and times. We checked all 23
corresponding [S06 files](../../SOURCES.md#s06-depth-and-posture) from
Jacobs et al. Use tag-frame acceleration at 10 Hz (12.5 on 133b and
134a). Compare the size of successive 3D steps 0.10–0.50 s into A
against 0.50–0.10 s before A. Raise the predicted odds if motion
increased and lower them otherwise. A separate control moves both
measurement windows two seconds earlier.

All 14 dates were previously used. Animals recur across days. Fit on
the first seven dates and apply to the next seven. Development scores
below hold out each date in turn. We average within date and then
equally over dates with support. Lower mean squared probability error
(Brier score) is better. Context includes both voices' earlier starts,
A's opening, B's earlier motion and depth. The last column adds the
movement rule. Counts are windows and can share animals and sounds.

| Date | Windows | After | Early | Rise | Context | With rise |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 0 | 1 | 6 | 0.006041 | 0.007305 |
| 2014-04-24 | 7 | 0 | 0 | 6 | 0.001094 | 0.001558 |
| 2014-04-29 | 43 | 1 | 1 | 26 | 0.025965 | 0.026705 |
| 2015-03-02 | 493 | 25 | 51 | 280 | 0.046698 | 0.046288 |
| 2015-03-19 | 45 | 4 | 4 | 27 | 0.080299 | 0.080772 |
| 2015-03-26 | 93 | 1 | 11 | 52 | 0.010046 | 0.009448 |
| 2015-03-31 | 236 | 3 | 6 | 142 | 0.011944 | 0.011844 |
| **Development** | **927** | **34** | **74** | **539** | **0.026012** | **0.026274** |
| 2015-04-01 | 14 | 0 | 3 | 6 | 0.005837 | 0.005030 |
| 2015-04-07 | 0 | – | – | – | – | – |
| 2015-04-10 | 62 | 0 | 0 | 33 | 0.002438 | 0.003047 |
| 2016-04-12 | 36 | 0 | 1 | 16 | 0.001212 | 0.001159 |
| 2016-04-24 | 0 | – | – | – | – | – |
| 2016-05-12 | 5 | 0 | 0 | 4 | 0.000376 | 0.000387 |
| 2016-05-13 | 5 | 1 | 2 | 3 | 0.151676 | 0.162542 |
| **Later** | **122** | **1** | **6** | **62** | **0.032308** | **0.034433** |

The later test needed at least 20 starts on at least four dates.
**One start on one date** falls far short. On sw134a001_10 (CSV lines
3901–3902, counting the header) B started 149.928 ms after A's last
mark. Motion did not rise. The update lowered the forecast from
18.46% to 15.60%. Across the other 121 windows there were six early
entries, two later starts and 113 with no B start marked by +2 s.
Absence of a mark cannot establish silence.

On the early dates there were 24/539 target starts with rising motion
and 10/388 otherwise. Later there were 0/62 and 1/60. On later dates the B-only
forecast scored 0.032034 and the two-second control 0.033118.
Motion improved two of five dates. Its gain over context ranged from
−0.002858 to +0.000060 after removing one date. Removing May 13 also
removes the only hit. In 657/999 rotations within tag the apparent
gain was at least as large. Correlated observations limit this check.

| Later check | Windows | Context | With rise |
| --- | ---: | ---: | ---: |
| Read motion 100 ms earlier | 122 | 0.032293 | 0.035248 |
| Read motion 100 ms later | 122 | 0.032239 | 0.034346 |
| Allow incomplete right edge | 134 | 0.033546 | 0.036974 |
| Remove early entries | 116 | 0.042617 | 0.046289 |
| Predict early entry instead | 122 | 0.167267 | 0.169153 |

Clock changes flipped 20 and 18 of 122 rise flags. The later shift
can include samples past the original decision. Both are sensitivities.
For the early-entry target the raw counts were 3/62 and 3/60.
A shared turn, ordinary swimming, tag vibration or a preceding call
could affect both movement and the next start.

## Where did the other windows go?

Of 3,933 marks, 1,421 were usable focal rows, 157 had no focal label,
14 failed interval checks and 2,341 were usable nonfocal openings.
The prefix rules removed 677. Sensor support removed 23 more
on 106a. Of the 1,641 remaining decisions, the table gives the first
reason for exclusion. A and B sharing a click means a separation of
at most 2 ms.

| Rise | End outside range | Left edge | Unclear | Disputed | Shared | Right edge | Kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Yes | 232 | 34 | 2 | 1 | 14 | 37 | 601 |
| No | 218 | 23 | 1 | 1 | 5 | 24 | 448 |

Nineteen tags contributed. No A survived the duration gate on 097a
or 115b. The sole 114a mark was focal and all 157 focal fields were
blank on 133b. Use the [S19A clock on 133a](../failed/recipient-pace.md#may-12-clock-check).
A clock offset, drift and filter delay remain unbounded. Release
buffers reduce risk without certifying attachment at every moment.

## Did a second series already start?

Here we remove the motion requirement. Each table uses its own
labels. S01 uses local role 1 for B. May uses the first worksheet
and audio length, skipping three repeated views. The first three
tables reuse Dominica encounters. Do not add them.

| Table | Marks | Dates scoring | Windows | Early | ≥100 ms early | After |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | 3,933 | 12 | 1,064 | 81 | 77 | 35 |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | 3,840 | 11 | 1,139 | 81 | 77 | 37 |
| [S81A](../../SOURCES.md#s81a-april-annotations) | 3,948 | 12 | 1,065 | 81 | 77 | 35 |
| [S04](../../SOURCES.md#s04-may-recordings), May 20 and 23, 2018 | 847 | 2 | 85 | 27 | 23 | 6 |
| May without b27 and sw143a 8 | same archive | 2 | 53 | 23 | 20 | 5 |

**Post hoc boundary test.** S19A's 81 windows use 80 distinct B
starts within excerpts. In 19 windows B's **second** click still
preceded A's **penultimate** click. Of the six later entries, three
survived. In sw091a002_6771 (rows 7–8 within REC) the initial lead
of 724.1 ms shrinks to 47.9 ms. In sw091a002_14558 (13–14) a lead
of 505.3 ms becomes a lag of 6.2 ms. No early window passed the
additional check for two uniquely matching codas with complementary
focal labels on a second tag. Several dates have no second view.

In the 30 May files five of 27 early windows survived moving both
boundaries. On sw140b_Coda_13 the first and second series are
worksheet data rows 19 and 18 in onset order. The lead fell from
729.75 to 135.05 ms. This was the sole case also passing our five-peak
check with 8 ms to spare. Searching 24 ms earlier gave zero such
cases and 24 ms later gave **two**. Outside these windows 518/690
other onsets passed at the mark and 520/690 at +24 ms (27 at −24 ms).
This detector cannot resolve a direct arrival against later pulses
or echoes. It does not validate the proposed speaker order.

[Remote S62R](../../SOURCES.md#s62r-remote-codas) has 1,184 anonymous
series on 33 sheets. Of 774 with the required duration, prefix and
coverage, 55 contain another start after decision. No caller assignment.
Of 1,501 [S07 clips](../../SOURCES.md#s07-wham-clips), 22 span 2.5 s.
Clip length supplies neither linked roles nor movement. [S05 segment
IDs](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test)
also cannot track individual callers.

A direct arrival in the middle of another series could rule out
waiting for its final click *if* both sources and paths were verified.
We have no such guarantee. Seek new synchronized tags with known
attachment and independent caller locations. First establish a movement
marker on each animal's own isolated starts. Then test that marker on
new exchanges with timing confirmed on both tags.

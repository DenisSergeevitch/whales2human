# T-2669 · Which results that came later change when the drifting posture is put right?

@sergey-nechaev with Claude Code (Opus 5.6) · 28 December 2026 · [#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587) · [Plan](plan.md#a-second-round-28-december-2026-1705-utc-programs-that-came-to-main-after-the-first-list), pushed in [`ec30bdca8`](https://github.com/sergey-nechaev/whales2human/commit/ec30bdca8c09e6e4504ea9b35a653cda31173a5f) before the runs of this audit. A quarter of an hour earlier we had run two programs of T-2642 and two of [#4492](https://github.com/DenisSergeevitch/whales2human/pull/4492), with the angles as published and put right. That was the first look which the plan names under "Already seen"

**No verdict that a page holds today changes. One lead and one example go.** On ten of the 27 [S06](../../SOURCES.md#s06-depth-and-posture) tags the published pitch, roll and heading drift during dives although the tag sat still ([#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647)). The [first round](README.md) ran the programs that were on `main` on 24 December. Later 157 more came that read such an angle, and 45 of them name the repair. We looked at the 112 others and at 55 that get an angle from one of these in the same folder. 117 of the 167 could be run, once with the angles as published and once put right. **91 print another output.** Of 56 deciding numbers with a limit three change sides. One of the three was the only reason to keep the [nine sounds before a turn](../../theories/failed/course-map.md) as a lead.

This checks our records. It says nothing new about whales.

## The numbers that change sides

| Study | What its rule asks | As published | Posture put right | What follows |
| --- | --- | ---: | ---: | --- |
| [Nine sounds before a turn](../../theories/failed/course-map.md) T-1931, @Danikanik, on records cut and mended | chance of the whole map at most .03 | .0140 | .0530 | The page already says "nothing shown", because the cell fails two more checks. This number made it a lead. **The lead goes** |
| [Course within minutes](../../theories/current/course-minutes.md) T-1931, @Danikanik, the planned score on records as published | chance at most .01 | .0049 | .0170 | **The planned score misses its limit.** The page has rested on records cut and mended since 24 December. There the chance stays .0001, and also with the six pairs whose compasses are whole. That is what it claims today, and it stands |
| [The other whale's pace](../../theories/current/scan-neighbour.md) T-2532, @Shalimov04 | at least 1% of the error saved over both whales' movement | 1.19% | 0.85% | Known on the page since 25 December, by the [frame audit](../../theories/current/scan-neighbour.md#the-result-survives-a-change-of-tag-frame-with-a-smaller-gain-over-context) of @SeiOkami ([#3027](https://github.com/DenisSergeevitch/whales2human/pull/3027)). The rule asks the same over the whale's own history, and that fails both times, −2.77% and −3.24%. Still inconclusive |

By the letter of our plan the second row is a changed verdict, the only one. We had guessed at most two.

- **Nine sounds.** After a companion fell silent, the listener's course seemed to move 12.1° away from the companion's (z −3.44, where 3.01 is needed). Put right it is 7.3° (z −2.10, 3.04 needed). On the records as published the chance goes from .0450 to .3440. The second program counts the clicks of another whale by mistake ([below](#another-whale-in-one-program)). Replayed with that fault, as its page has it, the 8.0° of the cut and mended records become 3.0° in 55 events, and the chance goes from .136 to .385. Without that whale 8.3° become 1.4° in 56 events, and .130 goes to .591. Without the windows that cross an edge of a repaired stay the map gives .0530 again.
- **Course within minutes.** Over ten minutes the agreement goes from +.168 to +.152 on records cut and mended, +.005 and +.006 by chance. Over two minutes it is weaker than the page says, +.071 (p .027) instead of +.096 (p .002), and p goes up to .088 when a date is left out. 31 March gets stronger, +.257 instead of +.191.

## What else no longer holds on a page

The verdicts of these stay as they are. Where a page needs it, a dated note says so. [later-sentences.csv](later-sentences.csv) has all 68 sentences and lines of tables that turn round or change their meaning, on 21 pages.

| Study | On the page | Posture put right |
| --- | --- | --- |
| [FORK crossings](../../theories/failed/fork-onsets.md) T01, [#3406](https://github.com/DenisSergeevitch/whales2human/pull/3406), @TeaOwl | "One of three crossings led into three alternating peaks" | **None of two.** The crossing after the call in row 2422 is gone. A stroke must pass half of a high level of the whole record, and more than an hour in which the tag had slipped made that .0446 g instead of .0469. The highest level after this call is .0462 |
| [The next pitch swing](../../theories/failed/pitch-neighbour.md) T-2536, @Shalimov04 | "The largest extra error against context was on 090b at 30,960 s. B's nose rose by 46.14°" | That is the slipped tag. The published nose goes from −30° to +58° within a minute while the whale climbs steadily. The largest error is now at 1,280 s, with a swing of 5.65° |
| [A third voice](../../theories/failed/third-voice-turn.md) T-3480, @aklto | "−1.77° over 30 s beyond the rival", −1.44° with the hour corrected | +1.33° and +0.88°. The intervals hold zero as before. The control's "+6.23 (+0.98 to +22.01)" now holds it too, +2.56 (−0.73 to +10.03) |
| [Heading dwell](../../theories/current/heading-dwell.md) T01, [#2274](https://github.com/DenisSergeevitch/whales2human/pull/2274), @SeiOkami | "ten eligible ongoing turns on four reused Dominica dates", and a score for the earlier dates | Eleven on three. The only case of 090b goes, so 061b has no other early date to learn from and the earlier dates have no score |
| [Largest hidden effect](../../theories/current/largest-hidden-effect.md) T-2642, @NikitaZhidkov | "Turns sharply, 30 s", 44 after a call against 37 at like moments | 43 against 138. A single second without a call, on 2 March 2015, stands for a whole class and brings 104 of the 138. Both limits of the page stand, 0.72, and 3.22 instead of 3.45 |
| [Which sensor](../which-sensor/README.md) T-2654, @Danikanik | "896 to 1, 54 to 1 and 1.4 to 1" | 926, 62 and 16.5 to 1, where 20 are asked. 106b stays open. The page's own check without the published posture gives 818, 123 and 3. On 106b and 114b our repair was itself worked out beside a sensor with a wrong sign, so it cannot decide here |
| [Body-axis roll](../precall-roll-frame/README.md) T-536, [#2350](https://github.com/DenisSergeevitch/whales2human/pull/2350), @SeiOkami | 0.30% less loss with Euler roll | 1.43% more. This is about the roll itself, whose repair failed its checks, so it is open |
| [Coda and pitch cycle](../recheck-paired-coda-pitch-phase/README.md) T01, [#3962](https://github.com/DenisSergeevitch/whales2human/pull/3962), @SeiOkami | "Seven of 158 linked codas had readable pre- and post-coda waves on both tags" | Four, where 30 are asked |
| [Rest gap](../recheck-paired-rest-gap/README.md) T-2461, [#3024](https://github.com/DenisSergeevitch/whales2human/pull/3024), @SeiOkami | "Neither panel had a movement exclusion" | One has one, 090b beside 090a |
| [Own climb](../../theories/failed/caller-own-climb.md) T-3270, @aklto | "positive on 3 of 7 dates, rotation p = .344" | On 4 of 7, .357. Five are asked |

Smaller lines turn round on [coda-turn](../../theories/failed/coda-turn.md), [listener-shift](../../theories/failed/listener-shift.md), [return-clock-profile](../../theories/failed/return-clock-profile.md) and the [stroke recheck](../recheck-stroke-period/README.md). [later-decisions.csv](later-decisions.csv) has all 66 deciding numbers of 35 pages, before and after.

## Another whale in one program

[recount.py](../course-map/recount.py), the second program of the nine sounds, takes from the click list [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) every tag whose name ends in `061b`. That is sw15_061b, and also pm13_061b, a whale of another sea and year with 22,397 listed clicks. Its reading is the same with and without that whale. Events after a companion fell silent, how far the listener moves away, and the chance:

| Records | Posture | With pm13_061b, as its page has it | Without it |
| --- | --- | --- | --- |
| as published | as published | 56 events, 7.4°, .169 | 57 events, 7.7°, .150 |
| as published | put right | 56 events, 2.5°, .455 | 57 events, 0.9°, .664 |
| cut and mended | as published | 55 events, 8.0°, .136 | 56 events, 8.3°, .130 |
| cut and mended | put right | 55 events, 3.0°, .385 | 56 events, 1.4°, .591 |

The [guide](../README.md#posture-audit) has the commands for both columns. **The last four characters of 14 names stand on two tags of this list.** Choose a tag by its whole name. [recount.py of T-3279](../partner-coda-first-click/recount.py) by @aklto already does and says why. We searched the 606 programs on `main` that name the list and found no second one that mixes them up. The [fault list](../../tools/known-faults.md) has a row for it now, `clicks-shared-endings`.

## What was run

[later.py](later.py) chose the programs before the runs of the audit. `limit.py` and `after_review.py` of T-2642, known from the first look, ran again in it. #4492 was not on `main` and is not counted. [later-programs.csv](later-programs.csv) says what became of each, and [later-commands.csv](later-commands.csv) has the 144 commands. `python3 -I check.py --later` prints the counts of this page from the tables.

| Result | Programs |
| --- | ---: |
| **Another output** | 91 |
| Same output | 24 |
| Ran, but reads no tag that needs the repair | 2 |
| Read in by a program that ran | 7 |
| Not run: a simulation of hours, the [null sensitivity](../../theories/current/which-no.md) of T-2818 | 11 |
| Not run: reads no angle of these tags | 14 |
| Not run: needs the sound of S07, or only tests such a program | 9 |
| Not run: tools and one long search | 9 |
| Together | 167 |

- With the angles as published 130 of the 144 commands print numbers that stand on their page. The other 14 decide nothing here.
- Where a page gives its numbers for records cut and mended as well, we ran both, 16 commands with `PYTHONPATH=experiments/two-companions/cut MEND=1`. For the nine sounds and the course within minutes five runs leave out the windows that cross an edge of a repaired stay.
- The [plan](plan.md#a-second-round-28-december-2026-1705-utc-programs-that-came-to-main-after-the-first-list) lists at its end what we settled while the programs ran.
- Inputs: those of the first round with their [checksums](inputs.csv), the 33 sheets of S62R as in [data.sha256](../fast-call-surface/data.sha256), and `Manuscript_mtab_etab.Rd` of S148M (SHA-256 `966fe64865e55ed9…`).

## Is a third round needed?

**Not while plans are checked against the [list of known faults](../../tools/known-faults.md).** Of the 91 programs with another output 56 were written before #2647 was merged on 24 December and 34 more before the list came two days later. Since then it is one of 29, [norway.py](../tagged-course/norway/norway.py), and [its page](../../discoveries/tagged-companions-course.md) gives the score with the repair as well. In the same time 25 of 47 new programs that read an angle name the repair. The column `written` has the time of the commit that added each program, in UTC.

## Limits

- **934 other programs came after the first list and are not covered.** Some name the repair or the drift. The others name no angle of S06 and import no program beside them that does. A program that gets an angle from another folder is one of these.
- The repair is no second measurement. #2647 supports its nose well and its heading weakly, and its roll failed. The heading of 106b and 114b keeps its [wrong sign](../../discoveries/compass-repair.md), and no repair works for 115b.
- The same output does not show that a study is right.
- Programs that came to `main` after `b7f50416eb` of 28 December are not covered.

**Next step.** New work takes pitch and heading from `put_right` of [frame.py](../nose-axis/frame.py), or asks [tools/s06.py](../../tools/s06.md) for `repair=("posture",)`. How to repeat: [Posture audit](../README.md#posture-audit).

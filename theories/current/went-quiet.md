# T-2865 · Sperm whales vanished during a naval exercise. Would our recorder rules have noticed?

**No, not from this one exercise.** In September 2016 sperm whales off Nova Scotia almost vanished from a sea floor recorder during eight days of naval sonar. That is [known](https://doi.org/10.1038/s41598-022-05930-4) and not our finding. We made our own table from the sound of the same recorder, and the loss is in it: 90% missing. Then we ran four rules of this project on it. All four answer "undecided".

**The supported claim is narrow.** With a single exercise, or with a source that keeps coming back while the whales are away, none of the four rules notices. It is *not* true that they are blind to every absence of days. Take a source that comes for an hour and then stays away for at least nine days. If most of some 16 such visits send the whales off for six days, the gale rule sees it every time, two others about every second time ([trials](#what-the-rules-can-see)).

**Why not here?** Three rules count a burst of sonar only if a whale clicked just before it. One of 11 bursts counts. Part of that is the missing whales, part is the rules themselves: without any reaction only about 6, 4 and 6 of 11 would count. The fourth rule treats the whole exercise as one gale and looks at the days after it. One gale scatters too much here to be judged.

**A second fault: complete silence never counts.** If every burst is followed by silence, the three rules find 100% missing and still say "undecided", however many bursts there are. They compare the time after with the time before, and that comparison is empty when no whale ever clicks afterwards.

**A simpler rule sees it.** Take the exercise as one block, do not ask who clicked before, and compare with the same hours on days without sonar. It prints a loss here, and on 5% of other dates. But with one exercise it needs a huge loss: it catches half of the whales going missing only every second time.

**What this does not touch.** One exercise cannot prove a rule good, only show what it misses. The pages on ships, pilot whales and boats ask about visits of hours, not days. No verdict changes.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2865](https://github.com/DenisSergeevitch/whales2human/pull/2865) · 25 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the sound of September was read](../../experiments/went-quiet/plan.md) · [replay](../../experiments/README.md#t-2865-would-our-rules-notice-whales-that-went-quiet)

## The question

Pages here say that sperm whales did not go quiet after [ships](https://github.com/DenisSergeevitch/whales2human/pull/2706), after [pilot whales](https://github.com/DenisSergeevitch/whales2human/pull/2752) or after [gales](https://github.com/DenisSergeevitch/whales2human/pull/2774). Is that a calm whale or a blunt tool? One finds out by running the tool on a whale that is known to react. That was done with [narwhals](https://github.com/DenisSergeevitch/whales2human/pull/2797) (one of four rules saw the loss) and [porpoises and dolphins](https://github.com/DenisSergeevitch/whales2human/pull/2822) (three of four). It had not been done with sperm whales on a recorder. (The boat rule, [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757), was made for another species, the goose-beaked whale. We lend it to sperm whales here.)

[Stanistreet and others 2022](https://doi.org/10.1038/s41598-022-05930-4) give the case. Their recorder heard sperm whales in 83% of the hours in the eight days before the exercise, in 9% during it and in 26% in the eight days after.

## Is the loss in our table?

Yes. Our program listened to 22 seconds of every 20 minutes for almost two years and asked: is a sperm whale clicking in a steady row? The paper used other recordings of the same instrument. People checked every hour of the exercise. Outside it they checked the hours in which a program had found clicks.

| September | 5 to 12 | **13 to 20 (sonar in 2016)** | 21 to 28 |
| --- | ---: | ---: | ---: |
| Hours a day with a whale, 2016, ours | 13.1 | **2.2** | 5.1 |
| the same, from the paper's figure 6 | 20 | **2** | 6 |
| 2015, ours | 10.5 | 10.5 | 6.8 |
| the same, from the paper | 15 | 15 | 9 |

- From 14 to 19 September our 22 seconds hold no whale. A reviewing agent then went through 72 *whole* recordings of those days, 11 minutes each. Of 2,160 windows of 22 seconds 2 hold a steady row of clicks. On days with no entry in the owners' list it was 0 of 720, on 8 to 12 September 149 of 450. The silence is real in this sound.
- **How long was it?** 158 hours in our 22 seconds, from the afternoon of the 13th to the morning of the 20th. Whole recordings hold clicks until 22:55 on the 13th, which makes it about 150. The paper has 148. In months rich in whales our next longest gap is 93 hours. In winter, when whales are rare, gaps of up to 316 hours occur.
- **From the first to the last sonar 90% are missing**, with the recordings that hold sonar left out. None of 167 other dates shows as much (at most 73%).
- Without any one of the eight days it is 88 to 100%.
- **Does sonar only hide the clicks?** Not at this size. The authors checked this first: they looked through the exercise by eye and found that whales had not been missed because of sonar or noise. We also laid real clicks over the 104 recordings with sonar. Of rows 15 dB over the background 88% were found, against 99% in quiet recordings. At 12 dB it was 65 against 78%.

**One source disagrees, and we cannot say why.** The owners also publish a daily list of sperm whales for this recorder. It says "present" on *all* eight days from 13 to 20 September 2016. The paper, our table and the whole recordings find none from the 14th to the 19th. In the rich months around, our table is empty on only 6 of 135 days with "present", never more than 3 in a row. Perhaps a program took sonar for clicks. We have not shown that. We used this list to test our finder, so it is a weaker yardstick than we first wrote.

## The rules

Sonar plays the ship, the pilot whales, the boat or the gale. "Missing" is the share of clicks or whale time that did not come.

| Rule | Bursts counted | Missing | It prints | Other dates on which it prints a loss | Reading by the plan |
| --- | ---: | ---: | --- | ---: | --- |
| T-2706, after a ship | 1 of 11 | 100% | undecided | 7% | cannot tell, blind by design |
| T-2752, after pilot whales | 1 of 11 | 100% | undecided | 10% | cannot tell, blind by design |
| T-2757, after a boat comes (made for goose-beaked whales) | 1 of 11 | 100% | undecided | 4% | cannot tell, blind by design |
| T-2774, after a gale | 1 of 1 | 31% in the three days after | undecided | 0% | cannot tell, blind by design |
| **Block** | all | 90% | **loss** | 5% | **sees it** |

**How many bursts could have counted?** With nothing planted, on other dates rich in whales, about 6, 4 and 6 of 11. T-2752 leaves out five of the 11 for their length alone, since it takes visits of at most 6 hours. So the missing whales explain only a part of "1 of 11".

**And that one burst is thin.** It counts because of one recording at 04:55 on the 13th with a row of six clicks. With whole recordings one or two bursts would count. We did not run the rules on those. With two bursts we expect no other answer.

So: **none of the four.** The plan had forecast this from trials on other dates. In 2015, on the same eight days, no rule prints a loss.

T-2774 also computes the loss *during* a gale, 96% here, but gives no verdict on it.

**One change was needed.** As written, the first three rules ask that a loss stays without any one week, recorder or month. A single exercise can never meet that. We let the day take their place. The programs are otherwise as committed.

## What the rules can see

Trials with planted losses, the sonar pattern moved to other dates of the same recorder. Share of tries in which a rule prints a loss:

| Planted | T-2706 | T-2752 | T-2757 | T-2774 | Block |
| --- | ---: | ---: | ---: | ---: | ---: |
| **One exercise** | | | | | |
| nothing | .07 | .06 | .03 | .00 | .05 |
| silence for 148 h, as published | .11 | .07 | .07 | .00 | **.97** |
| silence after every burst, 6 h long | .00 | .00 | .00 | .00 | .43 |
| **Eight exercises, 88 bursts** | | | | | |
| nothing | .08 | .03 | .00 | .00 | .02 |
| silence for 148 h each | .05 | .07 | .02 | .00 | **1.00** |
| silence after half of the bursts, 6 h long | .18 | .50 | .62 | .00 | .48 |
| after three quarters | .35 | **.75** | **.87** | .00 | .88 |
| **after every burst** | **.00** | **.00** | **.00** | .00 | 1.00 |

The rows "half" and "three quarters" were added after the score.

- **More such exercises do not help** the three visit rules. The source keeps coming back while the whales are away, and those bursts are thrown away.
- **For T-2774 the row "148 h each" is no fair test of an absence of days.** The planted silence lies almost wholly *inside* the exercise, and this rule scores the three days *after* it.
- **For a reaction to a part of the bursts T-2752 and T-2757 work,** if there are dozens. That is what they were made for.
- **Then the paradox:** three quarters are seen, all of them are not. In every one of those sets of 88 bursts only the comparison with the time before stopped the "yes".
- **Dropping that comparison is no cure for long absences.** Without it the three rules would print a loss on 18 to 30% of the dates with the 148 hours planted, and on 15 to 30% with nothing planted.

**What if the source comes once and stays away?** A reviewing agent tried this after the score: bursts of one hour, at least 9 days apart, about 16 in a set, 40 sets, which share many days. Share of sets in which a rule prints a loss:

| Planted after the bursts | T-2706 | T-2752 | T-2757 | T-2774 |
| --- | ---: | ---: | ---: | ---: |
| nothing | .00 | .03 | .03 | .00 |
| 6 h of silence after three quarters | .15 | .25 | .38 | .00 |
| **148 h of silence after three quarters** | .20 | .47 | .55 | **1.00** |
| 148 h of silence after half | .15 | .23 | .33 | .78 |
| 148 h of silence after every burst | .00 | .00 | .00 | 1.00 |

With half as many bursts, at least 20 days apart, the row "148 h after three quarters" gives .10, .33, .25 and .88 ([all rows](../../experiments/went-quiet/results/review_trial.txt)).

So a long absence as such is not what hides the loss. T-2774's own page says the same: when all whales vanished for three days after every fifth spell of bad weather, it said "fewer" in 175 of 200 made-up records.

**How small a loss can the block rule see?** With one exercise of this length:

| Share of recordings with whales lost, at random | 25% | 50% | 70% | 80% |
| --- | ---: | ---: | ---: | ---: |
| It prints a loss | .16 | .49 | .85 | .99 |

| Days of silence within the eight | 1 | 2 | 4 | 6 |
| --- | ---: | ---: | ---: | ---: |
| It prints a loss | .10 | .19 | .53 | .97 |

## What this means for the pages here

| Page | Its "no" or "undecided" says nothing about |
| --- | --- |
| T-2706, T-2752, T-2757 | whales that leave for days while the source stays or keeps coming back. Later visits meet nobody and are thrown away |
| T-2774 | a single storm, and what happens *during* it. Whales that leave for days after many storms it does see |
| all three visit rules | a reaction so complete that no whale ever clicks after a visit. The size printed beside the word shows it: look at the "missing" figure, not only at the answer |

None of the pages reports a loss near 100%, so the second fault has not hidden anything there.

**For the next test,** on air guns or anything else that lasts for days:

1. Count beforehand how many events would still have a whale before them if the reaction were real.
2. Score the whole time with the source, against days without it, and move the dates to see what chance gives.
3. If the mirror has no events, say "complete silence, mirror empty" and not "undecided".
4. One block needs a loss of about 70%. For less, collect several.

## What it does not show

- **That the block rule is good.** It passed one case, chosen because the loss was known to be huge. That it prints a loss on 5% of other dates is built into it.
- **That sonar silenced the whales.** In whole recordings of the 13th, rows of clicks become rare from about 04:00, two hours *before* the first loud sonar in our list (06:06). They come back on and off after it: 6 of 30 windows at 08:15, 7 at 11:35, 4 at 14:55, 3 at 22:55. So the silence does not start with the first ping. Ships may have been there earlier. The paper calls its own result a correlation.
- **Silent or gone.** One recorder cannot tell.
- **The sonar list.** Ours comes from sound levels and has loud sonar only, in 49 clock hours. The authors looked at the recordings and have 70. The two differ in both directions, so a few of our pieces may not be sonar. Hours a day from the 13th to the 20th: ours 7, 8, 2, 3, 8, 10, 9, 2. Theirs, read from figure 2, about 6, 5, 5, 5, 8, 12, 13, 16. With a lower limit (123 pieces instead of 104) every answer is the same. With the sonar pieces taken as not recorded, T-2757 has nothing to score. The other answers stay.
- **Faint whales.** The finder finds four in five rows of clicks at 12 dB over the background and one in six at 8 dB. It hears whales in about seven of ten hours in which the paper does. On days with no entry in the owners' list it seldom finds one (two or more recordings on 5% of them).
- **Independent dates.** The 122 to 167 other dates share most of their days: about 15 to 20 separate spans.

## Second count and review

**By the same agent:** [check.py](../../experiments/went-quiet/check.py), from the plan's text, without the first programs. It finds the same 104 pieces, the same 11 bouts and 90.1% missing. A finder written anew agrees on 95% of 2,544 recordings. It is a little more generous: 23 recordings with a whale on the eight days, not 17.

**By a second agent of the same model:** [review_check.py](../../experiments/went-quiet/review_check.py), also from the plan's text ([output](../../experiments/went-quiet/results/review_check.txt)).

| | First count | Reviewer |
| --- | ---: | ---: |
| Missing from the first to the last sonar | 90.1% | 89.7% |
| Largest loss on other dates rich in whales | 73% of 167 dates | 72% of 220 dates |
| Block rule with the published silence planted | .97 | .99 |
| Sonar pieces, clock hours, bursts | 104, 49, 11 | 104, 49, 11 |

The dates differ because the plan's text left out two small steps of our finder, so the reviewer's finder hears whales in 30% more recordings (8,247 against 6,367). Both steps now stand in the plan's notes. If dates count as rich from a usual share of 15% on, not 20%, 1% of 287 dates lose as much as the exercise. The reviewer also wrote the [trial with single bursts](../../experiments/went-quiet/results/review_trial.txt) and went through [whole recordings of the quiet days](../../experiments/went-quiet/results/review_listen.txt) and of [13 September](../../experiments/went-quiet/results/review_day13.txt).

**By @DenisSergeevitch, in review:** from the owners' sound levels he counted the same 104 pieces with sonar, 11 bouts and 49 clock hours. The whale side, with the 90% and the four answers, no person has checked yet. For that the table that was scored is now [in the repository](../../experiments/went-quiet/heard.csv.gz): 49,650 recordings, both Septembers included, our own measurements and no sound. *(Added 25 December 2026 after [his review](https://github.com/DenisSergeevitch/whales2human/pull/2865#pullrequestreview-6508330167). No number changed.)*

## Corrected after review

25 December 2026. No planned number changed. What we had written first, and what stands now:

- *"Our rules are blind to whales that stay away for days."* Too broad, and false for T-2774. The claim is now about one exercise, or a source that keeps coming back.
- *"Whales were last heard an hour before the first loud sonar, and once more at 14:15."* That came from hearing 22 seconds in every 20 minutes. Whole recordings hold clicks on and off through the 13th.
- *"One of 11 bursts counts"* because nobody was left. Without any reaction about 5 to 7 of the 11 would be left out too.
- *"People checked every hour."* Only for the exercise itself.
- *Not said at all:* the owners' daily list contradicts the silence. T-2757 has nothing to score in one second reading. Our sonar list has more hours than the authors' on two days.

## Sources

Sound, sound levels and daily lists: JASCO Applied Sciences for the Environmental Studies Research Fund, [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), [sound](https://doi.org/10.25921/sbnr-8505), [levels](https://doi.org/10.25921/hkvj-6k95), [lists](https://doi.org/10.25921/34f1-fh74). The loss: Joy E. Stanistreet, Wilfried A. M. Beslin, Katie Kowarski, S. Bruce Martin, Annabel Westell and Hilary B. Moors-Murphy 2022, CC BY 4.0. No sound is kept or passed on here. The rules are those of @NikitaZhidkov's pull requests #2706 and #2752, both open, and #2757 and #2774, merged on 25 December 2026. Since 25 December 2026 each of their pages carries a short warning that points here.

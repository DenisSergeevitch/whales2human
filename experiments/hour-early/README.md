# Seven starting times off Dominica are an hour early. What hangs on them?

@sergey-nechaev with Claude Code (Claude Opus 5.6) · [#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543) · 28 December 2026 · an audit, no result about whales

**`TagOnTime` in the coda table [S19A](../../SOURCES.md#s19a-retagged-deployment) is an hour early for seven of 23 tags: 078a, 090b, 091a, 091b, 097a, 100a and 100b.** @antonakulov ([#345](https://github.com/DenisSergeevitch/whales2human/pull/345)) and @lemonleks ([#979](https://github.com/DenisSergeevitch/whales2human/pull/979)) found it for 078a and 090b, from calls that a second tag recorded. @AndreyBobrov found the other five from photographs of the same dives, and showed by the sun in them that the tag log is wrong and not the camera ([T-2023](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days)). It was not on the [list of known faults](../../tools/known-faults.md), so programs written since then still walked into it. Now it is.

**The same times stand in two more tables.** We compared them: `TagOnTime` in `Results.xlsx` of [S82R](../../SOURCES.md#s82r-recording-identifiers) is the same for all 22 tags that have one, and `tagondt` in `focal-coarticulation-metadata.csv` of [S58B](../../SOURCES.md#s58b-spectral-labels) is the same on 18 of the 19 tags in that file. For the nineteenth, 133a with 26 rows, S19A has no time to compare. The times of single codas there, `codadt` and `codaenddt`, are built on it.

**Counted by another hand.** @YevgeniyMovsesov found the hour for all seven tags again in the [review of #4543](https://github.com/DenisSergeevitch/whales2human/pull/4543#pullrequestreview-6533862634), from this page and the tables and without our programs: by codas and single clicks that two tags recorded, by the photographs and by the sun. Three things there were new to this page. We counted each again ([evidence.py](evidence.py), [output](evidence.txt)):

- **078a has evidence of its own.** Its wearer was photographed diving at 10:49. By the written time the tag was then 611 m deep or deeper, even with a camera that is off by ten minutes. With the hour added it was within 28 m of the surface.
- **A trace of the cause.** Of the 11 tags from 19 March to 10 April 2015, the seven early ones are exactly those whose `Date` in S19A has the month as a number. The four others have its name. So the times of these days came into the table in two ways. Do not turn that into a rule: in April 2014 the month is a number too, and those times fit the photographs.
- **S58B has a second fault in the same columns.** In 310 of its 1,097 rows day and month have changed places, as @antonakulov found in [T-597](../../theories/current/coarticulation-depth-audit.md): 1 April 2015 stands there as 4 January. And the start of 133a is 00:00:00, where S19A has none. Both now stand on the list of known faults.

**One number was counted on two clocks.** @YevgeniyMovsesov had 21.8 hours before noon for T-1666 where this page had 22.2. The maintainer [found why](https://github.com/DenisSergeevitch/whales2human/pull/4543#pullrequestreview-6538433505): the program of T-1666 counts its six hours of the day from sunset, which it puts at 18:18 on every date. *Corrected 29 December 2026:* the table below gives the local clock first, and the program's hours under their own name.

**It hurts in two ways.** The time of day is wrong. And two tags of one day do not fit together if only one of them is early: 078a beside 078b and 078c, 090b beside 090a. For 091a with 091b and 100a with 100b the difference is right, because both are early.

## What changes

77 programs on main read one of these columns, and eight more get the time through one of them. [programs.csv](programs.csv) says for each what it takes the time for. In most the hour does nothing, or their authors have dealt with it. We ran the others once more with the hour added ([all lines that change](changes.txt)). **No verdict changes. The reason for one does, the first in this table.**

The first six pages carry a dated note.

| Study | On the page | With the hour added |
| --- | --- | --- |
| [T-2821](../../theories/current/joint-starts-by-stage.md) by @maxim-k: two whales begin codas together while the tagged one goes down | At such a start on the way down, a second tagged whale of the day was also going down in 2 of 5 cases and coming up in 3. So "they leave together and call together" has no support | Going down in **8 of 11** and coming up in 3. Beside the wearer's other codas on the way down it goes down [just as often](#the-usual-share), so there is still no support |
| [T-1666](../labels-use/README.md#day-and-night) by @yesetsissenov: day and night of tagged whales | "Nothing here shows which tag is wrong", so four ways to mend two days. Upright rest took 13 to 15% of the 27 to 30 hours before noon and 4% of the afternoon | The fourth way is right: 10.6 hours after sunset on nine tags. With the five other tags put right too, rest took by [the local clock](evidence.txt) 10.7% of 21.8 hours before noon, 5.3% of 90.5 hours from noon to 18:00 and none of 13.8 hours after. In the program's own parts, counted from a sunset at 18:18, it took 10.7% of 22.2 hours, 5.2% of 90.3 and none of 13.6 |
| [T-186](../../theories/failed/offbeat.md) by @Waland2: an offbeat click and the tilt of a listener | Five of its cases stand on a second tag with the caller as wearer, all on 29 April 2014. All five improved the forecast | 32 cases on three days. The uneven gap has the same sign on both tags in all 32, and 17 improved the forecast. The rule stays retired |
| [T02](../../theories/current/two-listeners.md) by @artkruglov: two possible listeners to one coda | A list for inspection holds 14 pairs, all on 29 April 2014 | 103 pairs, 89 of them on 31 March 2015. Nothing on the page rests on this list |
| [T-3260](../../theories/failed/identity-coda-turn.md) by @aklto: does a partner's identity coda turn a listener? | Too few codas of other types to tell. By the model the turn after `1+1+3` is 8.84° larger, and the forecast of dates left out gains a little (error 361,528 without the cue, 359,681 with it) | 8.12°. The forecast loses (241,037 and 254,182), so none of the four criteria is met. The counts do not use the hour, and there are still too few |
| [T-428](../../theories/current/dive-depth.md#exploratory-afternoon-versus-evening-diving) by @Takexito: other whales' codas and the depth of the next dive, the part on the time of day | The clock is uncertain by about 700 s between 090a and 090b. If night begins at 17:30 its program says `refuted`. At 18:00 that does not hang on one dive of 061b | The 700 s are the hour: both clocks now agree within a second. If night begins at 17:30 the program says `inconclusive`. At 18:00 its word does hang on that dive. The frozen verdict uses no clock |
| [T-2853 follow-up](../../theories/failed/named-hunt-pace.md) by @SeiOkami: a whale's earlier hunting pace | Mean error .032899 without its history, .037529 with it, .038500 with another whale's | .033008, .037675 and .038493. Failed as before |
| [T-2495](../../theories/current/ship-noise-classifier.md), the reviewer's program: ship noise and codas | With all tags of a day moved together p = .014 and .005, with whole dates kept out .013 and .003 | .011 and .009, and .011 and .004. The verdict stays |
| [T-2663](../../theories/current/playback-size.md) by @NikitaZhidkov: size of a playback test | 7.5 to 8.8 plays a day by its three rules, one tag a day ([hours](../playback-size/structure.txt)). Days needed for a call, a turn and a dive: 10, 12 and 18 | 7.4 to 8.6 plays a day. Days needed: 12, 12 and 18, one step of its grid. Its later checks move by a step or not at all. The words "within three seasons" and "out of reach" stay |
| [The sun beside resting whales](../sleepers-face/results/sun.txt) by @boris-timofeenko, without a vote and on no page | Backs lie along no common line with the sun, p = .627 | p = .101. Still nothing to report |

**Already right.** Five studies had used the early hour, and their pages say what it changed: [the unanswered turn](../../theories/failed/unanswered-turn.md), [the third voice](../../theories/failed/third-voice-turn.md), [the partner's coda and the first click](../../theories/current/partner-coda-first-click.md), [W02 for every coda](../../theories/failed/w02-every-coda.md) and [the caller's pause](../../theories/current/caller-pause-resume.md). On the first of them two numbers on slow replies still have the old hour: +7.1° and +9.6° become +8.0° and +10.9°, both with zero inside their intervals as before. Twelve more programs allow for a whole hour, add it, or are the ones that found it.

**Not run again.** [T-2824](../one-date-out/plan.md) cuts the calls of a day into conversations on this clock. On 19 and 31 March 2015 a conversation that two tags recorded counts as two there. That gives other random draws, and we did not repeat its hundreds of runs.

## The usual share

Is the second tagged whale going down so often only at the near starts of T-2821, or beside the wearer's other codas too? *This rule was fixed on 28 December 2026, before it was counted.* The 11 near starts whose second whale we know lie in only four ways down of three whales, 090a, 091a and 100b. So no test can come of it. We only put the usual share beside the 8 of 11.

- **Codas:** those of T-2821, with its wearers, stretches and stages of the dive. Near start: another whale begins less than 0.15 s before or after.
- **Usual share:** the wearer's other codas on the way down, those without another start within 1 s. At how many of them was the second tagged whale going down too? Each of the three wearers counts as often as it has near starts.
- **The same by time:** all seconds of the ways down of these three wearers, codas or not.
- **Clock:** `TagOnTime` with the hour added. Moments without a stage of the second whale are left out.

[beside.py](beside.py) prints both ([output](beside.txt)). It ran only with the second clock moved by 10 minutes to 2 hours (`try`) until we had counted [#4413](https://github.com/DenisSergeevitch/whales2human/pull/4413), which asks what tagged whales do after codas.

**Counted on 28 December 2026.** By its share beside the wearer's other codas on the way down the second whale would be going down at **8.0 of 11**. At the near starts it was at 8. So the near starts add nothing to what all these codas show.

The 11 near starts lie in three ways down, not four as written above. In two of them the second whale went down nearly all the time, in the third never. By all seconds of the ways down, with codas or without, it would be 3.9 of 11. So the wearer called mostly on ways down that the second whale shared. With six ways down of three whales that is no result.

## Use it

[hour.py](hour.py) runs any finished program as if the seven times were right. No file changes, so a program that checks its input still starts.

```sh
python3 -I experiments/hour-early/hour.py diff experiments/sleepers-face/sun.py "$D/S06" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/hour-early/hour.py diff experiments/playback-size/plays.py score "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"      # the days needed, two minutes
bash experiments/hour-early/changes.sh "$D" > changes.txt      # everything else in the table, a minute
python3 -I experiments/hour-early/evidence.py "$D"              # what came up in the reviews. Also needs openpyxl
```

Look at the number of rows put right, which it prints last. The table has 988 rows on these seven tags. If the number is 0, the program reads the times in a way that `hour.py` does not know, and nothing was tried.

**In a new program** add 3,600 s to `TagOnTime` of these seven tags. Better still, take the offset between two tags of a day from the calls or dives that both recorded: `TagOnTime` of 078b is also a minute off against its own day ([T-2023](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days)).

## Limits

- The hour itself is not our finding. What we saw of it again: by the calls that both tags recorded, the written times of 090a and 090b lie 3,599.7 s wrong against each other and those of 078a and 078c 3,599.2 s ([output](../caller-pause-resume/second_review_fixes.txt)).
- We looked for programs by the names of the column, and for those that take the time from another program. A page that quotes a time of day worked out by hand would escape. A search for the seven times themselves found one more file, `experiments/tail-views/posthoc.txt`. It uses only the difference of 100a and 100b, which is right.
- The dated notes add to the six pages and change nothing that their authors wrote. Each author was told first, in the pull request of the study.

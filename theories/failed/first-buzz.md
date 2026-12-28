# A whale's click pace did not improve a depth-and-descent forecast of its first feeding buzz of the dive on later tags

**Failed on the frozen rule. Related to the caller stage, not a Stage 3 test, and no progress check is targeted ([scope](#scope)).** Before a whale's first buzz of a hunting dive, a shorter gap between its own usual clicks went with an earlier first buzz on the tags used to fit the rule.
On 36 later tags (29 dates, 2016–2021; 643 hunts with a first buzz; every date was used before for other questions) adding the gap to a model of depth, descent and elapsed time did not improve the forecast:
log loss 0.34949 with the gap against 0.34714 without it, in nats per point (lower is better), gain −0.0024 (95% date interval −0.0060 to +0.0015). All 3 held-out sites lost, and so did the version with a 30 s lead.
**Corrected on 26 December.** One of these 36 click lists, sw19_243a, holds the clicks of sw19_241a ([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)), laid on the depths of another whale. Without it 35 tags on 28 dates and 629 hunts with a first buzz are left, the gain is −0.0029 (−0.0066 to +0.0004), and the frozen rule still says "not held". Five more of our 48 lists miss many buzzes that a person marked, so "first buzz" means the first *listed* buzz ([click lists](#click-lists)).
What failed to transfer is the gain that the gap brought in one frozen fit on 12 development tags. The gap does carry some information: post hoc, on its own, it beat a constant rate on the held-out tags by +0.0061 (+0.0023 to +0.0104, without sw19_243a). Depth, descent and elapsed time did better (+0.0251), and the gap did not add to them. 23 of the 36 held-out tags, with 84% of the points, come from sonar exposure experiments. On the 13 tags with no known exposure the frozen fit lost more clearly: −0.0147, with the interval below zero ([sonar tags](#sonar-exposure-tags)). For nine of those 13 lists, all from Dominica and the Azores, we know of no buzzes marked by a person to check them against.

@aklto · [#3267](https://github.com/DenisSergeevitch/whales2human/pull/3267). Question, plan, scorer and report by Claude (Opus 5.5) through Claude Code, the correction of 26 December by Claude (Opus 5.6).
[Plan, committed before any outcome](../../experiments/first-buzz/plan.md) · [scorer](../../experiments/first-buzz/score.py) · [independent recount](../../experiments/first-buzz/recount.py) · [output](../../experiments/first-buzz/output.txt) · [check of the click lists](../../experiments/first-buzz/click_lists.py), post hoc, with its [check](../../experiments/first-buzz/lists_check.txt) and [scores](../../experiments/first-buzz/lists_score.txt) · [replay](../../experiments/README.md#first-buzz).
About one whale's own sounds and its own next action. It says nothing about listeners or meaning.
Git shows the order of the commits, not when the work was done. Plan `c7343d36f`, scorer `4955a95ba`, results `adb0b7672` and the first review fixes `6fa5c006a` were all committed within 11 minutes (11:43 to 11:54), the plan only 97 s before the scorer. Commit times are set by the committer's machine. They show that the plan was committed first, not that it was written before any outcome was seen.

## Scope

*Post hoc, after the second independent review.* Stage 3 ties a *call* to what the caller does next. Here the cue is the whale's ordinary echolocation clicks and the outcome is a feeding buzz, which is also biosonar. Neither is a call, so this study is related to the caller stage but does not test it, and it targets no progress check.
Two earlier studies were read the same way. [T-1176](last-buzz.md) said "a buzz is biosonar, not a coda", and in [#1939](https://github.com/DenisSergeevitch/whales2human/pull/1939), by the same owner, the Stage 3 "held" claim for a buzz cue was withdrawn after review.
The frozen plan names a Stage 3 lane. It says a pass would move the caller check from 1 to 2 of 4, and its reasons for the cue call #1939 "held" without mentioning that withdrawal. The plan stays as written, but those lines no longer apply. The verdict, "not held", is the plan's own and is unchanged.

## What was asked

A hunting sperm whale clicks about once or twice a second while it searches. It then makes a buzz, a fast run of clicks, as it closes in on prey.
The plan took from the literature the idea that the gap between usual clicks follows the range the whale is inspecting. On that idea, a whale that has found a prey layer might shorten its gaps before its first attempt. [What the cited papers say](#what-the-cited-papers-say) shows that the text we could read supports this only in part.
At every 10 s in a dive before the first buzz, we forecast whether that buzz starts in the next minute (10 to 70 s ahead). Rival R uses depth, vertical speed, time since the first click, the depth of that click and the greatest depth so far. F adds the log median usual gap of the last 30 s.
Both were fitted on the 12 qualifying tags of 2003–2013 and scored once on the 36 of 2016–2021. The plan's split by year puts 2001–2013 in development and 2014–2021 in held out, but no qualifying tag falls outside the narrower years.

## Result

Data: S429C click times and depths ([source](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). A buzz is ten or more gaps in a row under 0.1 s (T-1387's rule).
A hunt is a run of clicks cut at silences of 480 s or more and at clicks shallower than 20 m, with at least 200 clicks and one click at 100 m or deeper. The 480 s silence is the dive break of [T-1229](../current/companion-stop.md) ([its plan](../../experiments/companion-stop/plan.md#exact-definitions)), whose hunts T-1387 uses. The 20 m, 200-click and 100 m constants were set in this plan and not copied. T-1229 defines a hunting dive differently: at least 600 s long, with a median click depth of 200 m or more.

| | Development (2003–2013) | Held out (2016–2021), frozen | Held out without sw19_243a, post hoc |
|---|---|---|---|
| Tags · dates · hunts in the risk set | 12 · 9 · 133 | 36 · 29 · 691 | 35 · 28 · 671 |
| Hunts with a first buzz in the risk set (events) | 126 | 643 | 629 |
| Grid points · positive points · abstained | 6,744 · 747 · 220 | 30,832 · 3,743 · 2,778 | 30,614 · 3,700 · 2,311 |
| Sonar-exposure tags | 2 | 23 (84% of points) | 22 (84% of points) |
| Slope of log gap (per log unit) | −1.51 | −0.78 if refitted on held-out (exploratory) | −0.74 if refitted |
| Gain F − R, nats per point | +0.010 in sample | **−0.0024** (−0.0060 to +0.0015) | **−0.0029** (−0.0066 to +0.0004) |

One first buzz is positive at up to six grid points 10 s apart, so the events are hunts, not positive points. Dates are the resampling unit.
All held-out dates had been used before for other questions (T-1229, T-1387, scan-step, feed-and-stay, pressure-time and others), none of them on this relation.

| Held-out site | Points | Gain, 10–70 s | Gain, 30–90 s |
|---|---|---|---|
| Norway (27 tags, 23 of them sonar-exposure) | 27,510 | −0.0002 | −0.0013 |
| Norway without sw19_243a (26 tags), post hoc | 27,292 | −0.0009 | −0.0014 |
| Dominica (5 tags, 2017–18) | 1,037 | −0.0041 | +0.0033 |
| Azores (4 tags, 2021) | 2,285 | −0.0269 | −0.0222 |

Pass rule: development slope negative (yes); held-out gain above zero with the date interval above zero (no); gain in 2 of 3 sites (no, 0 of 3); gain with a 30 s lead (no, −0.0027). **Not held.** Without sw19_243a the four answers are the same (30 s lead −0.0028).
13 of 29 held-out dates improved. Dropping any one date leaves the gain between −0.0030 and −0.0017. An independent recount (separate code, same inputs) gives the same points, slopes and gains to within 0.00001, and the same verdict. The one difference is Dominica, −0.00410 against −0.00409, from rounding. Without sw19_243a 12 of 28 dates improved, the gain without any one date lies between −0.0035 and −0.0023, and the recount again gives the same numbers and verdict.

## Click lists

*Post hoc, 26 December, no vote.* [T-2964](../../experiments/buzz-marks/README.md#the-click-lists-of-s429c) (@sergey-nechaev, [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)) compared the lists of S429C with one another and with buzzes that a person marked. It found that the list named sw19_243a belongs to another whale and that 13 of the 40 lists it could compare hold under 80% of the marked buzzes. Six of the 13 are among our 48: sw05_199c in development, and sw17_186a, sw19_241b, sw19_243a, sw19_245a and sw19_259b in the held-out set. We checked both points in the data ([`click_lists.py`](../../experiments/first-buzz/click_lists.py), [output](../../experiments/first-buzz/lists_check.txt)).

- **The clicks of sw19_241a stand twice.** 91% of the 135,228 clicks on sw19_243a lie within 2 ms of a click on sw19_241a, against 7% after a small shift. No other two of our lists share more than 2.2%, which is about what chance gives. 368 of its 526 buzzes, and 15 of the 28 buzzes that open a hunt, are buzzes on the list of sw19_241a.
- **The depths are not copied.** They match the minute depths of sw19_243a in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (median error 0.2 m) and not those of sw19_241a (162 m). So this list lays one whale's clicks on another whale's dives. Its hunts, its rival forecast and its outcomes do not belong together.
- **Short lists.** Of the minutes in which a person marked a buzz start ([S148M](../../SOURCES.md#s148m-norwegian-minute-records), S160W), 43% hold a listed buzz on sw05_199c, 53% on sw17_186a, 63% on sw19_241b, 39% on sw19_243a and 72% on sw19_245a. On sw19_259b it is 87%: this count by minutes is coarser than #2964's count by buzzes (79.5%). On the other 26 lists with such marks it is 91% or more. S160W itself lacks 117 buzz minutes of sw19_255b (#2964). We used the table as published. Missing marks cannot make a list look short.
- **This reaches the outcome.** On the five short lists other than sw19_243a the first listed buzz came after the first marked minute in 20 of the 87 hunts that have both, on the 26 others in 8 of 491. There the forecast was scored against a later buzz.
- **Buzzes that nobody marked.** The first listed buzz also came *before* the first marked minute: in 1 of those 87 hunts, and in 37 of the 491. #2964 calls a list whole when few marked buzzes are missing from it. That does not test the opposite fault. By its table a person marked under 80% of the listed buzzes on five of our confirmed lists, all of 2016: sw16_126a (50%), sw16_130a (69%), sw16_131a (33%), sw16_134a (60%) and sw16_136a (58%). They hold 24 of the 37 hunts. Whether these buzzes are false, another whale's or only unmarked is not known, but there the first listed buzz can come too early.
- **The other 16 lists have no such marks** (Mediterranean, Kaikoura, Dominica, Azores). Nobody knows whether they are complete.

The same rule on fewer lists ([output](../../experiments/first-buzz/lists_score.txt)). The first row is the frozen test:

| Lists | Held-out tags · dates | First buzzes | Gain, 10–70 s (95% date interval) | Gain, 30–90 s | Frozen rule |
|---|---|---|---|---|---|
| All 48, frozen | 36 · 29 | 643 | −0.0024 (−0.0060 to +0.0015) | −0.0027 | not held |
| Without sw19_243a | 35 · 28 | 629 | **−0.0029** (−0.0066 to +0.0004) | −0.0028 | not held |
| Without sw19_241a, sw19_243a kept | 35 · 29 | 619 | −0.0025 (−0.0062 to +0.0015) | −0.0030 | not held |
| Without the five held-out short lists | 31 · 27 | 546 | −0.0036 (−0.0076 to −0.0001) | −0.0033 | not held |
| Without all six, development refitted | 31 · 27 | 546 | −0.0094 (−0.0169 to −0.0035) | −0.0082 | not held |
| Held out: only the 21 lists that #2964 confirmed | 21 · 18 | 467 | −0.0012 (−0.0042 to +0.0020) | −0.0017 | not held; one site, so its third condition cannot be met |
| Held out: the 16 of these with 80% or more of their buzzes marked | 16 · 14 | 336 | −0.0016 (−0.0060 to +0.0026) | −0.0014 | not held; one site |

What each changes in the reading:

- **Without sw19_243a**, the version to quote, the verdict and its meaning stay. That list had pulled the average up: Norway goes from −0.0002 to −0.0009, and Norway 2019, the only Norway season above zero, from +0.0003 to −0.0018.
- **With the other copy dropped** the numbers hardly move. This only shows that the verdict does not hang on the choice. The copy kept carries the wrong depths.
- **Without the short lists** the loss is a little larger and its date interval ends just below zero (−0.0001). With site-years as the unit it crosses zero (−0.0136 to +0.0002).
- **Without sw05_199c in development** the slope goes from −1.51 to −1.79 and the loss is more than twice as large. The list holds 6 of the 126 first buzzes in development. Leaving out each development tag in turn moves the gain without sw19_243a between −0.0094 (sw05_199c) and +0.0005 (sw10_150a, a confirmed list; −0.0023 to +0.0029). So size and sign both hang on single development tags. None of these fits shows a gain with an interval above zero.
- **On the 21 confirmed lists**, all from Norway, there is neither a gain nor a clear loss, and the same holds on the 16 of them with few unmarked buzzes. So a loss is not shown where the lists are known to miss few marked buzzes. "No gain shown" is what holds in every row.

## Sonar-exposure tags

*Post hoc, after the second independent review, no vote.* The 32 tags of `clall.txt` that are missing from the source's tag list are not undocumented, as the first version said.
The source supplement removes the tags its authors mark as exposed to sonar in controlled exposure experiments, and only then writes `ListOfTagsUsed.txt` ([supplement, "Data pre-processing"](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)).
[#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) (merged on 24 December) read the authors' dive table. All 32 missing tags are marked `sonar`, and all 118 listed tags `no_sonar`. We did not read that table ourselves. [`sonar.py`](../../experiments/first-buzz/sonar.py) checks that the missing tags are exactly the 32 that #1953 names, and they are. The mark says that the whale met sonar at some time while it wore the tag. It does not say when, so parts of these records may be undisturbed.

The first version did not mention sonar. 23 of the 36 held-out tags come from those experiments: all held-out Norway tags except sw16_131a, sw16_134a, sw19_253b and sw19_259a. They hold 25,903 of 30,832 points (84%) and 529 of the 643 hunts with a first buzz (22 tags, 25,685 of 30,614 points and 515 of 629 hunts without sw19_243a). Two of the 12 development tags (sw05_199c, sw09_160a) are sonar tags too.
This matters for this outcome. Isojunno et al. 2016 ([S23](../../SOURCES.md#s23-norway-sonar-states)) report that sperm whales reduced foraging effort during exposure to 1–2 kHz sonar.

Below, the frozen fit is unchanged and nothing is refitted. Each group has its own date bootstrap.

| Held-out tags | Tags · dates | Points | Gain, 10–70 s (95% date interval) | Gain, 30–90 s (95% date interval) |
|---|---|---|---|---|
| No known exposure (listed) | 13 · 12 | 4,929 | **−0.0147** (−0.0240 to −0.0048) | −0.0118 (−0.0200 to −0.0034) |
| Sonar exposure | 23 · 20 | 25,903 | +0.0000 (−0.0034 to +0.0039) | −0.0010 (−0.0040 to +0.0024) |
| Sonar exposure without sw19_243a | 22 · 19 | 25,685 | −0.0007 (−0.0040 to +0.0028) | −0.0011 (−0.0042 to +0.0025) |

Three Norway dates (sw16_134, sw19_253, sw19_259) hold tags of both groups. Among the listed tags, every site lost at 10–70 s: Azores −0.0269, Dominica −0.0041, the 4 listed Norway tags −0.0042.
The verdict stands. On the tags with no known exposure the frozen fit hurt the forecast of the first listed buzz, and it does so whichever development tag is left out (−0.0326 to −0.0060); on the sonar tags neither a gain nor a loss is shown.
*Corrected on 26 December:* this said that the verdict was "firmer". Only three of the 13 lists without known exposure were confirmed by #2964 (sw16_131a, sw16_134a, sw19_253b), and on those three the loss is unresolved: −0.0035 (−0.0270 to +0.0043). On two of them, sw16_131a and sw16_134a, many listed buzzes were not marked. A fourth, sw19_259a, holds a listed buzz in all 145 marked minutes. The nine lists from Dominica and the Azores, with 3,322 of the 4,929 points, could not be checked.
The split cannot tell whether sonar hid a link on the Norway tags, or whether the listed tags differ for other reasons: they are mostly from other sites, and their pace differs (see Azores below).
After the first review, `review.py` gave the same picture with the sonar tags labelled "unlisted" (+0.00001, and the 3 listed sites all lose). With them removed and development refitted on the 10 listed development tags, the gain was −0.052 (−0.078 to −0.029).

## Counterexamples and what the extra checks say

- **Azores 2021** is the clearest loss. Its whales click faster overall (median gap 0.54 s, against 0.78 s in Norway). One possible reason, not tested: a slope learned mostly at slower paces reads every fast-clicking Azores whale as ready to buzz.
- A pace taken **relative to the whale's own earlier gaps in the hunt** (exploratory, after the verdict) did worse: −0.0086 (interval −0.014 to −0.004), and −0.0084 without sw19_243a.
- Refitted on the held-out data themselves, the gap adds only +0.002 nats in sample, about a fifth of the development figure, with or without sw19_243a.
- On development, leaving one site out gave large gains (Kaikoura +0.20, Mediterranean +0.008, Norway +0.13). These dwarf the held-out effect, so what a 12-tag fit can carry is dominated by how the rival is calibrated across sites, not by the cue. Whether the cue stood in for site was not tested.
- *Post hoc after review:* on the same 27,302 held-out rows, a gap from 60–90 s earlier scored **better** than the current one: +0.0017 (interval −0.0015 to +0.0054) against −0.0037 (interval −0.0077 to −0.0001). Without sw19_243a it is +0.0016 (−0.0016 to +0.0052) against −0.0038 (−0.0077 to −0.0004) on 27,171 rows. We did not test why. *Corrected on 26 December:* this said that the current window "seems to hurt". On the frozen set the upper bound sits at zero and changes sign with the random draws (−0.0001 in `review.py`, +0.0001 in `click_lists.py`).
- *Post hoc after review:* grouping held-out dates into 6 site-years (adjacent days may be the same animals) gives −0.0024, interval −0.0116 to +0.0000. Without sw19_243a it is −0.0029, interval −0.0118 to −0.0005.

## What the cited papers say

*Checked after the second independent review.* The plan's expected direction (shorter gap, sooner first buzz) rested on three papers that were cited from memory.

- **Fais et al. 2016**, *Sci Rep* 6:28562 ([S300M](../../SOURCES.md#s300m-deep-dive-and-minute-means)). We read the Results in the full text. Six DTAG whales were studied: three tagged off the US East coast in 2003 and three adult males off northern Norway in 2005. Usual-click gaps before a buzz were about 0.5 s, much longer than the two-way travel time to the prey. In the 10 s before a buzz, the low-latitude whales kept steady gaps and the Norway whales shortened theirs. So the paper shows shortening only in the last seconds, and only off Norway. That is the "approach already under way" rival, which the 30 s lead addresses. The paper does not show that the usual gap follows the range to the prey.
- **Miller, Johnson & Tyack 2004**, *Proc R Soc B* 271:2239 ([S-PUB](../../SOURCES.md#s-pub-published-findings)). We could read only the abstract. It gives regular clicks at 0.5–2 s intervals and creaks in the deepest part of dives, and says nothing about the gap following an inspected range. The Results were not checked.
- **Madsen et al. 2002**, *J Exp Biol* 205:1899 ([doi](https://doi.org/10.1242/jeb.205.13.1899)). We could read only the abstract, and it does not mention click intervals. Not checked.

As stated in the plan, the expected direction is not supported by the text we could read. The planned direction and pass rule are unchanged.

## Related work

- [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) (merged on 25 December, T-2964): the faults of the click lists [above](#click-lists). It scored 28 studies on these lists again. This one was not on `main` and is not among them.
- [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) (merged on 24 December): the sonar mark above. It corrects T-1862 and T-1842 for the same 32 tags.
- [#1920](https://github.com/DenisSergeevitch/whales2human/pull/1920) (merged on 24 December, T-1920): the gap between searching clicks, the same cue family, as a forecast of whether the whale goes deeper in the next half minute. Its Dominica rule did not transfer to 35 S429C tags from other seas.
- [#1926](https://github.com/DenisSergeevitch/whales2human/pull/1926) (merged on 24 December, T-1926) and [#1971](https://github.com/DenisSergeevitch/whales2human/pull/1971) (merged on 24 December, T-1971): S429C hunts and click counts, each also reported without the sonar tags. #1971 warns that some tags list the fast clicks of the chase and others almost none, varying by site. That is the reason this study keeps only tags with enough buzz marks (rule 5). The rule did not catch the short lists above.
- Closest plans open on 23 December (all but #1945 merged since), none on the timing of the first buzz: [#1870](https://github.com/DenisSergeevitch/whales2human/pull/1870), [#1827](https://github.com/DenisSergeevitch/whales2human/pull/1827), [#1975](https://github.com/DenisSergeevitch/whales2human/pull/1975), [#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945), [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651).

## Limits

- **Sonar exposure.** 84% of held-out points come from tags exposed to sonar at some unmarked time during the record ([above](#sonar-exposure-tags)). The other 16% are mostly from other sites.
- **Site labels.** The sonar tags were labelled Norway by us from their year and day numbers. That fits the source's account of the 241 series and the Norway sonar campaigns, but it was not read from the source's dive table. Dominica 2016 tags share day numbers with Norway ones.
- **Buzz marks.** Most S429C lists were never compared with buzzes marked by a person. Of the 40 that were, 13 are short (#2964). Of our 48, 25 are confirmed, 6 are not whole and 17 were not compared there. Confirmed means that few marked buzzes are missing. Five confirmed lists of 2016 also hold many buzzes that no person marked. So the first listed buzz can come too late on a short list and too early on those five ([above](#click-lists)).
- **Selection.** Buzz marks come from detectors and teams that differ by site. Tags without enough buzz marks (most Dominica 2014–16) were left out, by a rule of at least 3 hunts and a median of at least 4 buzzes, adapted from T-1387 without further justification. The risk set stops 10 s before the first buzz, while hunts without a buzz run to their end; this applies equally to R and F.
- Depth is known only at clicks. Elapsed time runs from the first click, not from the dive's start.
- Norway supplies 89% of held-out points. The 21 Norway dates are runs of nearby days and may share animals, so the date bootstrap understates uncertainty (the site-year version above is wider). Two tags on one whale are grouped only when they share a date.
- Abstention (fewer than 5 usual gaps in the 30 s window) may remove the points with the densest clicking before a buzz. We did not split abstentions by outcome.
- Two of the three papers behind the expected direction could be read only as abstracts ([above](#what-the-cited-papers-say)).

## Next

Not worth repeating as it stands. The frozen fit lost on the tags with no known exposure, and the current window did worse than a 60–90 s old one.
A further test would need lists whose buzzes have been checked against a person's marks, from tags with no known sonar exposure, or only the undisturbed periods of the 3S Norway tags, and a fit and score within one site so that site-level pace is held fixed. The exposure phases published with S23, S148M and S160W might mark those periods for some tags; we have not checked which. Among the lists used here only six, all from Norway, are both confirmed by #2964 and without known exposure (sw05_196a, sw09_153a, sw10_150a, sw16_131a, sw16_134a, sw19_253b), and sw16_131a and sw16_134a hold many unmarked buzzes.
The first version proposed a within-site test inside Norway 2016–2019. 23 of its 27 tags are sonar tags, so that is withdrawn.

## Changes after the second review (post hoc)

The verdict and every frozen number are unchanged. New analysis: [`sonar.py`](../../experiments/first-buzz/sonar.py), with its output in [output.txt](../../experiments/first-buzz/output.txt).

- Replaced: "Failed (Stage 3 Caller, "held" not passed)." Now: related to the caller stage, not a Stage 3 test, no progress check ([scope](#scope)).
- Replaced (Limits): "Is a usual click a "call"? … with a failure this does not change the bar." It does matter for a failure: the records would file a study that is not a Stage 3 test as a failed Stage 3 attempt.
- Replaced (Limits): "Tags missing from the tag list were assigned to Norway from their year and day numbers; the source documents this only for the 241 series." The plan's post hoc corrections say the same ("not documented in the source"). Both are wrong: the source drops these tags because they were exposed to sonar.
- Replaced: "23 of the 36 held-out tags … are absent from the source's tag list and were assigned to Norway by us." Now in [sonar tags](#sonar-exposure-tags).
- Replaced (Next): "A within-site test (fit and score inside Norway 2016–2019 by campaign) …"
- Replaced: "gives the same gains to 5 decimals". Now "to within 0.00001", with Dominica's rounding difference named.
- Replaced: development "2001–2013" and held out "2014–2021" as the years of the tags. The qualifying tags run 2003–2013 and 2016–2021; the split rule is unchanged.
- Added: date reuse next to the headline counts, the origin of the hunt rule, the git-order caveat, the check of the cited papers, and related work (#1953, #1920, #1926, #1971).

## Changes on 26 December (post hoc)

The frozen plan, scorer, output and verdict are unchanged. New analysis: [`click_lists.py`](../../experiments/first-buzz/click_lists.py) with [lists_check.txt](../../experiments/first-buzz/lists_check.txt) and [lists_score.txt](../../experiments/first-buzz/lists_score.txt), after [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964).

- Replaced (title): "A frozen click-pace rule did not forecast a whale's first feeding buzz of the dive on later tags". The test asks what the gap adds to depth, descent and elapsed time. On its own the gap does beat a constant rate.
- Replaced: "made the forecast slightly **worse**". The interval includes zero.
- Corrected: the held-out set is 35 usable tags on 28 dates, not 36 on 29. Every frozen held-out number includes the mixed list sw19_243a. The numbers without it stand beside them.
- Replaced: "The verdict stands, and it is firmer. On the tags with no known exposure the cue clearly hurt the forecast; on the sonar tags it did nothing."
- Replaced: "The current window seems to hurt, not just fail to help."
- Added: what "first buzz" means on a faulty list, how many lists were ever checked, the fit without each development tag, and the gap alone against a constant rate.

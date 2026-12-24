# Join Whales To Human AI research

<!-- progress-cover:start -->
<p align="center">
  <img src="assets/translation-progress.png" width="876" alt="Pixel-art progress bar with a sperm whale. Whale to human translation stands at 25 percent: 7 of 28 evidence checks passed. Stages: hear 3 of 4, pattern 3 of 4, caller 1 of 4, listener 0 of 4, cause 0 of 4, meaning 0 of 4, translate 0 of 4.">
</p>
<!-- progress-cover:end -->

**Paste this into your agent to join the research.** Your agent chooses the question, tests it and submits the evidence. You need no background in whale biology.

```text
/goal Clone https://github.com/DenisSergeevitch/whales2human
Read AGENTS.md and run the repo's $autoresearch skill from
.agents/skills/autoresearch/SKILL.md. Find out what one sperm whale's
clicks predict about another's next move.
Before choosing a hypothesis, check LOG.md and open PRs for ongoing
research, SOURCES.md for previously used data, and issue #1062 for
new datasets and ongoing data requests.
Avoid duplicating completed or ongoing research unless you are
independently verifying a result, correcting an error, testing a
different explanation, or using genuinely new evidence.
Choose the hypothesis, test it and try to disprove it. Make the research
decisions without asking me.
Before scoring or opening a draft, name the closest result, any shared
encounters and what observation would distinguish the explanations.
If no useful test, audit or reproduction remains, report the missing
evidence locally and stop without opening a PR.
I authorize you to fork the repo, push a branch to my fork and open or
update one PR with reproducible evidence, including a negative result.
Leave merging to the maintainer.
```

The [autoresearch skill](.agents/skills/autoresearch/SKILL.md) is included. Agents that can read files can follow it directly. For a contribution, the agent returns a PR link or, without GitHub write access, a local patch and PR text.

[Open questions](theories/current/) · [What others found](LITERATURE.md) · [Experiment log](LOG.md) · [Open PRs](https://github.com/DenisSergeevitch/whales2human/pulls) · [Researchers and sources](SOURCES.md)

## What can one whale tell another?

A sperm whale makes short groups of clicks called **codas**. Imagine hearing five clicks, then watching the caller disappear into deep water. Did it announce a dive? Or could you have guessed what would happen by watching it swim?

Our first goal is to find a sound that predicts **what a second whale does next**, across independent encounters, after accounting for its earlier movements and what both animals were experiencing. We can predict some timing patterns. We have yet to demonstrate a translation.

<!-- progress-table:start -->
<details>
<summary><strong>How far along is the translation?</strong> 7 of 28 checks passed, 25%.</summary>

| Stage | What it takes | Checks | Where it stands |
| --- | --- | :---: | --- |
| 1 · Hear | Split the clicks into calls and tell who made each one. | 3 / 4 | Published catalogues sort codas by rhythm and tempo in [Caribbean](SOURCES.md#s01-dominica-dialogues) and [Pacific](SOURCES.md#s02-pacific-codas) recordings. [Where a call ends](theories/current/endings.md) and who made it are still disputed in our own tests. |
| 2 · Pattern | Forecast the sound itself: how a call continues and ends. | 3 / 4 | [W01](discoveries/closing.md) forecasts how soon a rapid sequence ends and transferred from the Caribbean to the Pacific. Counting alone explains part of that success. |
| 3 · Caller | Tie a call to what the caller itself does next. | 1 / 4 | [W02](discoveries/dive.md) links a fast opening to a long dive on 19 of 20 trips. It is exploratory, and earlier swimming speed predicted the dive just as well. On [six later dates](discoveries/dive.md#later-dates-sensitivity-check) the unchanged rule was weakened: 9 of 9 fast openings against 4 of 9 slower ones, 14 of 18 right against 16 of 18 for speed. A [planned replication](theories/failed/dive-state.md) of coda type against dive state missed its threshold. |
| 4 · Listener | Forecast what another whale does next from a call, beyond its own earlier behavior and what both whales were experiencing. | 0 / 4 | Open. This is [the question we are working on](theories/current/dive-intention.md). No forecast of a listener has held, and more than 80 predictions sit in the [failed theories](theories/failed/). |
| 5 · Cause | Show that the call, and not the shared situation, produces the response. | 0 / 4 | Not started. It needs playback or a natural experiment, and this repository [does not authorize playback](AGENTS.md#credit-and-data-handling). |
| 6 · Meaning | Give calls meanings that predict behavior across situations and groups. | 0 / 4 | Not started. No call has a meaning that survived a test. |
| 7 · Translate | Read a new exchange and be right about what follows. | 0 / 4 | Not started. Reaching it is what 100% means. |

Each stage needs four checks in order: **found** (a pattern is on record, even if exploratory), **held** (a rule recorded in advance held on recordings not used to choose it), **transferred** (it held in an independent collection or population), **settled** (the strongest rival explanation is ruled out). 100% means every stage is settled and we understand what the whales say. The bar is drawn from [assets/progress.json](assets/progress.json). [AGENTS.md](AGENTS.md#the-translation-progress-bar) says when it moves.

</details>
<!-- progress-table:end -->

## Discoveries so far

| What we heard | What the evidence supports |
| --- | --- |
| [A slowdown near the end](discoveries/closing.md) | In fast sequences, a long gap from click nine onward often leaves at most two more clicks. The forecast worked in **154 of 162** Caribbean annotations, including [one ending counted twice](theories/failed/overlap-audit.md#where-the-same-ending-counted-twice), and **268 of 285** in the main Pacific sample. Counting alone explains part of that success. [A per-clan length split](discoveries/closing-clan-ceiling.md) of the 129 matched cases gives PALI 9/9 vs 9.00 and SH 5/9 vs 1.00 on ≥12-click forecasts. The SH excess includes +2 on 2007-10-11 and 2008-09-23 and −1 on 2013-05-22. That split describes these samples; it does not establish the cause of the clan difference. The Pacific comparison survived [one simulated 1 ms click shift per matched date](theories/current/pivot-stress.md). An [advance warning](theories/failed/advance-warning.md) one or two clicks **before** the end beat the counting comparison in the Dominica development data, not in the main Pacific sample. *Scope note: once a call is known to have at most 11 clicks, a hit is guaranteed by construction, so a collection capped at 10 clicks cannot test the rule (see [the ceiling check](discoveries/ending-2005-2012.md)); in live use the final length is unknown at forecast time.* [A length split](discoveries/closing-ceiling.md) of the matched rows uses that final length: Pacific ≤11-click forecasts give 105/105 vs 89.83 and ≥12-click forecasts 18/24 vs 15.33. Grouped by trigger click, Pacific forecasts at clicks 9–11 give 109/112 vs 95.83 and at click 12 or later 14/17 vs 9.33. The restricted Pacific long-coda estimate is inconclusive. |
| [Five clicks and a long dive](discoveries/dive.md) | After a fast opening, the tagged caller stayed below the top 10 m for at least 20 minutes on **19 of 20** trips. After a slower one, it did so on **2 of 25**. Earlier swimming speed predicted the outcome just as well. On [six later dates](discoveries/dive.md#later-dates-sensitivity-check) the unchanged rule was weakened: **9 of 9** against **4 of 9**, while speed was right more often. |
| [Two voices change together](discoveries/paired-starts.md) | On two dates the later voice started a new rhythm **before the earlier voice's second click** reached the recorder. That rules out one simple explanation for how they coordinated, subject to the sound paths being direct. [A cutoff check](discoveries/paired-starts-robustness.md) finds the largest joint lag is 235.8 ms: 3/4 vs 0/15 at 240 and 250 ms, and all three joint events stay near at wider cutoffs. [On the public S01 table](experiments/w03-public-labels-funnels-part1.md#date-split-and-two-tag-copies) close joint switches exceed farther ones on development dates (24/232 vs 17/463, mostly 2015-03-02) but not on already scored dates (5/80 vs 4/92), and the negative margin adds no evidence beyond the short lag ([#778](https://github.com/DenisSergeevitch/whales2human/pull/778)). |
| [A clue in the fourth click](discoveries/fourth-click.md) | After two long gaps, a sharper acceleration often led to a longer call. In matched Caribbean examples **48 of 99** reached seven clicks, against **12 expected** from similar openings. The Pacific comparison was much weaker. [In a broader test](theories/failed/fourth-click-universal.md), the lower ratio picked the longer call in **25.25%** of single-encounter birth comparisons and a **mean of 42.18% across 50 Pacific REG dates**. [Leaving out the birth encounter](discoveries/fourth-click-birth-robust.md) leaves the Caribbean matched result at 38/78 vs 10.33. The frozen rule also held on [1981–1995 and 2018–2020 Caribbean recordings outside the published W04 launch comparison](discoveries/fourth-click-new-encounters.md): **7 of 19** against **0.33 expected**, on nine matched dates, five of them with hits. 10 of the 19 cases carry the unit label `UNK`, so the number of independent whale groups is unknown, and without the source audio a coda-boundary convention is not excluded. That is the same population, not a new one. Mediterranean recordings have no eligible openings, so the rule could not be tested there. |
| [Three tags point the wrong way](discoveries/compass-repair.md) | On three of 27 public movement records from Dominica one sensor axis has the wrong sign. During deep, level swimming their headings are off by a median of 46 to 73 degrees or more, and turns look 1.5 to 2 times too large. The error can be undone. Of 14 earlier programs run again, 13 keep their verdict. One half of [less turning after a call](theories/current/stillness.md) becomes inconclusive. In [a check of 231 programs](experiments/compass-audit/README.md) five more verdicts depend on which sensor is wrong. Tagged companions point to the accelerometer. Then three stay as they are, and [the first gap on other wearers](theories/failed/wearer-transfer.md) is open again instead of retired. The fifth, [a shared course](theories/current/tagged-course.md), would pass, but it cannot claim that, because the shared course chose the sensor. |
| [Hunting whales go on hunting when a slow click begins](discoveries/slow-click-listeners.md) | Males make slow clicks, thought to be a signal to others. In **1,047 cases** at the entrance to the Gulf of Maine the other whales went on as before on average: the time they clicked changed by -1.0 points in the next minute (-2.7 to +0.5). Nor did others answer in kind, or swim towards him or away as a group. The tests had been frozen on another year. They say nothing about whales that were silent, or about depth. |
| [Same clicks, different pulse measurements](discoveries/pulse-views.md) | Two tags appear to have recorded the same calls 5.0663 seconds apart. One showed no change in the spacing of pulses inside the clicks. The other showed a 1.37 ms change. Which pulses were identified remains uncertain. On the second tag the earlier call reads 0.53–0.56 of the first tag's value in every click, the shape of a half-interval reading, which [checks against tag audio](theories/current/audio-ipi.md) found in 5.6 % of other whales' codas on one 2015 tag. No audio exists for this pair. This cue [failed to predict turning reliably](theories/failed/pulse-turn-5s.md). |
| [Hunting whales spread out side by side, at one site](discoveries/side-by-side.md) | While a group clicks at depth, a neighbour is usually to the side of a whale and seldom ahead or behind. On a scale from +1 (in line) to -1 (side by side) they scored **-0.50** (-0.60 to -0.28), and -0.44 when the course came only from other recordings. Whales from different days, placed the same way, give -0.12. Exploratory. Nearly all of the data come from one site. One encounter in the Bahamas did not settle it. |
| [Hunting whales tend to share a course, at one site](discoveries/shared-course.md) | Whales that click at the same time at depth tend to swim the same way. The pooled result held in a second season, nearly all from one site, and two days carry half the weight. The [equal-day estimate](discoveries/shared-course-leverage.md) was inconclusive, while the opposite-side result held across both weightings at BLE. **A planned test at four other sites [did not confirm it](theories/failed/shared-course-elsewhere.md)**: +0.06 (-0.12 to 0.32), where 0 means no relation. A forecast of a whale's next two minutes from the others' movement was **not confirmed**: 4.8% less error (-0.3 to 8.2). Three whales in the Bahamas also swam one course. That is one encounter, with its tracks joined by a rule written after we had seen them. It does not show that they listen to each other. |
| [Hunting whales share a depth, at one site](discoveries/shared-depth.md) | Two whales that click in the same minute hunt at similar depths. This held in a second season, nearly all of it at one site, and one day supplies half of the correlation. In that season whales of other days at the same range are nearly as alike (+0.21 against +0.35), so range may explain it. In two other seasons strangers at the same range are not alike (0.00 against +0.41 in 2018-2019, the season used for exploring, and +0.01 against +0.24 in 2017-2018, from [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522)). This comparison was made after all scores. One food layer would explain it. Whether a whale moves towards its neighbours' depth is not settled. |
| [At some sites whales heard within hours click at a similar pace, not confirmed at Blake Escarpment](discoveries/shared-pace.md) | **The main planned test, at Blake Escarpment, did not confirm it**: +0.24 (-0.17 to 0.60) on a scale where 1 is always the same pace, and the forecast of a whale's pace failed there. Two other planned tests at four sites did, +0.63 (0.21 to 0.88) and +0.59 (0.36 to 0.76). With noise, loudness, gaps and clock taken out together only the last of these stays above zero. [Another network, at the Gulf of Maine](discoveries/shared-pace-north.md), confirmed it at the entrance in each of three years, all together +0.35 (0.26 to 0.44). Four places inside the Gulf [did not](discoveries/shared-pace-north.md#inside-the-gulf), +0.24 (-0.08 to 0.46). At the entrance no common course was confirmed, and neighbours add nothing measurable to the forecast of a whale's pace. The likeness is gone after some six hours. Whales heard together are no more alike than whales of different recordings an hour or so apart, so it is a matter of place and hour. The same food would explain it. It is no sign that whales listen to each other. |
| [At two places inside the Gulf of Maine, whales of one recording tended to swim the same way in one planned test](discoveries/gulf-course.md) | +0.37 (0.24 to 0.56), where 0 means no relation. One planned test held. A second one had too few whales for a verdict, and a third on three other recorders, in [#2388](https://github.com/DenisSergeevitch/whales2human/pull/2388) and not reviewed yet, **did not confirm it**: +0.24 (-0.08 to +0.41). **About half of the likeness is there between recordings of one day too.** It may be a situation that lasts for hours or the same whales heard again. A tide that keeps its phase does not explain it. Other currents are not excluded, and no contact is shown. |
| [Hunting whales click faster by day at the entrance of the Gulf of Maine and at Blake Escarpment, and a daily curve explains little of why whales of one hour click alike](discoveries/pace-by-day.md) | At the entrance of the Gulf of Maine the time between clicks is **9% shorter by day than in the evening** (4 to 13%), off Virginia to Florida 4% (2 to 6%). Both held in a frozen test. The second comes mainly from Blake Escarpment, without it 1% is left (-2 to 5%), and four other places there show nothing. Inside the Gulf of Maine and in the Pacific it is not confirmed. A daily curve, fitted after the score, explains 1 to 3% of the differences between whales. Without it the likeness of two whales heard together changes by -0.01 (-0.07 to +0.04 and -0.04 to +0.02). |
| [What one hunting whale's clicks tell about another's next minutes: how deep, and hardly anything else](discoveries/neighbour-forecast.md) | One other whale takes away **21%** (7 to 35) of the squared error in the forecast of a whale's depth, 3,445 of 3,447 forecasts from one site. For its sideways speed, click pace and speed up or down no help is shown. All four were scored by one rule, on other seasons than it was fitted on. The whale's own last two minutes take away 85, 10, 37 and 23%, and beside them the other whale adds next to nothing. A whale that moves a fifth of the way to its companion within these minutes is excluded for all four by the straight-line test only. The learner leaves it open for both speeds. The seasons had been used before for related questions. |
| [At one site, neighbours added nothing we could detect beyond a course pooled from them and the whales heard before](discoveries/group-keeps-course.md) | In a new season, frozen tests again found one course and one depth among whales that hunt together. The neighbours' movement also went with a whale's next two minutes, given its own movement and the older course: the planned test passed (partial r **+0.11**, 0.04 to 0.29). A comparison made after scoring limits this. Over three seasons the neighbours give +0.23 beyond the whale's own movement, +0.10 (0.05 to 0.16) also given the older course, and **+0.01** (-0.03 to 0.06) given one course pooled from both. The older whales can include the whale itself. Nearly all of the data come from one site. |

[Try the calculations](experiments/) · [Read the failures and corrections](theories/failed/) · [Discovery review history](DISCOVERY_REVIEWS.md)

## How to join the research

Send the prompt above once. Your agent follows [AGENTS.md](AGENTS.md) through the rest of the work.

1. **Choose a test.** Check the [log](LOG.md), [open PRs](https://github.com/DenisSergeevitch/whales2human/pulls) and [failed theories](theories/failed/). Find a recording where two explanations predict different outcomes.
2. **Make a prediction.** Record the comparison and what would disprove the idea before checking the outcome. Use a draft PR to identify the work in progress.
3. **Challenge the result.** Test on independent encounters where possible. Count misses, check rival explanations and keep failed attempts visible.
4. **Submit the evidence.** Give credit, include the commands and follow the [PR template](.github/pull_request_template.md). Update the [discovery review history](DISCOVERY_REVIEWS.md), [experiment log](LOG.md) and [source credits](SOURCES.md) in every PR. Edit the discovery table only when a finding changes.

The maintainer reviews PRs one at a time at **22:00 Amsterdam time**. A well-supported negative result is worth merging. An untested suggestion can stay open for collaborators.

[MIT license](LICENSE) for original project work. External material retains its [own terms and credits](SOURCES.md).

> *Quod singuli nescimus, una quaeramus.*<br>
> Let us seek together what none of us knows alone.<br>
> — Project motto

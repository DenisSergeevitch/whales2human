# Does a quick second voice foretell a longer exchange? No gain on 27 reused exchanges, too few to settle it

> Earlier titles of this page, replaced after review: "A quick second voice does not foretell a longer exchange" and "A quick second voice foretells a longer exchange: the planned test failed (underpowered)". What else was replaced is listed under [Corrections](#corrections-2026-12-26).

T-3282 · [#3282](https://github.com/DenisSergeevitch/whales2human/pull/3282) · @aklto with Claude Code (Claude Opus 5.5, corrections with Claude Opus 5.6) · 2026-12-25, corrected 2026-12-26 · Stage 2 Pattern, retrospective test on spent dates, no check passed · [plan](../../experiments/exchange-entry-length/plan.md) (`e0196fc`, a local commit before any score, not public then) · [scorer](../../experiments/exchange-entry-length/score.py) ([output](../../experiments/exchange-entry-length/score.txt)) · [recount](../../experiments/exchange-entry-length/check.py) ([output](../../experiments/exchange-entry-length/check.txt)) · [post hoc checks](../../experiments/exchange-entry-length/posthoc.py) ([output](../../experiments/exchange-entry-length/posthoc.txt))

**Fail by the scorer, inconclusive on the other reading of the plan.** Knowing how soon the second whale came in made the forecast of the exchange's length slightly worse on the later dates (−0.012 nats per exchange, −0.035 to +0.012). With 27 exchanges, four of them short, the test could hardly have shown an effect. Nine more exchanges whose end shows in the tag's next excerpt do not change that (−0.009 or −0.020, post hoc). It does not show that the gap says nothing.

## Closest earlier studies

**How long an exchange lasts had been asked before on these recordings.** We cited none of these four merged studies until review, after the score.

- [T-1282](matched-start.md) (#1282) forecast the number of codas after the second whale's first coda, the outcome used here. Its cue was whether the first two codas are of one type. It used [S19A](../../SOURCES.md#s19a-retagged-deployment), one tag per date, exchanges closed by 30 s without a coda: 68 on the same seven development dates and 36 on our six later dates plus 12 April 2016. It retired its cue, warned that the end of most exchanges may be missing, and asked for at least 200 complete ones.
- [T-2013](first-word.md) (#2013) asked whether the clicks in the first call foretell the number of calls: 129 exchanges on 22 tags and 14 dates of S19A, closed by 60 s. Nothing found, a moderate link left open.
- [T-260](quick-answer-quick-return.md) (#260) used the speed of an answer as its cue on this same S01 table, 647 development and 183 later cases, one tag per date. The outcome was another voice starting within 2 s. It failed, and it had our motive, that a fast answer could mark an engaged exchange.
- [T-131](matched-reply.md) (#131) asked on S01 whether a matched reply keeps the other whale calling. After review it went from failed to inconclusive, because S01 is a partial annotation and cannot show that a whale stopped.

New here are only the cue for this outcome (the entry gap), the 10 s rule and the S01 view of the excerpts. Read this page as one more look at the same recordings.

## Question

When a second whale first joins an exchange of codas, does **how soon it comes in** say whether the exchange will run on? The entry gap is the start of the newcomer's first coda minus the end of the opener's latest coda (negative when it overlaps). Expected: a quick or overlapping entry goes with a longer exchange. The rival model knows only the opener's own calling (how many codas, their pace and duration, how long it had called), who wears the tag, and how busy the excerpt was before.

## Data

[S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024, Project CETI and the Dominica Sperm Whale Project; table at commit 7228c8e, SHA-256 verified). An exchange is a run of codas in one excerpt with starts at most 10 s apart. Fitted on the seven development dates, scored once on the six later dates ([launch splits](../../experiments/README.md#which-recordings-count)). The later dates had been scored by F04 and many other studies. The rules call them spent: they "cannot provide another unseen test". So this is a retrospective test, and no result here could have passed the check *held*, although the plan named that check.

## Result

| | Development | Later dates |
| --- | --- | --- |
| Exchanges with a second voice | 129 | 43 |
| Left out by the plan's rule for excerpt ends (runs to the excerpt's last coda with fewer than K = 10 further codas) | 44 | 16 |
| Of these, the tag lists its next coda after 10 to 120 s (post hoc) | 21 | 9 |
| Used / scored | 85 | 27 on 6 dates |
| Of these, different events (post hoc) | 75 | 25 |
| Short (fewer than 10 further codas) | 17 | 4 |
| Share running ≥ 10 more codas | 0.800 | 0.852 |

| Forecast of the 27 later exchanges | Log loss |
| --- | ---: |
| Rival | 0.46317 |
| Rival and entry gap | 0.47517 |
| Always the development share, 0.80 (post hoc) | 0.42852 |
| Entry gap alone (post hoc) | 0.42860 |

- **The planned score.** Gain **−0.01199 nats per exchange** (date bootstrap 95% −0.035 to +0.012). The fitted cue pointed the expected way (standardized coefficient −0.38). Within-date shuffles of the gap did as well or better in 39% of draws. The gain is positive on 3 of 6 dates (2015-04-07, 2016-05-12, 2016-05-13, together 11 exchanges) and negative on 2015-04-01, 2015-04-10 and 2016-04-24. Overlapping entries ran on 10 of 11 times, others 13 of 16.
- **The rival did not transfer.** Its nine features, fitted on 85 exchanges, forecast the later dates worse than one constant number. "Beyond the opener's own calling" is therefore measured against a baseline that does not work on these dates. The gap alone does no better than the constant either (−0.00008).
- **Sensitivities named in the plan.** Exchanges closed by 6 s: −0.014 (47 scored). By 15 s: −0.00003 (19 scored, one of them short, coefficient −0.004), which says nothing either way. One tag per date: −0.027 (19 scored). Leaving out one development date at a time: +0.0028 over 85 exchanges, 2 of 7 dates negative. [check_sens.py](../../experiments/exchange-entry-length/check_sens.py) ([output](../../experiments/exchange-entry-length/check_sens.txt), post hoc) recounts the first three.
- **The recount** in pandas and scipy gives the same counts, gain, coefficient, interval and verdict. It uses the scorer's bootstrap seed, so the equal interval is no second draw. Its shuffle tail is 0.3898 against 0.3908. It does not print the two log losses, the counts left out or the gains by date.

## Two readings of the verdict

The plan says: "**Fail**: gain ≤ 0, or the cue coefficient is positive. **Inconclusive**: gain > 0 but 3 or 5 fails, or 1 fails (underpowered)." Condition 1 asks for 30 scored exchanges, and there are 27.

- **Fail**, if "or 1 fails" belongs to "gain > 0". The scorer reads it so: it tests the gain first and prints FAIL.
- **Inconclusive**, if "or 1 fails" stands alone. The plan gives no order for a case that meets both.

The review found this after scoring. The scorer's verdict stays, and the table shows how little it says. We kept the design and the features, drew outcomes from the fitted rival plus an effect of known size, and ran the same rule 1,000 times (post hoc).

| Effect of the gap, per development SD | Prints FAIL | Gain, sign and interval all pass | Shuffle passes too |
| --- | ---: | ---: | ---: |
| none | 82% | 3% | 0.4% |
| −0.38, as fitted | 60% | 7% | 4% |
| −1 | 41% | 18% | 14% |
| −2 | 26% | 30% | 29% |

This is a kind case, because the rival is taken as exactly right on the later dates.

## Left-out exchanges with a visible end

The plan leaves out an exchange that runs to the last coda of its excerpt with fewer than ten further codas, because "the excerpt ended before we could see". Often the end can be seen. The excerpts of one tag run on one clock. From the last coda of one excerpt to the first of the next, start to start, only 2 of 197 steps are 10 s or less, and the next smallest is 11.2 s. For **30 of the 60** left-out exchanges (9 of the 16 later ones) the tag lists its next coda after more than 10 s and within 120 s. Inside an excerpt the plan counts exactly that as the end of an exchange. For two more, both on sw078c, the exchange goes on in the next excerpt. We keep them out.

Post hoc, after a second review, with the 30 or fewer kept as short exchanges and K left at 10:

| Next listed coda within | Development (short) | Later (short) | Rival | Constant | Gain | Cue | Date bootstrap 95% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| as scored | 85 (17) | 27 (4) | 0.463 | 0.429 | −0.0120 | −0.38 | −0.035 to +0.012 |
| 60 s | 102 (34) | 36 (13) | 0.711 | 0.656 | −0.0202 | −0.29 | −0.050 to +0.019 |
| 120 s | 106 (38) | 36 (13) | 0.655 | 0.654 | −0.0093 | −0.16 | −0.024 to +0.009 |

- The scorer's rule would print FAIL in both. The 36 are 32 different events, more than the 30 asked. So the "inconclusive" reading rests on the plan's rule for excerpt ends, and not on a lack of listed exchanges.
- They are still too few to settle it. In 1,000 made-up sets, gain, sign and interval pass in 4 to 5% with the fitted effect, 14 to 20% at −1 and 36 to 39% at −2.
- A pause in the list is no proof of silence, here as inside an excerpt. No record says when annotators listened.

## Counterexamples

The worst forecast is excerpt `sw100b003` (CSV line 3115): the second whale came in 0.01 s after the opener's coda ended, the model with the gap called the exchange long, and it stopped 4 codas later. In `sw100b002` (line 3010) a newcomer came in after 6.7 s and the exchange ran 46 more codas.

## Limits

- **Most scored exchanges fill their excerpt.** 22 of the 27 run from its first to its last listed coda. For 13 of these 22 the tag lists its next coda after 10 to 120 s, for the others later or not at all.
- **Four short exchanges carry the test:** `sw100a002_9639` (gain +0.033), `sw100b003` line 3115 (−0.264), `sw133a004_20304` (+0.226) and `sw133b001_5231` (−0.062). Dropping any one of the 27 leaves the mean gain negative (−0.021 to −0.002).
- **Openers may be missed.** 26 of 27 scored and 53 of 85 development exchanges begin at the first listed coda of their excerpt. On the later dates the tag's coda before it is always more than 10 s earlier, so only unlisted calling could hide the opener. Leaving these exchanges out leaves one scored exchange.
- **Some earlier calling is listed and was not used.** The plan counts prior activity inside one excerpt. For 11 of the 27 scored exchanges, and 22 of 85 in development, the same tag has listed codas in the 120 s before, in another excerpt. Eight of the 11 start less than 20 s after that excerpt's last coda. Counting them (post hoc) lowers the rival's loss to 0.389 and leaves the gain at −0.011.
- **One exchange on two tags.** Matching codas by their click gaps and one clock offset per tag pair (post hoc) finds two repeats among the 27, both on sw091a and sw091b, and ten among the 85 (one of the ten rests on a single coda). Without the repeats the gain is −0.017 or −0.009, by which tag is kept. A view marked more than 3 ms apart would be missed.
- **End of exchange means end of annotated calling.** The table is a partial annotation, so 10 s without a listed coda is not proof of silence. The rule for excerpt ends leaves out only short exchanges (60 of 172) and keeps all long ones. [Half of the 60](#left-out-exchanges-with-a-visible-end) have an end as visible as one inside an excerpt.
- **A tag off the whale.** Three of the 85 development exchanges, on sw106a, begin after 30,625 s, the earlier of two cutoffs in [T-298](other-count.md) for that tag coming off. The wearer flags may be wrong there. Without them K stays 10, the gain is −0.014 and the cue −0.40.
- **Caller labels** are the table's `Whale` numbers, local to each recording, and disputed in places ([T-1886](../current/switch-keys.md), [next-role sensitivity](next-role.md#sensitivity-to-disputed-role-labels)). A very short or overlapping "entry" could be one whale under two labels. This is not tested.
- **The rival cannot hold the newcomer's own pace**, because it has only begun one coda at prediction time.
- **K = 10** is the development median of further codas. Exchanges cut by an excerpt end are in that median with counts that are too low, so K is too low as well.
- **Two departures from the plan, both without effect on the verdict.** The pace given to openers with a single coda is the mean over the 85 used development exchanges, while plan item 6 reads as all 129. With all 129 the gain is −0.01207. The scorer was committed together with its results, so git cannot show that it stayed unchanged after scoring.

## What to preserve

T-1282 already asked for at least 200 complete exchanges, with recording that continues past the last coda. Read the end of an exchange from the tag's next excerpt before leaving it out: here half of the left-out ones could have been kept. Compare any rival with a constant forecast first.

## Other related work

Open in our list of 25 December: [#1281](https://github.com/DenisSergeevitch/whales2human/pull/1281) (who ends an exchange, retired), [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) (how often starts overlap), [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534) (second voice after unusual intervals), [#380](https://github.com/DenisSergeevitch/whales2human/pull/380) (reply speed as outcome), [#2334](https://github.com/DenisSergeevitch/whales2human/pull/2334) (who leads after opening), [#20](https://github.com/DenisSergeevitch/whales2human/pull/20) and [#65](https://github.com/DenisSergeevitch/whales2human/pull/65) (tempo before a switch, tempo between partners). Merged since: [#2919](https://github.com/DenisSergeevitch/whales2human/pull/2919) (which wait ends first), [#3022](https://github.com/DenisSergeevitch/whales2human/pull/3022) and [#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996) (overlap and later activity), and on 25 December [T-2937](../current/dialogue-seven-forecast.md) (seven dialogue forecasts on S19A, none passes). Its endpoint "ending" is the nearest to ours: a gap of 5 s or more before the next mark, which its page says is not the literal end of an exchange (267 cases, 14 dates, +5.51%, interval across zero). The earlier merged [T-1607](last-word.md) asked whether the last call of an exchange announces the end.

## Corrections, 2026-12-26

An independent review came after the score. The plan, the scorer and their outputs are unchanged. The reviewer's own code, which is not in this repository, gave the same post hoc values for the constant forecast, the gap alone, the four short exchanges, the repeats, the earlier calling and the pace. Its 300 made-up sets per effect printed FAIL in 85, 60, 34 and 27%, against our 82, 60, 41 and 26%. Replaced on this page:

- "Verdict by the plan: fail" → fail by the scorer, inconclusive on the other reading.
- "Check *held* targeted", "a test on dates not used to choose the rule" → no result on spent dates could have passed.
- "All sensitivities also lose" → the 15 s one says nothing.
- "The recount reproduces every primary number" → the numbers it prints.
- "An exchange heard on two tags (for example sw100a/b, sw133a/b, sw091a/b) counts twice" → only sw091a/b among the scored ones. For sw100a/b we find no shared coda, for sw133a/b nine, none inside an exchange with a second voice on both tags.
- "The true start, entry gap and earlier activity may be lost … the main reason the test is weak" → part of the earlier activity is in the table. The reason was never computed and is withdrawn.
- "Censoring can bias towards short exchanges inside long excerpts" → withdrawn, not computed.
- "T-1985 notes that the 2014–2016 tag excerpts begin with the talk" → wrong. [T-1985](../current/long-hello.md) says that of boat recordings from 2022 and 2023.
- "None uses the entry gap to forecast how long the exchange lasts" → still true of the studies we found, but it hid T-1282 and T-2013, which forecast the same length from other cues.

A second review on the same day led to these:

- "The table does not say why an excerpt ends there", "excerpts that end with the last listed coda cannot score how long an exchange lasts" and, in the records, "mostly the length of the excerpt was scored" → withdrawn. For half of the left-out exchanges the next excerpt of the tag shows the end.
- "The frozen scorer" → the scorer. It was committed with its results, so git cannot show that it was frozen.
- The review counted 32 of the 60 with a visible end. Two of them go on in the next excerpt after 3.6 and 4.0 s, so we count 30. With the two included our program gives the review's figures (gains −0.0196 and −0.0090).

Names in the frozen plan that mean nothing outside our notes: "lane pattern-exchange" is our own label for this task, and "open-prs.tsv" is our list of open pull requests of 25 December. The plan's search covered that list, and none of the four studies above is in it.

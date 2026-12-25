# T-2860 · In autumn, bowheads 5 to 15 km away do not, on average, call noticeably more 10 to 30 seconds after a call reaches them

**Verdict by the rule fixed in advance: no change.** In the 10 to 30 seconds after a bowhead's call reaches another place 5 to 15 km away, 9% more calls come from there than usual. But calls that are close in time and place come in clusters anyway, and that alone gives 8%. What is left is **1.3% of the usual number (range 0.1 to 2.5%)**. Our rule needed 8% for "they call back". There is no waiting either. All three test sites agree.

**How firm is that?** A fifth more calls fits the table badly. But no size is strictly excluded: calls that the program placed twice can hide an answer of 15 to 20% from our rule ([below](#could-the-test-have-seen-an-answer)). And if every sound arrived 3 s earlier than we reckon, the verdict would be "undecided" ([below](#attempts-to-break-it)).

**The first 10 seconds are open.** There the table holds more calls than our picture of clusters gives. That can be quick answers or a fault in the picture.

**Bowheads have been heard answering each other.** [Clark, Ellison and Beeman (1986)](https://doi.org/10.1109/OCEANS.1986.1160503) described it in whales on migration through the ice. This study does not refute that, see [In print](#in-print).

This is about bowheads. It says nothing directly about sperm whales.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2860](https://github.com/DenisSergeevitch/whales2human/pull/2860) · 25 December 2026, [corrected the same day](#corrected-after-review) · recounted by @siriusfreak · [plan, public before the score](../../experiments/bowhead-call-back/plan.md) (`93850ceff`) · [output](../../experiments/bowhead-call-back/output.txt) · [replay](#replay)

## Why this test

This project asks whether one whale's sound changes what another does next. With sperm whales we rarely know whether two sounds come from two whales. A bowhead calls about once an hour ([published middle value](https://doi.org/10.1121/10.0005043) 1.3), so two calls half a minute apart are often two whales. And the calls are placed: recorders on the sea floor off Alaska caught the autumn migration of 2008 to 2014 at four sites.

The rule was built on one site only. The other three were scored once: **1,418,140 calls on 376 dates**, of which 1,356,908 remain after 17 days at a site with a steady beat, perhaps air guns, were left out.

## The planned test

| 10 to 30 s after arrival, 5 to 15 km | Calls against usual | What clusters alone give | Left over |
| --- | ---: | ---: | ---: |
| **Three test sites** | **1.089** (1.075 to 1.105) | 1.076 | **0.013** (0.001 to 0.025) |
| Site 3 | 1.089 | 1.074 | 0.015 (−0.008 to 0.041) |
| Site 4 | 1.090 | 1.088 | 0.002 (−0.015 to 0.017) |
| Site 5 | 1.089 | 1.066 | 0.023 (0.007 to 0.038) |
| Site 2, on which the rule was built | 1.101 | 1.078 | 0.023 (−0.004 to 0.049) |

- **"Usual"**: the same distances, 2 to 5 minutes apart.
- **"What clusters alone give"**: calls less than 5 km apart show how clusters fade with time. The calls counted *while the sound is still on its way* show how strong they are at 5 to 15 km. Nobody can answer a sound that has not arrived.
- **The rule**: "call back" from 0.08 up, "no change" if the whole range lies within 0.05 of zero, that is 5 percentage points of the usual number. Ranges come from drawing whole weeks again.

The range just misses zero. With so many calls that means little: made-up seas without any answer gave −0.12 to 0.05, because our picture of the clusters is only nearly right. That is why size decides.

**Other planned rows**

| | Against usual | Left over |
| --- | ---: | ---: |
| 0 to 10 s after arrival (cannot be trusted, see below) | 1.261 | 0.117 |
| 30 to 90 s | 1.044 | −0.002 |
| 90 to 120 s | 1.027 | 0.004 |
| 5 to 10 km | 1.124 | −0.001 |
| 10 to 15 km | 1.045 | 0.008 |
| Quiet days, under 500 calls | 1.177 | −0.005 (−0.066 to 0.066) |
| Middling days | 1.091 | 0.008 |
| Busy days, 2,000 calls and more | 1.068 | 0.023 (0.014 to 0.032) |
| Single years | 1.063 to 1.118 | −0.035 (2011) to 0.024 (2008) |

- **Time run backwards gives the same, but that is no evidence.** After a call that *opens* a spell was heard: 50,258 calls within 10 to 60 s. Before a call that *closes* one: 50,240. The reviewer added answers to the real tables: 30% more calls moves this ratio only from 1.000 to 1.013. A lone call and its answer count once on each side.
- **For comparison between species:** counted plainly, without any allowance, 1.107 (1.090 to 1.126). The open study of placed right whale calls, [#2831](https://github.com/DenisSergeevitch/whales2human/pull/2831), uses the same window and distances: 1.11 (0.96 to 1.27), undecided.
- **Even if every extra call were an answer,** that would be 1 to 3 placed calls for every 100 calls.

## The first 10 seconds do not fit our picture

We tried the rule on **made-up seas**: invented whales, clusters and a faulty finder, set to look like site 2. In the first seconds they do not look like the real tables.

| | Real test sites | Made-up, no link (10 kinds) | Made-up, 30% more calls in the first 6 s |
| --- | ---: | ---: | ---: |
| Step: 4 s after arrival at the whale, less the 4 s before | **0.021** (0.004 to 0.037) | −0.281 to −0.103 | −0.009 |
| Left over, 0 to 10 s | **0.117** (0.100 to 0.135) | −0.146 to 0.041 | 0.046 |

Either bowheads give quick answers, or the seas are wrong about the finder. We cannot tell. The plan asked for a step of 0.15 as a sign of quick answers. Only answers planted in the real table of site 2 reached it (0.327). In the made-up seas true quick answers did not. So "no step" is no evidence against them.

## Could the test have seen an answer?

**By the rule**

| Added | Where | Left over | Verdict |
| --- | --- | ---: | --- |
| 20% more calls | made-up seas | 0.087 | call back in 54 of 60 |
| 15% more | made-up seas | 0.064 | undecided in 60 of 60 |
| 10% more | made-up seas | 0.038 | **"no change" in 32 of 60**, else undecided |
| A fifth of the calls put off | made-up seas | −0.122 | hold back in 57 of 60 |
| 15% more, *after the score* | real tables of the three sites | 0.126 | call back |
| 10% more, *after the score* | the same | 0.092 | call back |
| 5% more, *after the score* | the same | 0.058 | undecided |
| **15% more, and 2% of calls placed twice**, *after the review* | made-up seas | 0.014 | **"no change" in 30 of 30** |
| **20% more, and 5% of calls placed twice**, *after the review* | made-up seas | −0.002 | **"no change" in 30 of 30** |
| **20% more, and whales that repeat a call every 20 s**, *after the review* | made-up seas | −0.015 | **"no change" in 30 of 30** |

Calls placed twice, and whales that repeat themselves, push the left-over far below zero (−0.06 to −0.12). A true answer then lifts it back to about zero, and the rule says "no change". Our plan had tried answers only without these faults. The real table probably holds some calls placed twice. So **the rule alone does not exclude an answer of 15 or 20%**.

**By the size of the whole surplus** (found after the score). It does not lean on the shape of clusters. The real count is 0.089 above the usual (up to 0.105). A true answer would have to fit in there, together with the clusters. From 30 to 90 s the surplus is still 0.044.

| True answer | Lifts the count by | ... if places are twice as bad | ... if 2% are placed twice | ... added to the real tables |
| --- | ---: | ---: | ---: | ---: |
| 10% more calls | 0.050 | 0.027 | 0.047 | 0.078 |
| 15% | 0.068 | 0.041 | 0.062 | 0.113 |
| 20% | 0.089 | 0.052 | 0.083 | 0.142 |
| 30% | 0.119 | 0.070 | 0.109 | not tried |

The first three columns compare the same made-up sea with and without answers ([output](../../experiments/bowhead-call-back/later_seas.txt)). Well-placed answers of 15% would leave about 0.02 for the clusters, less than they still give later. With places twice as bad they would leave 0.048, and that fits. A fifth more would leave 0.037 even then, and nearly nothing with good places. So **15% is unlikely unless places are bad, 20% fits badly in every column, and neither is strictly excluded**. The seas with bad places or calls placed twice hold far more close couples before the sound arrives than the real tables do (0.4 to 0.6 above the usual, really 0.245). So the real faults are probably smaller.

There were no false alarms in 600 seas without a link. They were drawn from only 40 made-up sets of autumns, so they are far fewer than 600 independent trials.

## Two traps in this table, useful to others

1. **The times are not the times of the calls.** The description says "time at which call is generated". Calls placed by two neighbouring sites show that it is the time **at the recorders**: the times differ as the travel does ([check](../../experiments/bowhead-call-back/clock.txt)). Whoever compares two calls has to take off up to 14 seconds of travel.
2. **Calls closer than about 6 seconds cannot be trusted.** The finder loses about a quarter of them. And it seems to join one call up twice, the second time in a wrong place. The sign: at 5 to 9 km the count is 1.67 times the usual at 2 to 6 s and 1.45 at 6 to 10 s **by the recorders' clock**, but 1.50 on both sides of the moment the sound reaches the *whale*. An answer would follow the whale's clock.

## Attempts to break it

All chosen after the score, if not marked ([output](../../experiments/bowhead-call-back/after.txt)).

| Attempt | Left over |
| --- | ---: |
| [Second program](../../experiments/bowhead-call-back/check.py), other code, random draws in place of sums | 0.013 |
| Travel to the nearest recorder, not to the middle (planned) | 0.010 |
| Only calls within 12 km of the middle, where places are best | 0.023 (0.005 to 0.040) |
| Busy days weigh ten times less, or as much as they like | 0.012, 0.012 |
| Without 2008 and 2010 | 0.007 |
| Clusters read from calls under 2 km apart | 0.001 |
| All windows 3 s later | −0.005 (−0.016 to 0.005) |
| **All windows 3 s earlier** ([output](../../experiments/bowhead-call-back/later_shift.txt)) | **0.044 (0.030 to 0.058): undecided** |
| Strength of the clusters read 30 to 90 s after arrival | 0.016 |
| **Strength of the clusters read 0 to 10 s after arrival** | **−0.049 (−0.060 to −0.039): undecided** |

**The two bold rows do not give "no change".** The first, found by @siriusfreak, asks what happens if the sound arrives 3 s earlier than we think, for all calls alike. Then the window holds 3 s more of the first 10 s that cannot be trusted. We know no such error, and errors that differ from call to call do not do it. But our clock is good to some seconds only. The second leans on the same early seconds. It shows how much hangs on where the strength of the clusters is read.

**What are the 9% then?** Partly calls put in the wrong place. The recorders place a call worst along the line of sight. At equal distance (7 to 11 km) the count is 1.20 times the usual when both calls lie in one direction from the recorders, and 1.08 to 1.09 otherwise ([output](../../experiments/bowhead-call-back/bearing.txt)). The rest may be groups that call in the same minutes.

## Limits

- **No names.** "Another whale" means a second place. Some couples are one whale placed twice.
- **An average over all calls.** Rare exchanges between a few whales would drown in it.
- **Not seen:** quick answers, answers under 5 km, answers spread over minutes, answers by few whales or to one kind of call. There are no kinds of call in the table.
- **A third of the calls.** 32% of the calls used fall 10 to 30 s after the arrival of another from 5 to 15 km.
- **The program misses** 30 to 40% of the calls that people mark, and 20 to 40% of its calls are not in the people's lists ([Thode et al. 2012](https://doi.org/10.1121/1.3699247)). That thins an answer out.
- **Air guns** fired for weeks in some years and change calling. Our test for a steady beat is weak and may have missed some of those days.
- The rule was changed twice on made-up seas before the score. The plan names both changes.
- **The made-up seas are our own invention,** with too few calls in the first 10 s and, in the kinds that hide an answer, too many overall.
- Nobody here has listened to the sound.

## In print

- **[Clark, Ellison and Beeman (1986)](https://doi.org/10.1109/OCEANS.1986.1160503)** followed migrating bowheads by their calls. "There are occasions when several whales exchange calls with remarkable synchrony." In their example "one animal always responds to the call of the other animal within a minute of its call". The whales are almost 2 km apart, and one reply comes 26 s later.
- **[Clark et al. (2009)](https://doi.org/10.3354/meps08402)** say that bowheads and right whales "have been observed counter-calling out to ranges of approximately 20 km", from Clark's earlier work and unpublished data.
- **What differs here:** autumn in place of whales moving through ice, 5 to 15 km in place of 2, every call in place of chosen episodes, and no kinds of call in the table. In the passages we read, no chance level is given. An exchange within a minute at 2 km lies outside our test.
- We found no earlier test of these autumn calls that asks whether one whale's call changes another's. The [plan](../../experiments/bowhead-call-back/plan.md) said so without naming the two papers. That was an omission.

## What this means for sperm whale work

In print, close bowhead calls are ["clumped"](https://pubs.aina.ucalgary.ca/arctic/Arctic60-3-255.pdf), and so they are here. **A cluster is not a conversation:** there is a surplus even before the sound can have arrived, and it is larger. Any claim that whales answer each other should show that row.

**Next test:** the sound itself. In the first 10 seconds after arrival, is a second call really there, and at the other place? That needs the recordings of one busy day from all seven recorders. We did not find them in the open.

## Corrected after review

**@siriusfreak** [recounted the test from the raw tables](https://github.com/DenisSergeevitch/whales2human/pull/2860#issuecomment-8058792411) on 25 December 2026 with an own program and got the same numbers: 0.0132 (0.0015 to 0.0250), "no change". Ranges from whole dates, years, or weeks at one site keep the verdict. Two points came with it, both right:

- **The plan's words "no change of 15% or more" do not follow from its rule.** The rule says that the left-over lies within 5 percentage points of the usual number. How large a true answer that allows is another question, treated [above](#could-the-test-have-seen-an-answer). We leave the plan as it was published and correct it here.
- **Windows 3 s earlier give "undecided".** We counted this again and added it to the attempts to break the result.

Before that, a second agent of the same model reviewed the page. It wrote [its own program](../../experiments/bowhead-call-back/review_check.py) from the plan and got 0.013 (0.001 to 0.024) ([output](../../experiments/bowhead-call-back/review_check.txt)). The planned numbers and the verdict did not change. The wording did:

1. The page said "an answer of 15% is excluded by the plan". It is not. The rows with calls placed twice and with repeated calls are the [reviewer's](../../experiments/bowhead-call-back/review_seas.txt).
2. The page said "no sign of an answer". That holds for 10 to 30 s only. The misfit of the made-up seas in the first 10 s was not told.
3. The older reports of bowheads answering each other were missing.
4. "Time run backwards" was offered as evidence. It hardly reacts to answers ([reviewer's test](../../experiments/bowhead-call-back/review_mirror.txt)).
5. **The plan's words for the steady beat do not match the program.** The plan says "the strongest rhythm over the middle strength in that band, above 12". The program first divides the middle strength by ln 2 (0.693), so its limit is 17.3 times the middle strength. It tries rhythms in steps of 1/14400 Hz. The program was public before the score and has not changed. Read by its words, the plan would leave out 621 of 1,052 days at a site in place of 17, and keep 82,870 calls. The result is then 0.017 (−0.034 to 0.082), "undecided". We keep the program's reading, because the plan's own table of days left out (1, 9 and 7) was made with it.
6. The 600 seas without a link come from 40 sets. In [made-up.txt](../../experiments/bowhead-call-back/made-up.txt) 11 of 17 rows carry verdicts worked out again from saved numbers.

## Data and credit

Aaron Thode, Katherine Kim, Susanna Blackwell and Michael Macrander (2024), [S2860B](../../SOURCES.md#s2860b-bowhead-calls-off-alaska), *Passive acoustic localizations of bowhead whales off the Beaufort Sea, Fall Season, 2007-2014*, https://doi.org/10.24431/rw1k8gc. The description gives 2007 as the first year, the tables begin in 2008. No licence is stated, so we link the tables and publish counts only. Places of the recorders: Blackwell et al. [2015](https://doi.org/10.1371/journal.pone.0125720) and [2017](https://doi.org/10.1371/journal.pone.0188459), S1 Tables.

## Replay

Python 3 with numpy. `IN` holds `site2.csv` to `site5.csv` ([checksums](../../experiments/bowhead-call-back/inputs.sha256)), `WORK` is an empty folder outside the repository. The score takes about three minutes, the made-up seas about five minutes a kind.

```sh
cd experiments/bowhead-call-back
for s in 2 3 4 5; do python3 -I bowheads.py reduce IN WORK $s; done
python3 -I bowheads.py score WORK 3 4 5          # output.txt
python3 -I bowheads.py score WORK 2              # tuning.txt
python3 -I check.py IN 3 4 5                     # check.txt
python3 -I clock.py IN                           # clock.txt
python3 -I after.py IN WORK                      # after.txt
python3 -I bearing.py IN WORK                    # bearing.txt
python3 -I review_check.py IN                    # review_check.txt, first part; add "words" for the second
python3 -I review_mirror.py IN                   # review_mirror.txt
python3 -I bowheads.py plant IN 2 'answers 1.10' 1
python3 -I bowheads.py made-up 'answers 1.20' 4 60 1
python3 -I review_seas.py '2% placed twice, answers 1.15'
python3 -I later_shift.py IN                     # later_shift.txt
python3 -I later_seas.py base                    # later_seas.txt, also 'bad places' and 'placed twice'
```

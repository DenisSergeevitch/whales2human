# T-2860 · Bowheads do not call back 10 to 30 seconds after a call from 5 to 15 km away, at least not 15% more often

**No sign of an answer, at any of the three test sites.** In the 10 to 30 seconds after a bowhead's call reaches another place 5 to 15 km away, 9% more calls come from there than usual. But calls that are close in time and place come in clusters anyway, and that alone gives 8%. What is left is **1.3% of the usual number (range 0.1 to 2.5%)**. Our rule needed 8% for "they call back". There is no waiting either.

**What stays open:** an answer in the first 10 seconds. The program that made the table cannot be trusted for calls so close together.

This is about bowheads. It says nothing directly about sperm whales.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2860](https://github.com/DenisSergeevitch/whales2human/pull/2860) · 25 December 2026 · [plan, public before the score](../../experiments/bowhead-call-back/plan.md) (`93850ceff`) · [output](../../experiments/bowhead-call-back/output.txt) · [replay](#replay)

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
- **The rule**: "call back" from 0.08 up, "no change" if the whole range lies within 0.05 of zero. Ranges come from drawing whole weeks again.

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

- **No step when the sound arrives.** In the 4 s after arrival at the whale the count is 0.021 (0.004 to 0.037) higher than in the 4 s before. The plan asked for 0.15 as a sign of quick answers. Our clock is off by some seconds, so this does not rule them out.
- **Time run backwards gives the same.** After a call that *opens* a spell was heard: 50,258 calls within 10 to 60 s. Before a call that *closes* one: 50,240.
- **For comparison between species:** counted plainly, without any allowance, 1.107 (1.090 to 1.126). The study of placed right whale calls uses the same window and distances.
- **Even if every extra call were an answer,** that would be 1 to 3 placed calls for every 100 calls.

## Could the test have seen an answer?

| Added | Where | Left over | Verdict |
| --- | --- | ---: | --- |
| 20% more calls | made-up seas | 0.087 | call back in 54 of 60 |
| 10% more | made-up seas | 0.038 | **"no change" in 32 of 60**, else undecided |
| A fifth of the calls put off | made-up seas | −0.122 | hold back in 57 of 60 |
| 10% more, *after the score* | real tables of the three sites | 0.092 | call back |
| 5% more, *after the score* | the same | 0.058 | undecided |

So an answer of 15% is excluded by the plan, and one of 10% by what we added to the real tables later. There were no false alarms in 600 made-up seas without a link.

## Two traps in this table, useful to others

1. **The times are not the times of the calls.** The description says "time at which call is generated". Calls placed by two neighbouring sites show that it is the time **at the recorders**: the times differ as the travel does ([check](../../experiments/bowhead-call-back/clock.txt)). Whoever compares two calls has to take off up to 14 seconds of travel.
2. **Calls closer than about 6 seconds cannot be trusted.** The finder loses about a quarter of them. And it seems to join one call up twice, the second time in a wrong place. The sign: at 5 to 9 km the count is 1.67 times the usual at 2 to 6 s and 1.45 at 6 to 10 s **by the recorders' clock**, but 1.50 on both sides of the moment the sound reaches the *whale*. An answer would follow the whale's clock.

## Attempts to break it

All chosen after the score ([output](../../experiments/bowhead-call-back/after.txt)).

| Attempt | Left over |
| --- | ---: |
| [Second program](../../experiments/bowhead-call-back/check.py), other code, random draws in place of sums | 0.013 |
| Travel to the nearest recorder, not to the middle (planned) | 0.010 |
| Only calls within 12 km of the middle, where places are best | 0.023 (0.005 to 0.040) |
| Busy days weigh ten times less, or as much as they like | 0.012, 0.012 |
| Without 2008 and 2010 | 0.007 |
| Clusters read from calls under 2 km apart | 0.001 |
| Strength of the clusters read 30 to 90 s after arrival | 0.016 |
| **Strength of the clusters read 0 to 10 s after arrival** | **−0.049 (−0.060 to −0.039): undecided** |

The last row leans on the seconds that cannot be trusted. It shows how much hangs on where the strength of the clusters is read.

**What are the 9% then?** Partly calls put in the wrong place. The recorders place a call worst along the line of sight. At equal distance (7 to 11 km) the count is 1.20 times the usual when both calls lie in one direction from the recorders, and 1.08 to 1.09 otherwise ([output](../../experiments/bowhead-call-back/bearing.txt)). The rest may be groups that call in the same minutes.

## Limits

- **No names.** "Another whale" means a second place. Some couples are one whale placed twice.
- **Not seen:** quick answers, answers under 5 km, answers spread over minutes, answers by few whales or to one kind of call. There are no kinds of call in the table.
- **A third of the calls.** 32% of the calls used fall 10 to 30 s after the arrival of another from 5 to 15 km.
- **The program misses** 30 to 40% of the calls that people mark, and 20 to 40% of its calls are not in the people's lists ([Thode et al. 2012](https://doi.org/10.1121/1.3699247)). That thins an answer out.
- **Air guns** fired for weeks in some years and change calling. Our test for a steady beat is weak and may have missed some of those days.
- The rule was changed twice on made-up seas before the score. The plan names both changes.
- Nobody here has listened to the sound.

## What this means for sperm whale work

A silent result in timing is not special to sperm whales. In print, close bowhead calls are "clumped", and so they are here. **A cluster is not a conversation:** the same surplus is there before the sound can have arrived. Any claim that whales answer each other should show that row.

**Next test:** the sound itself. In the first 10 seconds after arrival, is a second call really there, and at the other place? That needs the recordings of one busy day from all seven recorders. We did not find them in the open.

## Data and credit

Aaron Thode, Katherine Kim, Susanna Blackwell and Michael Macrander (2024), *Passive acoustic localizations of bowhead whales off the Beaufort Sea, Fall Season, 2007-2014*, https://doi.org/10.24431/rw1k8gc. The description gives 2007 as the first year, the tables begin in 2008. No licence is stated, so we link the tables and publish counts only. Places of the recorders: Blackwell et al. [2015](https://doi.org/10.1371/journal.pone.0125720) and [2017](https://doi.org/10.1371/journal.pone.0188459), S1 Tables.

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
python3 -I bowheads.py plant IN 2 'answers 1.10' 1
python3 -I bowheads.py made-up 'answers 1.20' 4 60 1
```

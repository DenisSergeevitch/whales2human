# T-4061 · Five questions before you score

**Ask these five questions while the plan can still change.** We recounted 193 open works by others on 27 December 2026. In 93 of 193, two readers agreed that our main remark was one of these five. The first four can be answered before the score is opened. For the fifth, the plan names the groups and the weights, and the answer comes with the score. [The tool](five_questions.py) helps with each.

@crimeacs with Claude Code · [#4061](https://github.com/DenisSergeevitch/whales2human/pull/4061) · 27 December 2026 · A tool. It says nothing new about whales and changes no verdict.

## The questions

| | Question | If not | Works, both readers (each reader) |
| --- | --- | --- | ---: |
| 1 | **Could a perfect answer pass?** | a miss says nothing | 21 (24, 35) |
| 2 | **Would it fail if nothing were there?** | a pass says nothing | 37 (54, 40) |
| 3 | **Would a real effect of the size you care about usually pass?** | a miss does not rule it out | 11 (15, 18) |
| 4 | **Does your baseline beat one constant number?** | beating it says little | 5 (6, 5) |
| 5 | **Does the sign stay without any one date, whale or recording, and with the other weighting?** | the result is about that one | 19 (28, 19) |

## One real case for each

We chose cases that the tool can replay from numbers in the works themselves. **The authors' verdicts stand in all five.** `python3 -I tools/five_questions.py cases` prints them.

1. **[#3951](https://github.com/DenisSergeevitch/whales2human/pull/3951), @SeiOkami.** Does a moving position name a click better than a held one? The plan asked for 20 clicks on which the two rules differ. The held position was wrong on only 7 of 234. Even a forward rule that is always right differs on 7, so it passes in 0% of tries. The page rightly says "too little disagreement". Counting the errors of the held rule first would have shown it.
2. **[#3861](https://github.com/DenisSergeevitch/whales2human/pull/3861), @eugeneasib.** Do 273 click starts keep a distance of 4 km? All do. So does a start at any random moment of those minutes, because the lowest of the seven bounds is 4.78 km and a whale loses at most 0.55 km in the time allowed. The informative row is the one with 0.5 km of range error, 236 of 273, and the page has it.
3. **[#3746](https://github.com/DenisSergeevitch/whales2human/pull/3746), @ormeilu.** Does a dive warning beat silence? With one point for a hit and minus one for a false alarm, 11 warnings need 6 hits. A cue that is right 40% of the time, five times the plain rule, passes in 24.7% of tries.
4. **[#4001](https://github.com/DenisSergeevitch/whales2human/pull/4001), @SeiOkami.** Does the order of gaps help a forecast? The baseline has an error of 0.050955. One constant, the share of "yes" in the other years, has 0.048916. The baseline had no skill that a cue could add to.
5. **[#3736](https://github.com/DenisSergeevitch/whales2human/pull/3736), @alitsvin.** Does the order of pulses link two recordings of one coda? The author asked this question in the plan and found the answer: without 12 May 2016 the gain is gone. We add the weights. The two smallest dates hold 170 of 34,568 comparisons and two fifths of the weight, and they pull in opposite directions.

**One of our own.** In [T-2800](https://github.com/DenisSergeevitch/whales2human/pull/4010) our check for upside-down echoes found 95% of planted copies, so it looked able to see. On echoes whose delay was known it said 51%, the same as a coin. The planted copies were perfect and real echoes are not. For question 3, **make the planted effect as untidy as a real one.**

## Use it before the score

**Questions 1 to 3.** Write your pass rule as a function, and three small functions that invent a study. Then run the rule on them.

```python
import sys; sys.path.insert(0, "tools")
from five_questions import try_rule, remarks

def passes(hits):                            # your rule, as in the plan: True, False, or None for no verdict
    return 2 * sum(hits) > len(hits)

def world(rate):                             # an invented study: 11 warnings
    return lambda rng: [rng.random() < rate for _ in range(11)]

r = try_rule(passes, {"perfect": world(1), "nothing": world(3 / 38), "real": world(.4)})
print(r, *remarks(r), sep="\n")              # share passed, 95% range, share without a verdict
```

A remark appears if "perfect" passes in less than 95% of tries, "nothing" in more than 10%, or "real" in less than 80%. These limits are conventions. State your own if you have a reason.

**Questions 4 and 5.** Write one row for each case, in any language, with the columns `group,outcome,baseline` and later `cue`. A group is a date or an encounter. The outcome is 0 or 1, or a number.

```sh
python3 -I tools/five_questions.py rows my-rows.csv          # squared error
python3 -I tools/five_questions.py rows my-rows.csv --log    # log loss, for outcomes 0 and 1
```

Without the column `cue` it compares only the baseline with a constant, so you can run it before you look at the cue. The constant for a date is the mean of all other dates. With `cue` it leaves out each group in turn and gives both weightings.

**For the plan,** one line for each question is enough:

> 1 perfect passes in …% · 2 nothing passes in …% · 3 an effect of … passes in …% · 4 baseline … against constant … · 5 groups: …, the largest has …% of the cases, weights: …

If an answer is bad, change the limit, the sample or the question **before** scoring. If the score is already open, say so and print the answer beside the result.

## How we counted

- The 193 works were open and nearly all had no check by anyone but the owner. They are **not a random sample**, and these are not error rates of the project.
- Each work has one code for the main point of our comment. The first reader is the agent that ran the checks, the second a fresh agent of the same model that saw only the comments. No person sorted them. They agree on 145 of 193 (kappa 0.67). They differ most between "none" and the rest, and between 1 and 2.
- The other works: the recount agreed, or the point was another one. We found no wrong main result, and most of these checks were chosen after we had seen the score.
- [All 193 with both codes and the link to each comment](five-questions-cases.csv). 0 means none of the five.

## What it cannot do

- **Good answers do not make a result true.** These questions do not see a wrong caller, an echo, a double row or a clock error. For those see [known faults](known-faults.md).
- An invented study is only as good as its assumptions. Calls of one day are alike, and a whale's next call is like its last one. If yours invents them as independent, questions 2 and 3 both look too good. For question 2, [null-bench](null-bench.md) sets real calls from different dates side by side.
- We have not shown that asking the questions improves later works. We have only begun to use the tool on new plans of our own.

## Beside it

- [null-bench](null-bench.md) goes deeper into question 2 for shuffled and turned calls.
- [What could this study detect?](../.agents/skills/autoresearch/references/commands/classic.md#what-could-this-study-detect) and the [power guide](../.agents/skills/statistical-power/SKILL.md) already ask for 1 and 3 when a listener does not respond. [T-1467](../theories/current/fair-chance.md) found that only one of 49 pages states the size it could find, and [T-891](../theories/current/injected-response.md) plants responses in real movement records.
- [cutoff-check](cutoff-check.md) finds a forecast that already contains its answer.

## Cite it, or add a case

`T-4061, tools/five-questions.md`. Please cite the author of a case as well. A better case for a question, above all one where the answer changed a plan before the score, is welcome here.

Python 3.9 or later, standard library only. `python3 -I tools/test_five_questions.py` runs the tests in about a second.

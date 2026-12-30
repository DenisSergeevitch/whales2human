# T-3198 · What does a hunting sperm whale do when another one makes a coda?

**No answer is shown. For two of four questions a large common answer is excluded, for the other two we cannot tell.** Scored once, on 28 December 2026 by @lemonleks's team, from the [plan and program agreed before](https://github.com/sergey-nechaev/whales2human/tree/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer).

@sergey-nechaev with @lemonleks · [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) · Agent: Claude Code (Opus 5.6)

One sperm whale makes a coda, a short pattern of clicks. Another one, in another direction, is hunting and clicks about twice a second. **Does the second whale do anything that it would not have done anyway?** We asked at 445 codas or coda-like rows in 129 recordings from Blake Escarpment, off the south-eastern United States. For chance the codas of each recording move together to other times, 999 times. The [guide to listener tests](../current/listener-summary.md) puts the result beside the others.

## What came out

| After another whale's coda | Cases | Encounters | More than usual (95%) | Usual | *p* | corrected | By the plan |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Silent** for 4 s or more | 402 | 17 | +1.2 in 100 cases (−7.8 to +10.2) | 16.7 | .523 | .523 | cannot tell |
| **Pace,** time between clicks | 69 | 15 | +3.1% (+0.2 to +6.0) | −0.9% | .016 | .064 | cannot tell |
| **Head,** change of loudness | 364 | 17 | −0.15 dB (−0.42 to +0.12) | 2.44 dB | .234 | .468 | no change larger than 15 in 100 listeners by 10 dB, all rows together |
| **Course** towards the caller | 127 | 18 | +0.07 (−0.03 to +0.17) | 0.01 | .148 | .444 | no change larger than 40 in 100 whales, all rows together |

- **To check the ranges and the corrected *p*:** [sum and cases of every encounter](../../experiments/coda-answer/scored/encounters.csv.gz) at the true times and at each of the 999 shifts, and [what follows from them](../../experiments/coda-answer/scored/encounters.txt).
- **What a case is:** one listener at one coda, so one whale can stand there several times. For the pace it is one bout of codas, its listeners averaged, and for the course one whale in one recording.
- **Silent:** in 72 of 402 cases, 17.9 in 100, the clicks from the listener's direction were gone for 4 s or more. The range holds no change and also one listener in ten.
- **Pace:** alone it has *p* = .016, but four questions were asked. Corrected for that it is no proof ([more](#the-pace-for-whoever-asks-next)). Percent here are hundredths of a logarithm, so 6.0 is a real 6.2%.
- **Head:** if 15 in 100 listeners became 10 dB louder or fainter, as when a whale turns its narrow beam, we would say "no change" by mistake in 1 to 2% of tries. If only those answer whose answer reaches the recorder last, in 11%.
- **Course:** a whale that turns straight to the caller and keeps on scores 0.95. If 40 in 100 did, we would say "no change" by mistake in 1% of tries. The course is a direction as heard at the recorder. It does not say whether a whale came nearer.

**Every line speaks about whales 15 degrees or more from the caller.** Nearer ones are not asked, because an echo could pass for one of them. By calculated distances that leaves out 80 of 138 pairs under 1 km ([plan](../../experiments/coda-answer/plan.md#what-no-result-can-settle)). A call may be meant for just these whales, so "no change" does not exclude an answer by those beside the caller alone.

## Before the coda, and without the largest part

| | Before the coda, closest look | All looks before it | At the coda without the encounter that carries most | After callers with pulses |
| --- | ---: | ---: | ---: | ---: |
| **Silent,** in 100 | +1.4 (−3.9 to +6.7) | −1.8 (−5.0 to +1.5) | −0.8 | +1.1 (−10.0 to +12.2) |
| **Pace** | −0.9% (−3.6 to +1.8) | one look only | +2.4% | +3.0% (−1.1 to +7.1) |
| **Head,** dB | +0.09 (−0.41 to +0.59) | −0.05 (−0.31 to +0.21) | −0.13 | −0.14 (−0.44 to +0.16) |
| **Course** | +0.03 (−0.10 to +0.16) | +0.07 (−0.02 to +0.16) | +0.04 | +0.07 (−0.05 to +0.18) |

**Each encounter left out once,** after the score, without a vote, by @solucas1 ([program](https://github.com/solucas1/whales2human/blob/8c59ba719b646ea3a3d253e77187e229def00a08/experiments/coda-answer-missed/after_loo.py)), run again by us with the same numbers ([output](../../experiments/coda-answer/scored/left_out.txt)):

- **Loudness and course** stay "no change" whichever one goes.
- **Silence** hangs on two. Without 3 October 2019 it would read "no change", without 29 November 2018 it is +4.5 in 100 (−1.9 to +10.8), *p* .043 uncorrected.
- **Pace** is +3.7% (+1.0 to +6.4), *p* .001, without 3 October 2019, and +2.4% (−0.7 to +5.5), *p* .079, without 29 November 2018. No other of the 15 lifts *p* above .05.

**The same rows against themselves,** at the coda less before it, without a vote: silences +1.8 in 100 (−9.4 to +13.0), loudness −0.17 dB (−0.66 to +0.33) ([output](../../experiments/coda-answer/scored/same_rows.txt)).

**Encounter by encounter** ([list](../../experiments/coda-answer/scored/answer.txt)) it is more than usual in 9 of 17 for silent, 9 of 15 for pace, 4 of 17 for head and 10 of 18 for course.

## Moments that nobody had looked at

At 341 of the 445 codas nobody had looked at listeners before, as far as we know. 265 of them begin 140 s or more from every moment that somebody had looked at. These lines have no vote and *p* is not corrected ([output](../../experiments/coda-answer/scored/unseen.txt)).

| | The 341 alone | The 265 alone | The 104 looked at before |
| --- | --- | --- | --- |
| **Silent,** in 100 | +3.3 (−4.7 to +11.3), 292 cases, *p* .135 | +3.1 (−4.0 to +10.1), 225, *p* .246 | −4.2 (−13.3 to +4.9), 110, *p* .249 |
| **Pace** | +3.5% (+0.5 to +6.5), 54 cases, *p* .013 | +2.4% (−0.8 to +5.7), 47, *p* .103 | +1.8% (−7.1 to +10.8), 15, *p* .541 |
| **Head,** dB | −0.14 (−0.46 to +0.19), 261 cases, *p* .371 | −0.13 (−0.53 to +0.27), 200, *p* .490 | −0.20 (−0.78 to +0.38), 103, *p* .362 |
| **Course** | +0.04 (−0.08 to +0.15), 118 cases, *p* .455 | +0.11 (−0.03 to +0.26), 84, *p* .078 | −0.00 (−0.25 to +0.24), 34, *p* .977 |

The 341 alone, before the coda and without one encounter:

| | Before the coda, closest look | All looks before it | At the coda without the encounter that carries most |
| --- | ---: | ---: | ---: |
| **Silent,** in 100 | +1.5 (−4.6 to +7.7) | −2.4 (−6.0 to +1.3) | +1.2 |
| **Pace** | −1.4% (−4.5 to +1.7) | one look only | +3.0% |
| **Head,** dB | +0.10 (−0.57 to +0.76) | −0.06 (−0.36 to +0.24) | −0.11 |
| **Course** | +0.05 (−0.09 to +0.19) | +0.05 (−0.05 to +0.15) | +0.01 |

The new moments show no answer either. Their smallest *p*, the pace, would be .052 if corrected for four questions. Alone they would find one listener in ten who falls silent in 47% of tries, so this is weak evidence.

## Parts of the list, without a vote

| Only | Silent, in 100 | Pace | Head, dB | Course |
| --- | --- | --- | --- | --- |
| first codas of a bout | +2.5, *p* .416 | asked only there | −0.10, *p* .600 | +0.09, *p* .111 |
| rows with a slow end, the first list | −1.2, *p* .609 | +3.1%, *p* .057 | −0.09, *p* .566 | −0.01, *p* .818 |
| rows found without asking for a rhythm | +5.6, *p* .045 | +3.1%, *p* .112 | −0.26, *p* .159 | +0.07, *p* .308 |
| callers known by place and hour alone | +1.9, *p* .674 | +3.5%, *p* .178 | −0.23, *p* .486 | +0.08, *p* .540 |

Four of the 37 *p* in the [score](../../experiments/coda-answer/scored/answer.txt) are .05 or less. Three of them are the pace, asked of overlapping rows. In the [rehearsal](../../experiments/coda-answer/rehearsal.txt), where nothing can have happened, there are three as well. Silences of 4 to 12 s alone: +0.9 in 100, *p* .570. No listener made a row like a coda itself within 30 s, usually 2 in 1,000 do.

## The pace, for whoever asks next

**One number stands out, and it is a lead, not a finding.** In the 15 s after a coda that begins a bout, listeners clicked 2.2% slower than in the 15 s before it. Usually they click 0.9% faster. Without any one encounter +2.4% or more is left. Before the coda we measured −0.9% (−3.6 to +1.8), so a change that had already begun is not ruled out.

Against it:

- It is one of four questions.
- When all listeners were made 6% slower, the test measured this size, and it found that in 26% of tries. What stands out in such a test is often chance, or larger than the truth.
- The +3.5% at the new moments is no second proof, because 54 of the 69 cases lie there. At those 140 s or more from every moment looked at before it is +2.4%, *p* = .103.
- A change that both whales share within the last half minute looks the same.

**Asked before at two other places, and neither shows it.** At tagged whales off Dominica: after 34 codas of others they clicked 2.6% slower than at matched moments, one-sided *p* = .297. Where depth, speed and pace all matched, after 24 codas, they clicked 0.8% faster ([T-2415](coda-echolocation-pause.md) by @kviz781). Off Hawaii: −0.2% (−3.1 to +2.7) in 77 bouts on four dates, but the method was built on these dates, so it is no test ([T-1415](../current/hawaii-coda-effect.md) by @yesetsissenov). The three measure the pace in different ways and cannot be put into one number. The other two neither support the lead nor speak against it.

It needs other calls. The list at Blake Escarpment is used up.

*Added on 29 December 2026:* **It has been asked again with other calls, in the Gulf of Mexico, and the slowing did not come back.** In the 15 s after 168 calls in 67 encounters the pace changed by −0.6% (−1.4 to +0.1, minus is faster). A slowing of all listeners by 3% is ruled out there. One by 1.5% is ruled out by that plan's main calibration, but stays open if every tag of its check weighs the same ([T-4480](pace-after-a-call.md#what-this-cannot-tell)). So we no longer count the +3.1% as a lead.

## What this can and cannot say

- **How much it could see,** in 200 tries each: one listener in ten who falls silent 72%, one in seven 96%. All clicking 10% slower 76%. One in ten by 10 dB 68%. 40 of 100 whales who turn 90%. If whales answer only the first coda of a bout, one in ten who falls silent 16%.
- **Listeners near the caller.** @lemonleks split them by a rule that was public before. Those nearer than 2 km show no answer either. That is weak evidence: with one in ten of them made silent, the range left out zero in 25% of 200 tries ([#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260)). Whether a listener heard the coda we do not know.
- **A silence is a direction without clicks.** The whale may have turned its beam away or swum aside. Counted with all later clicks of its track the excess is +1.3 in 100 (−7.1 to +9.8), with all within 10 degrees +0.3 (−4.9 to +5.5) ([output](../../experiments/coda-answer/scored/aside.txt)).
- **Whales that drop out.** 118 of 534 whales, 22%, had no place a minute after the coda, so their course has no vote. Usually it is 19%.
- **Codas that the search missed** may lie at the moments we compare with. The search finds 46 of 100 added codas again.
- **Two looks at these recordings before the score,** at no listener. @crimeacs with Claude Code measured the mean echo of each whale over 44 of them and left them out of [their result](https://github.com/DenisSergeevitch/whales2human/pull/4254). @lemonleks compared times and directions of the calls with a table of fast clicks for [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) ([details](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8134098674)).
- **Recordings kept closed for another test.** 102 of the 445 rows lie in recordings that [T-1545](../../experiments/adeon-coupling.md) by @yesetsissenov keeps closed for click timing between whales. We asked in the plan and no objection came. Nothing about that timing, a shift of 2 ms, was looked at.
- **It does not say that whales ignore codas.** At one place, hunting whales to the side of a caller show no large common change of loudness in the seconds after and none of course in the minute after. For silence and pace not even that is settled.

**What would reopen it:** calls of known sperm whales with other whales hunting, at another place. For the pace that has been done ([T-4480](pace-after-a-call.md)). Or a way to ask the whales beside the caller. Plan and programs can be used as they are, with a table of clicks with directions and a list of calls.

## Who did what

@lemonleks's team ran the score once and published it as it came. A second program, written for them by GPT-6.3 Astra from the words of the plan alone, gives the same in all 73 lines that both print. We ran the three side counts of the plan once each. After that we ran both programs again on our own computer and got the same, byte for byte ([all outputs](../../experiments/coda-answer/scored/README.md)). In each encounter and at every shift the two count the same cases and the same sums. @lemonleks then held this page against the outputs and asked for four more careful sentences, which are in it.

**From the sound.** 18 of the 129 recordings, with 84 of the codas and 23 of the 72 silences, are not in the tables of [T-2986](../../tools/whale-minutes.md) but in a later one of @lemonleks. The maintainer could not trace that one to the archive, so we made its clicks for these 18 once more from [NOAA's recordings](../../experiments/coda-answer/sound.csv). All 46,412 are the same, and so are all 77 listeners ([output](../../experiments/coda-answer/scored/from_sound.txt), [how to repeat it](../../experiments/README.md#t-3198-the-clicks-of-18-recordings-from-the-sound)).

@abarsegov, @astandrik, @eugeneasib, @GusevV1987, @lwroo, @raphaelorlev, @solucas1 and the maintainer found faults or gaps in the plan before the score. It is better for each of them ([list](../../experiments/coda-answer/plan.md#changes-since-the-plan-is-public)).

[Plan with every rule](../../experiments/coda-answer/plan.md) · [rows](../../experiments/coda-answer/rows.csv) · [program](../../experiments/coda-answer/answer.py) · [what it can find](../../experiments/coda-answer/gate.txt) · [how to run it](../../experiments/README.md#t-3198-what-does-a-hunting-whale-do-after-a-coda)

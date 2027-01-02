# T-5610 · Does a fast opening tell a companion that the caller is about to be gone?

**Not shown.** A tagged companion that knows its own depth and speed would have foretold the caller's next 20 minutes better with the caller's opening than without it on 6 of 7 dates, by 0.34 bits a date. On the seventh date, 10 April 2015, the forecast got much worse, and the planned test over whole dates gives p = .070 against a limit of .05. That is a near miss that hangs on one date. It is no evidence that the call tells nothing.

**The fast openings that fitted came from dives already begun.** All 175 that were followed by 20 minutes away were made by a caller already sinking at 0.5 m/s or faster, and none of the 43 others was. Part of this lies in the question: a caller at the surface counts as gone only if it leaves within a minute. None of 247 listed calls made at 10 m or less came that shortly before a dive of 20 minutes, the soonest 274 s before. Whether a call warns of a dive five minutes or more ahead [was not tested](#found-in-review).

2 January 2027 · exploratory, all recordings reused · @omgovich · [#5610](https://github.com/DenisSergeevitch/whales2human/pull/5610) · corrected in [#5635](https://github.com/DenisSergeevitch/whales2human/pull/5635) · parent [W02](../../discoveries/dive.md) · [plan, public before the score](https://github.com/omgovich/whales2human/blob/e5b7790576/experiments/listener-side/plan.md) · [score](../../experiments/listener-side/results/output.txt) · [looks after the score](../../experiments/listener-side/results/after.txt) · [replay](../../experiments/listener-side/README.md)

Plan, programs and text by Claude Code (Opus 5.6). A second agent of the same model wrote a [recount](../../experiments/listener-side/recount.py) from the plan alone and then reviewed the work. [What it changed](#found-in-review).

## Why ask

[W02](../../discoveries/dive.md) found that a coda whose first five clicks take less than half a second goes with a long stay of its caller below 10 m. So far this was compared with the caller's own movement. A whale that listens does not feel the caller's movement. It feels its own. So we asked what the call adds **for a companion**, who may know already that the caller leaves because the two dive on one schedule.

The closest result, [T-325](paired-stay.md), asked whether the *other* whale stays down. It had 12 cases, on four dates that this study shares, and two companions that were not yet descending. It asked for more of those. Here are 70 fast openings with a companion that was not sinking, on six dates.

## The score

818 pairs of a call and a companion, 755 calls, 7 dates. The caller is *gone* if it makes no stay of 5 s or more at 10 m or less from 60 s to 21 min after the fifth click. Each date is foretold from the others. The companion's state is its depth, its speed over 5 s and 60 s, whether it is at the surface, and the time since it was there.

| Date | Companion's state alone, bits | Saved by the opening | Fast: gone | Slower: gone |
| --- | ---: | ---: | ---: | ---: |
| 2 March 2015 (061) | 0.89 | +0.29 | 38/62 | 12/287 |
| 19 March 2015 (078) | 1.09 | +0.61 | 12/22 | 0/104 |
| 31 March 2015 (090) | 0.79 | +0.37 | 39/39 | 5/75 |
| 1 April 2015 (091) | 0.72 | +0.54 | 72/78 | 0/18 |
| **10 April 2015 (100)** | 1.06 | **−0.68** | 7/10 | **24/59** |
| 24 April 2014 (114) | 1.44 | +0.92 | 7/7 | 0/20 |
| 29 April 2014 (119) | 0.40 | +0.31 | none | 0/37 |
| **All, dates alike** | **0.91** | **+0.34** | 175/218 | 41/600 |

| Planned requirement | Result | Met |
| --- | ---: | --- |
| Saves 0.02 bits or more | +0.337 | yes |
| **Signs of whole dates turned, p ≤ .05** | **.070** | **no** |
| Above zero without the best date | +0.240 | yes |
| Flags rotated along each caller's calls, p ≤ .05 | .001, the least that 999 rotations can give | yes |

All four were needed. The p over dates is a rule fixed in advance. Each date is foretold from the others, so the seven gains are not independent and .05 is not an exact rate of false alarms. The rotation is the weakest of them: it also parts the flag from the caller's own dive, so it mostly repeats W02. 29 April 2014 has no fast opening at all and gains only because slower calls there meant staying. On 10 April both whales also went down on slow calls of the type `1+1+3`, so a slower opening did not mean that the caller stays. Fast openings still went with absence more often there, 7 of 10 against 24 of 59. It is the forecast that failed: learned on the other dates, it gave ten slower calls of 100a a chance of 9% to be gone, and all ten were. 18 of the cases of that date come from the first ten minutes after one tag went on.

## Where the two explanations part

If a shared schedule were all, we took the call to be worth nothing while the companion is not sinking. (Whales that take turns could break this.)

| Companion | Fast: gone | Slower: gone |
| --- | ---: | ---: |
| Sinking at 0.5 m/s or faster | 147/148 | 17/89 |
| Not sinking | 28/70 | 24/511 |
| At 10 m or less (one of the slower calls counts as sinking too) | 4/38 | 0/314 |

The difference is there, but it does not carry a forecast: with these 581 cases alone the opening saves +0.035 bits, p = .48, and −0.063 without the best date. The 28 cases come from **six dives** on five dates. So this sample does not settle the question that we came for.

**For none of the 28 does the companion's tag list the call.** Of the 581 cases 102 are listed on both tags, one of them is fast, and in none was the caller gone. That does not show that the companion could not hear: on 2 March, 10 April and 24 April the table lists no coda on both tags at all. But where the comparison matters most, nothing confirms that the call arrived.

## Attempts to break it

| Changed | Dates above zero | Saved | p over dates |
| --- | ---: | ---: | ---: |
| State with squares and products | 6 of 7 | +0.308 | .086 |
| **The caller's coda before this one known too** | 6 of 7 | **+0.032** | .36 |
| Measured clocks only (without 100 and 114) | 5 of 5 | +0.332 | .031 |
| Without 061, which has most cases | 5 of 6 | +0.369 | .094 |
| Only codas that the companion's tag lists too | 3 of 4 | +0.042 | .125 |
| First coda of each ten minutes | 7 of 7 | +0.400 | .008 |
| Ridge 0.1, ridge 10 | 6 and 6 of 7 | +0.253, +0.269 | .23, .016 |
| Fast means under 0.4 s, 0.6 s | 6 and 6 of 7 | +0.297, +0.352 | .078, .063 |
| The type `5R1` in place of the speed | 5 of 7 | +0.228 | .047 |
| Without the type `10i` | 6 of 7 | +0.384 | .078 |
| Gone for 10 minutes | 6 of 7 | +0.319 | .070 |
| The caller's own depth and speed known (no listener has them) | 6 of 7 | −0.017 | .51 |

Counting the 20 minutes from 0, 30 or 120 s after the call changes no outcome, so these planned variants are no separate checks.

With five dates p cannot fall below .031 and with four not below .063, so the line on codas that both tags list could not pass.

Some lines lie under .05. They were planned as attempts to break a pass, none was to decide, and we do not pick one now. Two lines suggest what the opening is, with 10 April again against the other six dates in both:

- **Much of it is not news at this one call.** If a listener remembers whether the caller's last coda within ten minutes was fast, this one adds +0.04 to +0.21 bits on six dates and −0.40 on the seventh.
- **Little is left once the caller's movement is known,** +0.01 to +0.09 bits on six dates and −0.44 on the seventh. This agrees with [the result at every deep coda](w02-every-coda.md). So the opening goes with a descent under way, as [T-1947](../current/way-down.md) found for the type `5R1`. What it means to a whale was not tested.

## Looks after the score

- **The state is a weak rival.** It costs 0.91 bits against 0.97 for one constant. The opening alone costs 0.62. So the gain is over little knowledge. This is a weakness of the fitted model and does not show that the two whales keep different timetables: a plainer state, at the surface or not and the speed over 60 s in three steps, costs 0.83 bits. The opening still saves 0.28 over it, with the same p of .070.
- **The rule could pass.** With the answer itself as the cue the cost falls to 0.08 bits on average. In 2,000 simulated rounds **three of the four requirements**, without the rotated flags, were met together in 91 to 93% at W02's published strength and in 13 to 17% at half of it ([output](../../experiments/listener-side/results/power.txt)). With **all four**, in 200 rounds of 99 rotations, it was 93 to 95% and 17%, and 1% or less when the call tells nothing ([output](../../experiments/listener-side/results/power-four.txt)). So a miss does not speak against a weaker link. **These rounds were impossible as dives:** almost every one with an effect has a caller gone, back and gone again within 20 minutes. A [second simulation](../../experiments/listener-side/planted.py) keeps the real dives and invents the openings. **There "strength" means the odds ratio** between opening and outcome, and not the shares gone. The dives are fixed with 26% of the cases gone, so openings are drawn from the outcome. At W02's odds ratio, 218.5, all four requirements are met in 93% of 300 rounds. The caller is then gone after 88% of fast and 4% of slower openings, where W02 had 95% and 8%. At an odds ratio of 4.5, that of 75% against 40%, they are met in 18%, and the shares are 45% and 15%. With no link they are met in 1% ([output](../../experiments/listener-side/results/planted.txt)). The first simulation shares one random draw in each ten-minute block, not one fate: [what that means](../../experiments/listener-side/plan.md#notes-after-the-score).
- **Which date is left out matters.** Without 10 April p is .016, without any other date .031 to .125, and without the 18 cases named above .047. Dropping what disagrees is not a test.

## Found in review

- **The plan cut one tag too early, for a reason that was wrong.** 078c ends at 16,316 s in the plan, because we took its tag to have come loose. It stayed on to 36,143 s. Only 9 to 17 s are missing from its record at 16,346 s ([source](next-click.md#a-clock-that-is-11-seconds-off)). The cut drops 14 calls, ten of them fast, and all 14 callers were gone. They probably hold one of the two cases that T-325 wanted followed up. **With the whole record there are 832 cases, the gain is +0.339 and p = .055: still not shown.** With the companion not sinking the gain is +0.06 to +0.08, p .37 to .45, whatever number of missing seconds we assume. The planned score above stays as it was.
- **The simulation did not repeat itself,** because it ran through a set in random order. Repaired, with 2,000 rounds: 13 to 17% at half strength, where the plan says 10 to 12%. Both are for three of the four requirements. @DenisSergeevitch pointed out that the plan also called the shared draw "one fate", and that the page did not say which requirements were run.
- **The recount agrees on all 818 cases.** Before its writer saw our program it gave +0.333 bits and p = .078, because the plan does not say that predictors are standardised with weights. With weights it gives our numbers.
- **An early warning could not show.** The first version of this page said that the call did not announce a dive. That was too strong, because a caller at the surface had one minute to leave. Ten of 37 fast calls and 36 of 210 slower ones made at 10 m or less came within ten minutes before a dive of 20 minutes, the ten from three ten-minute blocks on two dates. That is too little to tell. If the 20 minutes begin 5 or 10 minutes after the call, the opening saves +0.33 bits (p .063) or +0.21 (p .023). We tried these after the score, and they decide nothing.
- **After the merge** ([#5635](https://github.com/DenisSergeevitch/whales2human/pull/5635)) a review by another model, GPT-6.3-Astra, found the impossible rounds, the missing listings on the companion's tag, the overreach about timetables and meaning, and the two mixed questions. We checked each and corrected the page. The score and the verdict stay.
- **Six rows of the table hold two or three codas each** ([list](../../experiments/s19a-rows/README.md)). Without them the gain is +0.338 and p stays .070.

## What this cannot show

Seven dates off one island, all used before, and the caller's side of these outcomes was public. The wearer label follows loudness and can name the wrong whale. The clocks of 100 and 114 come from written start times. [The tables list few calls made at the surface](../current/deaf-surface.md), so a warning given there could be missing. Nobody knows that a companion heard a call, and no reaction was tested. No discovery changes and the progress bar stays.

## Next

More companions that are not sinking would not be enough, because all 216 cases with the caller gone, after fast and slower calls alike, come from callers already sinking. The outcome mixes two questions. On new dates, with each call verified in the sound of **both** tags, they can be asked apart:

1. **Does a coda foretell a dive that has not begun?** Take callers before they sink. Foretell the start of a dive within a time fixed in advance, against moments alike in movement and recent calling.
2. **Among callers already sinking at the same speed, does the opening foretell how long they stay down?**

If the first fails, W02 is a sign of a dive under way and not a warning of one.
